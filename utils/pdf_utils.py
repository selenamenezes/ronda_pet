import os
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from datetime import datetime

def gerar_pdf_termo(adocao, usuario, pet, rg, cpf):
    """
    Gera o termo de adoção em PDF com layout inspirado no modelo físico.
    """
    pasta_pdf = os.path.join('static', 'pdfs')
    os.makedirs(pasta_pdf, exist_ok=True)

    nome_arquivo = f"termo_adocao_{usuario.id_usuario}_{pet.id_pet}.pdf"
    caminho_pdf = os.path.join(pasta_pdf, nome_arquivo)

    c = canvas.Canvas(caminho_pdf, pagesize=A4)
    largura, altura = A4

    # ----------------------------
    #  Cabeçalho
    # ----------------------------
    c.drawImage("static/images/logo_sem_fundo.jpg", largura - 6*cm, altura - 4*cm, width=100, height=100, mask='auto')

    c.setFillColorRGB(0.8, 0, 0.5)  # cor rosa para o título
    c.setFont("Helvetica-Bold", 24)
    c.drawString(2 * cm, altura - 3 * cm, "ADOTAR É UM GESTO DE AMOR!")

    # Subtítulo
    c.setFillColorRGB(0, 0, 0)
    c.setFont("Helvetica-Bold", 13)
    c.drawString(2 * cm, altura - 4 * cm, "TERMO DE ADOÇÃO E GUARDA RESPONSÁVEL")

    # ----------------------------
    #  Dados do adotante
    # ----------------------------
    c.setFont("Helvetica", 11)
    y = altura - 5 * cm
    espacamento = 16

    c.drawString(2 * cm, y, f"Eu, {usuario.nome}")
    y -= espacamento
    c.drawString(2 * cm, y, f"CPF: {cpf}        RG: {rg}")
    y -= espacamento
    c.drawString(2 * cm, y, f"Residente em: {usuario.endereco}")
    y -= espacamento
    c.drawString(2 * cm, y, f"E-mail: {usuario.email}   Telefone: {usuario.telefone}")

    # ----------------------------
    #  Dados do animal
    # ----------------------------
    y -= 1.2 * cm
    c.setFont("Helvetica-Bold", 12)
    c.drawString(2 * cm, y, "Estou adotando e assumindo total responsabilidade pelo seguinte animal:")
    c.setFont("Helvetica", 11)
    y -= 1 * cm
    c.drawString(2 * cm, y, f"Espécie: {pet.especie}     Raça: {pet.raca}     Cor: {getattr(pet, 'cor', '---')}     Sexo: {pet.genero}")
    y -= espacamento
    c.drawString(2 * cm, y, f"Situação: {pet.status}")

    # ----------------------------
    #  Declaração de responsabilidade
    # ----------------------------
    y -= 2 * cm
    texto = [
        "Declaro estar ciente e comprometo-me a:",
        "1. Garantir o bem-estar deste animal, proporcionando alimentação, higiene e abrigo adequados;",
        "2. Levá-lo regularmente ao veterinário para vacinas e cuidados de saúde;",
        "3. Mantê-lo em local seguro, sem correntes e com espaço adequado para se movimentar;",
        "4. Nunca abandoná-lo em hipótese alguma;",
        "5. Comunicar à ONG em caso de desistência para devolução responsável."
    ]

    for linha in texto:
        c.drawString(2 * cm, y, linha)
        y -= espacamento

    # ----------------------------
    #  Rodapé e assinaturas
    # ----------------------------
    y -= 1 * cm
    c.drawString(2 * cm, y, f"Doado por: {adocao.doado_por}")
    y -= espacamento
    c.drawString(2 * cm, y, f"Adotado por: {usuario.nome}")
    y -= espacamento
    c.drawString(2 * cm, y, f"Testemunha: {adocao.testemunha}")
    y -= 2 * espacamento

    c.line(2 * cm, y, 8 * cm, y)
    c.drawString(2 * cm, y - 14, "Assinatura do Adotante")

    c.line(11 * cm, y, 17 * cm, y)
    c.drawString(11 * cm, y - 14, "Assinatura do Responsável")

    y -= 2.5 * cm
    c.setFont("Helvetica", 9)
    c.drawString(2 * cm, y, f"Recife, {datetime.today().strftime('%d/%m/%Y')}")

    c.save()
    return caminho_pdf
