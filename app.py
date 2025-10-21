import os
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import re, requests, random
from markupsafe import escape
from werkzeug.utils import secure_filename
from utils.pdf_utils import gerar_pdf_termo
from utils.email_utils import enviar_email_adotante

app = Flask(__name__)

# Configuração para produção
if os.environ.get('DATABASE_URL'):
    # Ambiente de produção (Render/PlanetScale)
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL').replace('mysql://', 'mysql+mysqlconnector://')
else:
    # Ambiente local
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:17029315@localhost/ong_pet'

app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'chave-dev-secreta')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Configurar pasta de uploads
UPLOAD_FOLDER = os.path.join(app.root_path, 'static', 'images', 'pets')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

db = SQLAlchemy(app)

# Importar modelos DEPOIS de definir db
from models import Usuario, Pet, FormInteresse, FormAdocao
app = Flask(__name__)
app.secret_key = '@chave_super_secreta1205!'

# Configuração do banco
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, 'database', 'ong_pet.db')
app.config['SQLALCHEMY_DATABASE_URI'] = "mysql+pymysql://root:pipoca1205@localhost/ong_pet"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

UPLOAD_FOLDER = os.path.join(app.root_path, 'static', 'images', 'pets')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
db.init_app(app)

# ---------------------------
# Funções auxiliares
# ---------------------------
def is_valid_email(email):
    return re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', email)

def is_strong_password(password):
    return re.match(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[\W_]).{8,}$', password)

def get_random_pet_image():
    if 'last_pet_type' not in session:
        session['last_pet_type'] = None

    apis = [
        ('Gato', 'https://api.thecatapi.com/v1/images/search'),
        ('Cachorro', 'https://api.thedogapi.com/v1/images/search')
    ]
    random.shuffle(apis)

    for pet_type, api_url in apis:
        try:
            response = requests.get(api_url, timeout=8)
            if response.status_code == 200:
                data = response.json()
                session['last_pet_type'] = pet_type
                return {'type': pet_type, 'url': data[0]['url'], 'api_used': pet_type.lower()}
        except Exception as e:
            print(f"Erro ao buscar {pet_type}: {e}")
            continue

    return {'type': 'Pet', 'url': '/static/images/fundo_pet.jpg', 'api_used': 'fallback'}

# ---------------------------
# Rotas públicas
# ---------------------------
@app.route('/')
def index():
    pets = Pet.query.all()
    random_pet = get_random_pet_image()
    return render_template('index.html', pets=pets, random_pet=random_pet)

@app.route('/formulario_interesse/<int:pet_id>', methods=['GET', 'POST'])
def formulario_interesse(pet_id):
    pet = Pet.query.get_or_404(pet_id)

    if 'user_id' not in session:
        flash("Você precisa estar logado para demonstrar interesse.")
        return redirect(url_for('login'))

    usuario_id = session['user_id']

    if request.method == 'POST':
        experiencia = request.form.get('experience')
        especie_pet = pet.especie

        novo_interesse = FormInteresse(
            usuario_id=usuario_id,
            pet_id=pet_id,
            experiencia=experiencia,
            especie=especie_pet
        )

        db.session.add(novo_interesse)
        db.session.commit()

        flash(f"🎉 Seu interesse pelo pet {pet.nome.title()} foi registrado com sucesso!")
        # Em vez de redirecionar, renderiza novamente a página com mensagem
        return render_template('adocao.html', pet=pet)

    return render_template('adocao.html', pet=pet)

