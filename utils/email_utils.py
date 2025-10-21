import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication

def enviar_email_adotante(destinatario, caminho_pdf):
    """
    Envia o termo de adoção em PDF para o e-mail do adotante.
    Configurado para usar variáveis de ambiente em produção.
    """
    # Configurações via variáveis de ambiente (mais seguro)
    remetente = os.environ.get('EMAIL_USER', 'rondape@gmail.com')
    senha = os.environ.get('EMAIL_PASSWORD', 'zari xiyd lgcp dthk')
    smtp_server = os.environ.get('SMTP_SERVER', 'smtp.gmail.com')
    smtp_port = int(os.environ.get('SMTP_PORT', '587'))
    
    assunto = "Termo de Adoção - Ronda PET"

    # Verifica se as credenciais essenciais estão presentes
    if not remetente or not senha:
        print("❌ Credenciais de e-mail não configuradas. Configure as variáveis de ambiente EMAIL_USER e EMAIL_PASSWORD.")
        return False

    msg = MIMEMultipart()
    msg["From"] = remetente
    msg["To"] = destinatario
    msg["Subject"] = assunto

    corpo = """
    Olá! 🐾

    Segue em anexo o seu Termo de Adoção referente ao animal adotado.
    Guarde este documento com cuidado.

    Atenciosamente,
    Equipe Ronda PET 💚
    """
    msg.attach(MIMEText(corpo, "plain"))

    # Anexa o PDF (com tratamento de erro)
    try:
        with open(caminho_pdf, "rb") as f:
            anexo = MIMEApplication(f.read(), _subtype="pdf")
            anexo.add_header("Content-Disposition", "attachment", filename=caminho_pdf.split("/")[-1])
            msg.attach(anexo)
    except FileNotFoundError:
        print(f"❌ Arquivo PDF não encontrado: {caminho_pdf}")
        return False
    except Exception as e:
        print(f"❌ Erro ao anexar PDF: {e}")
        return False

    # Envia o e-mail
    try:
        with smtplib.SMTP(smtp_server, smtp_port) as servidor:
            servidor.starttls()
            servidor.login(remetente, senha)
            servidor.send_message(msg)
            print(f"📩 E-mail enviado para {destinatario}")
            return True
    except smtplib.SMTPAuthenticationError:
        print("❌ Falha na autenticação do e-mail. Verifique usuário e senha.")
        return False
    except smtplib.SMTPException as e:
        print(f"❌ Erro SMTP ao enviar e-mail: {e}")
        return False
    except Exception as e:
        print(f"❌ Erro inesperado ao enviar e-mail: {e}")
        return False