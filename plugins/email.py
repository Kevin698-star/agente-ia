from langchain.agents import Tool
import smtplib
from email.mime.text import MIMEText
import os
def enviar_email(destinatario: str, asunto: str, mensaje: str) -> str:
    """Envía un email al destinatario especificado usando Gmail SMTP.\n\nIMPORTANTE: Debes poner tu email y contraseña de aplicación en las variables de entorno EMAIL_REMITENTE y EMAIL_PASSWORD."""
    remitente = os.getenv("EMAIL_REMITENTE")  
    password = os.getenv("EMAIL_PASSWORD")    

    if not remitente or not password:
        return ("[Error] Debes configurar las variables de entorno EMAIL_REMITENTE y EMAIL_PASSWORD "
                "con tu correo y contraseña de aplicación de Gmail.")

    msg = MIMEText(mensaje)
    msg["Subject"] = asunto
    msg["From"] = remitente
    msg["To"] = destinatario

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(remitente, password)
            server.sendmail(remitente, [destinatario], msg.as_string())
        return f"Correo enviado a {destinatario}."
    except Exception as e:
        return f"Error al enviar el correo: {e}"

plugin = Tool(
    name="Enviar Email",
    func=enviar_email,
    description="Herramienta: Envía un email real usando SMTP. Proporcione destinatario, asunto y mensaje."
) 