@app.route('/formulario_adocao', methods=['GET', 'POST'])
def formulario_adocao():
    """
    Exibe o formulário de adoção via QR Code e processa o envio.
    """
    if 'user_id' not in session:
        flash("Você precisa estar logado para adotar um pet.")
        return redirect(url_for('login'))

    usuario = Usuario.query.get(session['user_id'])
    pets_disponiveis = Pet.query.filter_by(status='Disponível').all()

    if request.method == 'POST':
        pet_id = request.form['pet_id']
        doado_por = request.form['doado_por']
        testemunha = request.form['testemunha']
        rg = request.form['rg']
        cpf = request.form['cpf']

        pet = Pet.query.get(pet_id)
        if not pet:
            flash("Pet não encontrado.")
            return redirect(url_for('formulario_adocao'))

        # Atualiza status e cria registro
        pet.status = 'Adotado'
        nova_adocao = FormAdocao(
            usuario_id=usuario.id_usuario,
            pet_id=pet.id_pet,
            data=datetime.utcnow(),
            doado_por=doado_por,
            adotado_por=usuario.nome,
            testemunha=testemunha
        )
        db.session.add(nova_adocao)
        db.session.commit()

        # Gera termo em PDF e envia por e-mail
        caminho_pdf = gerar_pdf_termo(nova_adocao, usuario, pet, rg, cpf)
        enviar_email_adotante(usuario.email, caminho_pdf)

        flash(f"Adoção concluída! O termo foi enviado para {usuario.email}.")
        return redirect(url_for('index'))

    return render_template('formulario_adocao.html', usuario=usuario, pets=pets_disponiveis)


@app.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    if request.method == 'POST':
        nome = request.form['nome'].strip()
        email = request.form['email'].strip()
        senha = request.form['senha'].strip()
        confirmar_senha = request.form['confirmar_senha'].strip()
        telefone = request.form['telefone'].strip()
        endereco = request.form['endereco'].strip()

        erros = []
        if not nome:
            erros.append('Nome completo é obrigatório.')
        elif len(nome) > 100:
            erros.append('Nome muito longo (máx. 100 caracteres).')

        if not email:
            erros.append('E-mail é obrigatório.')
        elif not is_valid_email(email):
            erros.append('E-mail inválido.')
        elif Usuario.query.filter_by(email=email).first():
            erros.append('E-mail já cadastrado.')

        if not senha or not is_strong_password(senha):
            erros.append('Senha fraca. Use letras maiúsculas, minúsculas, números e símbolos.')
        elif senha != confirmar_senha:
            erros.append('As senhas não coincidem.')

        if erros:
            for erro in erros:
                flash(erro)
            return redirect(url_for('cadastro'))

        senha_hash = generate_password_hash(senha)
        novo_usuario = Usuario(nome=nome, email=email, senha=senha_hash, telefone=telefone, endereco=endereco)
        db.session.add(novo_usuario)
        db.session.commit()
        flash('Cadastro realizado com sucesso!')
        return redirect(url_for('login'))

    return render_template('cadastro.html')

@app.route('/eventos')
def eventos():
    return render_template('eventos.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email'].strip()
        senha = request.form['senha'].strip()

        # Login especial do administrador
        if email == 'admin@gmail.com' and senha == '123':
            session['user_nome'] = 'Administrador'
            flash('Bem-vindo(a), Administrador!')
            return redirect(url_for('admin'))

        usuario = Usuario.query.filter_by(email=email).first()
        if not usuario or not check_password_hash(usuario.senha, senha):
            flash('E-mail ou senha incorretos.')
            return redirect(url_for('login'))

        session['user_id'] = usuario.id_usuario
        session['user_nome'] = usuario.nome
        flash(f'Bem-vindo(a), {usuario.nome}!')
        return redirect(url_for('index'))

    return render_template('login.html')

@app.route('/quero_ajudar')
def quero_ajudar():
    return render_template('quero_ajudar.html')

# ---------------------------
# Painel Administrativo
# ---------------------------
@app.route('/gestao_ronda')
def admin():
    pets = Pet.query.all()
    total_pets = len(pets)
    pets_disponiveis = Pet.query.filter_by(status='Disponível').count()

    # ✅ Agora conta apenas usuários que já adotaram (presentes na tabela form_adocao)
    from sqlalchemy import distinct
    total_adotantes = db.session.query(distinct(FormAdocao.usuario_id)).count()

    total_interesses = FormInteresse.query.count()

    return render_template(
        'admin.html',
        pets=pets,
        total_pets=total_pets,
        pets_disponiveis=pets_disponiveis,
        total_adotantes=total_adotantes,
        total_interesses=total_interesses
    )

# ---------------------------
# CRUD - PETS
# ---------------------------
@app.route('/pets')
def listar_pets():
    pets = Pet.query.all()
    return render_template('pets/pet_list.html', pets=pets)

