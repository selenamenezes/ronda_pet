import qrcode
import os

def gerar_qrcode():
    qr_path = os.path.join('static', 'images', 'qrcode_adocao.png')
    url = "http://localhost:5000/formulario_adocao"

    os.makedirs(os.path.dirname(qr_path), exist_ok=True)
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img.save(qr_path)

    print(f"✅ QR Code gerado em: {qr_path}")
