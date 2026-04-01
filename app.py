from flask import Flask, render_template, request, redirect, flash
import sqlite3
from datetime import datetime
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "supersecretkey")

DB_PATH = "participantes.db"
LOGO_PATH = "static/logo.png"

def esta_entregado(valor):
    return str(valor).strip().lower() in ["1","si","sí","true"]

def enviar_correo(nombre, correo, distancia, numero):
    remitente = os.environ.get("EMAIL_USER", "medalstorectg@gmail.com")
    contraseña = os.environ.get("EMAIL_PASS", "rqts dlsm pwmm lyuf")

    mensaje = MIMEMultipart()
    mensaje['From'] = remitente
    mensaje['To'] = correo
    mensaje['Subject'] = "Confirmación oficial - Entrega de Kit SUPERHEROES RUN"

    html = f"""
    <html>
    <body style="font-family:Arial; background:#f2f2f2; padding:30px;">
    <div style="max-width:600px; margin:auto; background:white; padding:20px; border-radius:10px; text-align:center;">
        <img src="cid:logo" width="140"><br><br>
        <h2 style="color:#1f6aa5;">SUPERHEROES RUN</h2>
        <p>Hola <b>{nombre}</b>,</p>
        <p>Tu kit fue entregado correctamente ✅</p>
        <p><b>Número de corredor:</b> {numero}</p>
        <p><b>Distancia:</b> {distancia}</p>
        <hr>
        <p style="font-size:12px; color:gray;">Correo generado automáticamente.</p>
    </div>
    </body>
    </html>
    """

    mensaje.attach(MIMEText(html, "html"))

    with open(LOGO_PATH, 'rb') as f:
        img = MIMEImage(f.read())
        img.add_header('Content-ID', '<logo>')
        img.add_header('Content-Disposition', 'inline', filename='logo.png')
        mensaje.attach(img)

    try:
        servidor = smtplib.SMTP("smtp.gmail.com", 587)
        servidor.starttls()
        servidor.login(remitente, contraseña)
        servidor.send_message(mensaje)
        servidor.quit()
    except Exception as e:
        print("Error al enviar correo:", e)

def numero_disponible(numero):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM participantes WHERE numero_corredor = ?", (numero,))
    usado = cursor.fetchone()[0]
    conn.close()
    return usado == 0

@app.route("/", methods=["GET", "POST"])
def index():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM participantes")
    participantes = cursor.fetchall()
    conn.close()

    entregados = [p for p in participantes if esta_entregado(p[4])]  # índice entregado
    tallas_count = {}
    for p in entregados:
        talla = p[5]  # índice talla
        tallas_count[talla] = tallas_count.get(talla, 0) + 1

    if request.method == "POST":
        doc = request.form.get("documento")
        numero = request.form.get("numero")
        mesa = request.form.get("mesa")

        if not numero or not doc:
            flash("Documento y número son obligatorios")
            return redirect("/")

        numero = int(numero)
        if numero < 1 or numero > 200:
            flash("Número debe estar entre 1 y 200")
            return redirect("/")

        if not numero_disponible(numero):
            flash("Número ya asignado")
            return redirect("/")

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM participantes WHERE Documento = ?", (doc,))
        fila = cursor.fetchone()
        if not fila:
            flash("Documento no registrado")
            conn.close()
            return redirect("/")

        nombre, correo, distancia = fila[1], fila[2], fila[3]  # ajustar según DB
        hora = datetime.now().strftime("%H:%M:%S")
        cursor.execute("""
        UPDATE participantes
        SET entregado=1, hora_entrega=?, mesa_entrega=?, numero_corredor=?
        WHERE Documento=?
        """, (hora, mesa, numero, doc))
        conn.commit()
        conn.close()

        enviar_correo(nombre, correo, distancia, numero)
        flash("Kit entregado y correo enviado correctamente")
        return redirect("/")

    return render_template("index.html", participantes=participantes,
                           entregados=len(entregados),
                           total=len(participantes),
                           tallas=tallas_count)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)