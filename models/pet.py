# models/pet.py
from db_init import db

class Pet(db.Model):
    __tablename__ = 'pet'
    id_pet = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    especie = db.Column(db.String(50))
    raca = db.Column(db.String(50))
    idade = db.Column(db.Integer)
    genero = db.Column(db.String(10))
    imagem = db.Column(db.String(255))
    status = db.Column(db.String(50), default="Disponível")  # Disponível ou Adotado

    # relacionamento com forms
    formularios_interesse = db.relationship('FormInteresse', backref='pet', cascade="all, delete-orphan")
    formularios_adocao = db.relationship('FormAdocao', backref='pet', cascade="all, delete-orphan")