@app.route('/pets/adicionar', methods=['GET', 'POST'])
def adicionar_pet():
    if request.method == 'POST':
        nome = request.form['nome']
        especie = request.form.get('especie')
        raca = request.form.get('raca')
        idade = request.form.get('idade')
        genero = request.form.get('genero')
        status = request.form.get('status')

        imagem_arquivo = request.files.get('imagem')
        imagem_nome = None

        # Se o usuário enviou uma imagem, salva na pasta
        if imagem_arquivo and imagem_arquivo.filename != '':
            imagem_nome = secure_filename(imagem_arquivo.filename)
            imagem_caminho = os.path.join(app.config['UPLOAD_FOLDER'], imagem_nome)
            imagem_arquivo.save(imagem_caminho)

        novo_pet = Pet(
            nome=nome,
            especie=especie,
            raca=raca,
            idade=idade,
            genero=genero,
            status=status,
            imagem=imagem_nome
        )
        db.session.add(novo_pet)
        db.session.commit()
        flash('Pet cadastrado com sucesso!')
        return redirect(url_for('listar_pets'))
    return render_template('pets/pet_form.html')


@app.route('/pets/editar/<int:id_pet>', methods=['GET', 'POST'])
def editar_pet(id_pet):
    pet = Pet.query.get_or_404(id_pet)
    if request.method == 'POST':
        pet.nome = request.form['nome']
        pet.especie = request.form.get('especie')
        pet.raca = request.form.get('raca')
        pet.idade = request.form.get('idade')
        pet.genero = request.form.get('genero')
        pet.status = request.form.get('status')

        imagem_arquivo = request.files.get('imagem')

        # Se foi enviada uma nova imagem
        if imagem_arquivo and imagem_arquivo.filename != '':
            # Exclui a imagem antiga (se existir)
            if pet.imagem:
                imagem_antiga = os.path.join(app.config['UPLOAD_FOLDER'], pet.imagem)
                if os.path.exists(imagem_antiga):
                    os.remove(imagem_antiga)

            # Salva a nova imagem
            imagem_nome = secure_filename(imagem_arquivo.filename)
            imagem_caminho = os.path.join(app.config['UPLOAD_FOLDER'], imagem_nome)
            imagem_arquivo.save(imagem_caminho)
            pet.imagem = imagem_nome

        db.session.commit()
        flash('Pet atualizado com sucesso!')
        return redirect(url_for('listar_pets'))

    return render_template('pets/pet_form.html', pet=pet)

@app.route('/pets/deletar/<int:id_pet>', methods=['POST'])
def deletar_pet(id_pet):
    pet = Pet.query.get_or_404(id_pet)

    # Exclui a imagem associada (se houver)
    if pet.imagem:
        imagem_caminho = os.path.join(app.config['UPLOAD_FOLDER'], pet.imagem)
        if os.path.exists(imagem_caminho):
            os.remove(imagem_caminho)

    db.session.delete(pet)
    db.session.commit()
    flash('Pet removido com sucesso!')
    return redirect(url_for('listar_pets'))

# ---------------------------
# CRUD - ADOTANTES
# ---------------------------
@app.route('/adotantes')
def listar_adotantes():
    adocoes = FormAdocao.query.join(Usuario).join(Pet).all()

    adotantes_dict = {}
    for adocao in adocoes:
        usuario = adocao.usuario
        if usuario.id_usuario not in adotantes_dict:
            adotantes_dict[usuario.id_usuario] = {
                "id": usuario.id_usuario,
                "nome": usuario.nome,
                "email": usuario.email,
                "telefone": usuario.telefone,
                "endereco": usuario.endereco,
                "pets": [adocao.pet]
            }
        else:
            adotantes_dict[usuario.id_usuario]["pets"].append(adocao.pet)

    adotantes = list(adotantes_dict.values())
    return render_template('adotantes/adotante_list.html', adotantes=adotantes)

@app.route('/adotantes/editar/<int:id_usuario>', methods=['GET', 'POST'])
def editar_adotante(id_usuario):
    adotante = Usuario.query.get_or_404(id_usuario)
    if request.method == 'POST':
        adotante.nome = request.form['nome']
        adotante.email = request.form['email']
        adotante.telefone = request.form['telefone']
        adotante.endereco = request.form['endereco']
        db.session.commit()
        flash('Adotante atualizado com sucesso!')
        return redirect(url_for('listar_adotantes'))
    return render_template('adotantes/adotante_form.html', adotante=adotante)

