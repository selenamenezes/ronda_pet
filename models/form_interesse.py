# models/form_interesse.py
from db_init import db
from datetime import datetime

class FormInteresse(db.Model):
    __tablename__ = 'form_interesse'

    id_form_interesse = db.Column(db.Integer, primary_key=True)
    data = db.Column(db.DateTime, default=datetime.utcnow)
    experiencia = db.Column(db.String(10))
    especie = db.Column(db.String(10))  # <-- adicionada aqui

    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id_usuario', ondelete="CASCADE"), nullable=False)
    pet_id = db.Column(db.Integer, db.ForeignKey('pet.id_pet', ondelete="CASCADE"), nullable=False)
