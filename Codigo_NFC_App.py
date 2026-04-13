import serial
import serial.tools.list_ports
import customtkinter as ctk
from threading import Thread
from datetime import datetime

# ---------- CONFIG ----------
BAUDRATE = 115200
ser = None
running = False
archivo_log = "registro_accesos.txt"

# ---------- COLORES ----------
FONDO = "#EDE7F6"
FRAME = "#F8F5FF"
AZUL = "#A5B4FC"
ROSA = "#F9A8D4"
MENTA = "#6EE7B7"
ERROR = "#FB7185"
TEXTO = "#374151"

# ---------- REGISTRO TXT ----------
def registrar_evento(evento, uid=""):
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(archivo_log, "a") as f:
        f.write(f"{fecha} | {evento} | UID: {uid}\n")

# ---------- LIMPIAR TEXTO ----------
def limpiar_linea(linea):
    return ''.join(c for c in linea if c.isprintable())

# ---------- ANIMACION ----------
def animar_estado(texto, color):
    estado_tarjeta.configure(text=texto, text_color=color)
    estado_tarjeta.after(1500, lambda: estado_tarjeta.configure(
        text="Esperando tarjeta...", text_color=TEXTO))

# ---------- LECTURA SERIAL ----------
def leer_datos():
    global ser, running
    uid_actual = ""

    while running:
        try:
            if ser and ser.in_waiting:
                linea = ser.readline().decode('latin-1').strip()
                linea = limpiar_linea(linea)

                if not linea:
                    continue

                if ("UID:" in linea or "ACCESO" in linea):
                    textbox.insert("end", linea + "\n")
                    textbox.see("end")

                if "UID:" in linea:
                    uid_actual = linea.replace("UID:", "").strip()

                if "ACCESO PERMITIDO" in linea:
                    animar_estado("💚 Acceso permitido", MENTA)
                    registrar_evento("PERMITIDO", uid_actual)

                elif "ACCESO DENEGADO" in linea:
                    animar_estado("💗 Acceso denegado", ERROR)
                    registrar_evento("DENEGADO", uid_actual)

        except:
            pass

# ---------- CONECTAR ----------
def conectar():
    global ser, running
    puerto = combo_ports.get()

    if not puerto:
        estado_conexion.configure(text="Selecciona puerto", text_color=ERROR)
        return

    try:
        ser = serial.Serial(puerto, BAUDRATE, timeout=1)
        running = True
        estado_conexion.configure(text="🟢 Conectado", text_color=MENTA)
        Thread(target=leer_datos, daemon=True).start()
    except Exception as e:
        textbox.insert("end", f"Error: {e}\n")

# ---------- DESCONECTAR ----------
def desconectar():
    global running
    running = False
    if ser:
        ser.close()
    estado_conexion.configure(text="Desconectado", text_color=TEXTO)

# ---------- PUERTOS ----------
def listar_puertos():
    combo_ports.configure(values=[p.device for p in serial.tools.list_ports.comports()])

# ---------- LIMPIAR ----------
def limpiar():
    textbox.delete("1.0", "end")

# ---------- VER TXT ----------
def ver_txt():
    try:
        with open(archivo_log, "r") as f:
            datos = f.readlines()

        win = ctk.CTkToplevel()
        win.title("Historial TXT")
        win.geometry("500x400")

        t = ctk.CTkTextbox(win)
        t.pack(expand=True, fill="both", padx=10, pady=10)

        t.insert("end", "FECHA | ESTADO | UID\n")
        t.insert("end", "-"*40 + "\n")

        for d in datos:
            t.insert("end", d)

    except:
        textbox.insert("end", "Sin registros\n")

# ---------- UI ----------
ctk.set_appearance_mode("light")
app = ctk.CTk()
app.geometry("800x520")
app.configure(fg_color=FONDO)

ctk.CTkLabel(app, text="🔐 Lector NFC 💜",
             font=("Arial", 20, "bold"),
             text_color=TEXTO).pack(pady=10)

frame = ctk.CTkFrame(app, fg_color=FRAME)
frame.pack(pady=10)

combo_ports = ctk.CTkComboBox(frame, width=150)
combo_ports.pack(side="left", padx=5)

ctk.CTkButton(frame, text="🔄", fg_color=AZUL,
              command=listar_puertos).pack(side="left", padx=5)

ctk.CTkButton(frame, text="Conectar", fg_color=MENTA,
              command=conectar).pack(side="left", padx=5)

ctk.CTkButton(frame, text="Desconectar", fg_color=ERROR,
              command=desconectar).pack(side="left", padx=5)

estado_conexion = ctk.CTkLabel(app, text="Desconectado", text_color=TEXTO)
estado_conexion.pack()

estado_tarjeta = ctk.CTkLabel(app, text="Esperando tarjeta...",
                             font=("Arial", 14), text_color=TEXTO)
estado_tarjeta.pack(pady=10)

textbox = ctk.CTkTextbox(app, width=700, height=250)
textbox.pack(padx=10, pady=10)

frame2 = ctk.CTkFrame(app, fg_color=FRAME)
frame2.pack(pady=5)

ctk.CTkButton(frame2, text="🧹 Limpiar", fg_color=AZUL,
              command=limpiar).pack(side="left", padx=5)

ctk.CTkButton(frame2, text="📄 TXT", fg_color=ROSA,
              command=ver_txt).pack(side="left", padx=5)

listar_puertos()
app.mainloop()