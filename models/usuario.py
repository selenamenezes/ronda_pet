# models/usuario.py
from db_init import db
from werkzeug.security import generate_password_hash, check_password_hash

class Usuario(db.Model):
    __tablename__ = 'usuario'
    id_usuario = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    senha = db.Column(db.String(255), nullable=False)
    telefone = db.Column(db.String(45))
    endereco = db.Column(db.String(200))

    # relacionamento com forms e pets
    formularios_interesse = db.relationship('FormInteresse', backref='usuario', cascade="all, delete-orphan")
    formularios_adocao = db.relationship('FormAdocao', backref='usuario', cascade="all, delete-orphan")

    def set_senha(self, senha):
        self.senha = generate_password_hash(senha)

    def check_senha(self, senha):
        return check_password_hash(self.senha, senha)