@app.route('/adotantes/deletar/<int:id_usuario>', methods=['POST'])
def deletar_adotante(id_usuario):
    adotante = Usuario.query.get_or_404(id_usuario)
    db.session.delete(adotante)
    db.session.commit()
    flash('Adotante removido com sucesso!')
    return redirect(url_for('listar_adotantes'))

# ---------------------------
# Formulários de Interesse e Adoção
# ---------------------------
@app.route('/interesses')
def listar_interesses():
    interesses = FormInteresse.query.all()
    return render_template('interesses/interesse_list.html', interesses=interesses)

@app.route('/adocoes')
def listar_adocoes():
    adocoes = FormAdocao.query.all()
    return render_template('adocoes/adocao_list.html', adocoes=adocoes)

from datetime import datetime

@app.route('/adocoes/adicionar', methods=['POST'])
def adicionar_adocao():
    """Registra uma nova adoção e atualiza o status do pet automaticamente."""
    usuario_id = request.form['usuario_id']
    pet_id = request.form['pet_id']
    doado_por = request.form['doado_por']
    testemunha = request.form['testemunha']

    # Busca o usuário e o pet no banco
    usuario = Usuario.query.get(usuario_id)
    pet = Pet.query.get(pet_id)

    if not usuario or not pet:
        flash("Usuário ou Pet não encontrado.")
        return redirect(url_for('listar_adocoes'))

    # Cria o registro da adoção
    nova_adocao = FormAdocao(
        usuario_id=usuario_id,
        pet_id=pet_id,
        data=datetime.utcnow(),
        doado_por=doado_por,
        adotado_por=usuario.nome,
        testemunha=testemunha
    )

    # Atualiza o status do pet
    pet.status = 'Adotado'

    db.session.add(nova_adocao)
    db.session.commit()

    flash(f"Adoção registrada com sucesso! O pet '{pet.nome}' agora está marcado como adotado.")
    return redirect(url_for('listar_adocoes'))

@app.route('/esqueci_senha', methods=['GET', 'POST'])
def esqueci_senha():
    if request.method == 'POST':
        email = request.form.get('email').strip()
        usuario = Usuario.query.filter_by(email=email).first()

        if not usuario:
            flash("E-mail não encontrado. A conta pode ter sido removida.")
            return render_template('auth/esqueci_senha.html')

        nova_senha = request.form.get('nova_senha')
        confirmar_senha = request.form.get('confirmar_senha')

        # Se ainda não há nova senha, mostra o campo para redefinir
        if not nova_senha or not confirmar_senha:
            flash("E-mail encontrado! Agora defina sua nova senha.")
            return render_template('auth/esqueci_senha.html', email=email)

        erros = []

        # Validação semelhante ao cadastro
        if not nova_senha or not is_strong_password(nova_senha):
            erros.append('Senha fraca. Use letras maiúsculas, minúsculas, números e símbolos.')
        elif nova_senha != confirmar_senha:
            erros.append('As senhas não coincidem.')

        if erros:
            for erro in erros:
                flash(erro)
            return render_template('auth/esqueci_senha.html', email=email)

        # Atualiza senha no banco
        usuario.senha = generate_password_hash(nova_senha)
        db.session.commit()
        flash("Senha redefinida com sucesso! Você já pode fazer login.")
        return redirect(url_for('login'))

    return render_template('auth/esqueci_senha.html')

# ---------------------------
# Logout
# ---------------------------
@app.route('/logout')
def logout():
    session.clear()
    flash('Você saiu da conta.')
    return redirect(url_for('index'))

# ---------------------------
# Erro genérico
# ---------------------------
@app.errorhandler(500)
def internal_error(error):
    pets = Pet.query.all()
    fallback_pet = {'type': 'Pet', 'url': url_for('static', filename='images/fundo_pet.jpg')}
    return render_template('index.html', pets=pets, random_pet=fallback_pet), 500

# ---------------------------
# Inicialização do banco
# ---------------------------
with app.app_context():
    try:
        db.create_all()
        from utils.qrcode_utils import gerar_qrcode
        gerar_qrcode()
        print("✅ Aplicação inicializada com sucesso!")
    except Exception as e:
        print(f"❌ Erro na inicialização: {e}")

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)