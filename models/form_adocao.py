# models/form_adocao.py
from db_init import db
from datetime import datetime

class FormAdocao(db.Model):
    __tablename__ = 'form_adocao'
    id_form_adocao = db.Column(db.Integer, primary_key=True)
    data = db.Column(db.DateTime, default=datetime.utcnow)
    
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id_usuario', ondelete="CASCADE"), nullable=False)
    pet_id = db.Column(db.Integer, db.ForeignKey('pet.id_pet', ondelete="CASCADE"), nullable=False)

    doado_por = db.Column(db.String(150))     # quem doou
    adotado_por = db.Column(db.String(150))   # nome do usuário que adotou
    testemunha = db.Column(db.String(150))    # preenchido pelo usuário
