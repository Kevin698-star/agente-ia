import tkinter as tk
from tkinter import scrolledtext
from tkinter import messagebox
from tkinter import filedialog
import threading
import agente_basico

class AgenteGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Agente IA - Chat")
        self.root.geometry("700x500")
        self.root.resizable(True, True)
        self.root.configure(bg="#222831")

        self.chat = scrolledtext.ScrolledText(root, width=80, height=25, state='disabled', bg="#393E46", fg="#EEEEEE", font=("Consolas", 11))
        self.chat.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        frame_inferior = tk.Frame(root, bg="#222831")
        frame_inferior.pack(fill=tk.X, padx=10, pady=(0,10))

        self.entrada = tk.Entry(frame_inferior, width=60, font=("Consolas", 12))
        self.entrada.pack(side=tk.LEFT, padx=(0,5), pady=0, fill=tk.X, expand=True)
        self.entrada.bind("<Return>", self.enviar_evento)

        self.boton = tk.Button(frame_inferior, text="Enviar", command=self.enviar, bg="#00ADB5", fg="#222831", font=("Consolas", 11, "bold"))
        self.boton.pack(side=tk.LEFT, padx=(0,5), pady=0)

        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.mostrar_mensaje("Agente", "¡Hola! Soy tu agente IA. ¿En qué puedo ayudarte hoy?")

    def mostrar_mensaje(self, remitente, mensaje):
        if remitente.lower() in ["tú", "yo", "user"]:
            etiqueta = "👤"
        elif remitente.lower() in ["agente", "agent", "computadora", "computador"]:
            etiqueta = "💻"
        else:
            etiqueta = remitente
        self.chat.config(state='normal')
        self.chat.insert(tk.END, f"{etiqueta}: {mensaje}\n", remitente)
        self.chat.tag_config("user", foreground="#00ADB5", font=("Consolas", 11, "bold"))
        self.chat.tag_config("agent", foreground="#FFD369", font=("Consolas", 11))
        self.chat.see(tk.END)
        self.chat.config(state='disabled')

    def enviar_evento(self, event):
        self.enviar()

    def enviar(self):
        mensaje = self.entrada.get().strip()
        if mensaje:
            self.mostrar_mensaje("Tú", mensaje)
            self.entrada.delete(0, tk.END)
            threading.Thread(target=self.procesar_mensaje, args=(mensaje,)).start()

    def procesar_mensaje(self, mensaje):
        try:
            respuesta = agente_basico.procesar_mensaje_desde_gui(mensaje)
        except Exception as e:
            respuesta = f"[Error]: {e}"
        self.mostrar_mensaje("Agente", respuesta)

    def on_closing(self):
        if messagebox.askokcancel("Salir", "¿Seguro que quieres salir?"):
            self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = AgenteGUI(root)
    root.mainloop() 