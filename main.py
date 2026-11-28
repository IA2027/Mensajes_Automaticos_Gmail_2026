
import os
import re
import ssl
import sys
import smtplib
import threading
import tkinter as tk

from tkinter import messagebox
from email.message import EmailMessage
from dotenv import load_dotenv
from pathlib import Path

# ==========================================
# CONFIGURACION
# ==========================================

#BASE_DIR = Path(__file__).resolve().parent
#load_dotenv(BASE_DIR / ".env")
if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

GMAIL_EMAIL = os.getenv("GMAIL_EMAIL")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")

ASUNTO = "Bienvenido - Servicios de Inteligencia Artificial"

MENSAJE = """Hola, espero estes muy bien.

Nos contactamos para brindar nuestros servicios de Inteligencia Artificial, Cloud y Ciberseguridad.

Ante cualquier duda contactanos para brindar mas informacion.

Saludos cordiales.
"""

# ==========================================
# COLORES
# ==========================================

BG = "#191D23"
PANEL = "#252B33"
WHITE = "#FFFFFF"
GRAY = "#AEB7C2"
ORANGE = "#F07824"
GREEN = "#22C55E"
RED = "#EF4444"

# ==========================================
# FUNCIONES
# ==========================================

def validar_email(email):
    patron = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
    return re.fullmatch(patron, email) is not None


def enviar_email(destinatario):

    mensaje = EmailMessage()

    mensaje["From"] = GMAIL_EMAIL
    mensaje["To"] = destinatario
    mensaje["Subject"] = ASUNTO

    mensaje.set_content(MENSAJE)

    contexto = ssl.create_default_context()

    with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as servidor:

        servidor.ehlo()
        servidor.starttls(context=contexto)
        servidor.ehlo()

        servidor.login(
            GMAIL_EMAIL,
            GMAIL_APP_PASSWORD.replace(" ", "")
        )

        servidor.send_message(mensaje)


# ==========================================
# FUNCIONES DE INTERFAZ
# ==========================================

def enviar():

    destinatario = entrada_email.get().strip()

    if not GMAIL_EMAIL or not GMAIL_APP_PASSWORD:
        messagebox.showerror(
            "Configuracion",
            "Faltan las credenciales de Gmail en el archivo .env."
        )
        return

    if not validar_email(destinatario):
        messagebox.showerror(
            "Email incorrecto",
            "Introduce una direccion de correo valida."
        )
        return

    confirmar = messagebox.askyesno(
        "Confirmar envio",
        f"¿Deseas enviar el mensaje a:\n\n{destinatario}?"
    )

    if not confirmar:
        return

    boton_enviar.config(state="disabled", text="ENVIANDO...")
    estado.config(text="Conectando con Gmail...", fg=GRAY)

    hilo = threading.Thread(
        target=proceso_envio,
        args=(destinatario,),
        daemon=True
    )

    hilo.start()


def proceso_envio(destinatario):

    try:

        enviar_email(destinatario)

        ventana.after(
            0,
            lambda: resultado_exitoso(destinatario)
        )

    except Exception as error:

        detalle = str(error)

        ventana.after(
            0,
            lambda: resultado_error(detalle)
        )


def resultado_exitoso(destinatario):

    estado.config(
        text="EMAIL ENVIADO CORRECTAMENTE",
        fg=GREEN
    )

    boton_enviar.config(
        state="normal",
        text="ENVIAR BIENVENIDA"
    )

    messagebox.showinfo(
        "Envio exitoso",
        f"El correo fue enviado correctamente a:\n\n{destinatario}"
    )

    entrada_email.delete(0, tk.END)


def resultado_error(error):

    estado.config(
        text="ERROR AL ENVIAR EL EMAIL",
        fg=RED
    )

    boton_enviar.config(
        state="normal",
        text="ENVIAR BIENVENIDA"
    )

    messagebox.showerror(
        "Error de envio",
        f"No se pudo enviar el correo.\n\n{error}"
    )


# ==========================================
# VENTANA PRINCIPAL
# ==========================================

ventana = tk.Tk()

ventana.title("WELCOME AI - Email Agent")
ventana.geometry("780x720")
ventana.resizable(False, False)
ventana.configure(bg=BG)

# ==========================================
# ENCABEZADO
# ==========================================

titulo = tk.Label(
    ventana,
    text="WELCOME AI",
    font=("Segoe UI", 30, "bold"),
    fg=WHITE,
    bg=BG
)

titulo.pack(pady=(35, 5))

subtitulo = tk.Label(
    ventana,
    text="EMAIL AUTOMATION AGENT",
    font=("Segoe UI", 11, "bold"),
    fg=GRAY,
    bg=BG
)

subtitulo.pack(pady=(0, 25))

# ==========================================
# PANEL PRINCIPAL
# ==========================================

panel = tk.Frame(
    ventana,
    bg=PANEL,
    padx=30,
    pady=25
)

panel.pack(padx=45, fill="both")

# ==========================================
# CORREO DESTINATARIO
# ==========================================

tk.Label(
    panel,
    text="CORREO DESTINATARIO",
    font=("Segoe UI", 12, "bold"),
    fg=WHITE,
    bg=PANEL
).pack(anchor="w", pady=(5, 10))

entrada_email = tk.Entry(
    panel,
    font=("Segoe UI", 14),
    bg="#343B45",
    fg=WHITE,
    insertbackground=WHITE,
    relief="flat",
    highlightthickness=2,
    highlightbackground=ORANGE,
    highlightcolor=ORANGE
)

entrada_email.pack(fill="x", ipady=12)

# ==========================================
# VISTA PREVIA
# ==========================================

tk.Label(
    panel,
    text="VISTA PREVIA DEL MENSAJE",
    font=("Segoe UI", 12, "bold"),
    fg=WHITE,
    bg=PANEL
).pack(anchor="w", pady=(25, 12))

vista_previa = tk.Text(
    panel,
    height=8,
    font=("Segoe UI", 11),
    bg="#191D23",
    fg=WHITE,
    relief="flat",
    wrap="word",
    padx=15,
    pady=15
)

vista_previa.pack(fill="x")

vista_previa.insert("1.0", MENSAJE)
vista_previa.config(state="disabled")

# ==========================================
# BOTON DE ENVIO
# ==========================================

boton_enviar = tk.Button(
    panel,
    text="ENVIAR BIENVENIDA",
    font=("Segoe UI", 14, "bold"),
    bg=ORANGE,
    fg=WHITE,
    activebackground="#D96518",
    activeforeground=WHITE,
    relief="flat",
    cursor="hand2",
    command=enviar
)

boton_enviar.pack(fill="x", pady=(25, 15), ipady=12)

# ==========================================
# ESTADO DEL SISTEMA
# ==========================================

estado = tk.Label(
    panel,
    text="SISTEMA LISTO PARA ENVIAR",
    font=("Segoe UI", 11, "bold"),
    fg=GREEN,
    bg=PANEL
)

estado.pack(pady=8)

# ==========================================
# PIE DE PAGINA
# ==========================================

pie = tk.Label(
    ventana,
    text="WELCOME AI  |  EMAIL AUTOMATION SYSTEM",
    font=("Segoe UI", 9),
    fg=GRAY,
    bg=BG
)

pie.pack(side="bottom", pady=20)

# ==========================================
# INICIAR APLICACION
# ==========================================

ventana.mainloop()

