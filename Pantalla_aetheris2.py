from PIL import Image
import customtkinter as ctk
import tkinter as tk
import json
import threading
import socket
import time


#ABRIR IMÁGENES
#Imagen logo
imagen_logo = Image.open("logo.png")
ctk_logo = ctk.CTkImage(
                        light_image=imagen_logo,# Crear CTkImage a partir de la misma variable
                        dark_image=imagen_logo,
                        size=(180, 40))

#Imagen home
imagen_home = Image.open("home.png")
ctk_home = ctk.CTkImage(
                        light_image=imagen_home,# Crear CTkImage a partir de la misma variable
                        dark_image=imagen_home,
                        size=(40, 40))

#Imagen flecha
imagen_flecha = Image.open("flecha2.png")
ctk_flecha = ctk.CTkImage(
                        light_image=imagen_flecha,# Crear CTkImage a partir de la misma variable
                        dark_image=imagen_flecha,
                        size=(40, 20))

#Imagen AUTO
imagen_AUTO = Image.open("AUTO.png")
ctk_AUTO = ctk.CTkImage(
                        light_image=imagen_AUTO,# Crear CTkImage a partir de la misma variable
                        dark_image=imagen_AUTO,
                        size=(40, 40))

#Imagen MANUAL
imagen_MANUAL = Image.open("MANUAL.png")
ctk_MANUAL = ctk.CTkImage(
                        light_image=imagen_MANUAL,# Crear CTkImage a partir de la misma variable
                        dark_image=imagen_MANUAL,
                        size=(40, 40))

#Definir el tema (color) de la app
ctk.set_appearance_mode("light")

#Define el tema de los objetos, como los botones
ctk.set_default_color_theme("blue")

app = ctk.CTk()
#=============================================================================================================================
# --- Wi-Fi (ESP32 AP) ---
ESP32_HOST = "192.168.4.1"   # IP por defecto del ESP32 en modo AP
ESP32_PORT = 8080

# --- Variables que se verán en el modo automático ---
spo2_var  = tk.StringVar(master=app, value="--.- %")
flujo_var = tk.StringVar(master=app, value="--.- L/min")
#===================================================================================================================================

#Título de la ventana
app.title("PANTALLA DE SIVORA")

#Pantalla completa 
app.attributes('-fullscreen', True)

#Texto 
texto_sivora_var = tk.StringVar(master = app, value="SIVORA") 

#FUNCIÓN PARA MOSTRAR UN FRAME ENCIMA
def mostrar(frame):#Crea una función llamada mostrar que recibe un parámetro frame
    frame.lift() 
#.lift mueve el frame a la capa superior de la pila de frames 
#que están en el mismo contenedor padre (en este caso el contener es app)
#Si varios frames ocupan la misma zona (como los tres frames superpuestos), 
#.lift() hace que el frame llamado quede visible encima de los demás, sin destruirlos.

#Definir eventos de los botones
def evento_btn_auto():
    mostrar(frame_modo_automatico)

def evento_btn_manual():
     mostrar(frame_modo_manual)

def evento_btn_alarmas():
     mostrar(frame_alarmas)

def evento_aplicar_cambios():
    print("Cambios aplicados")

#==================================================================================================================================================
def wifi_listener():
    """Cliente TCP que se conecta al ESP32 y lee líneas JSON, actualizando la UI."""
    while True:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(5)
            s.connect((ESP32_HOST, ESP32_PORT))
            f = s.makefile("r")  # para leer línea por línea
            print(f"[WiFi] Conectado a {ESP32_HOST}:{ESP32_PORT}")
            while True:
                line = f.readline()
                if not line:
                    raise ConnectionError("Conexión cerrada por el servidor")
                try:
                    data = json.loads(line.strip())
                    spo2  = float(data.get("spo2", 0.0))
                    flujo = float(data.get("flujo", 0.0))
                    # Actualiza StringVars de forma segura en el hilo de Tk
                    app.after(0, lambda s=spo2, f_=flujo: (
                        spo2_var.set(f"{s:0.1f} %"),
                        flujo_var.set(f"{f_:0.2f} L/min")
                    ))
                except Exception:
                    # línea corrupta / parcial -> ignora
                    pass
        except Exception as e:
            print("[WiFi] Reintentando en 2 s. Motivo:", e)
            try:
                s.close()
            except:
                pass
            time.sleep(2)
#==================================================================================================================================================

#CREACIÓN DEL_FRAME PRINCIPAL============================================================================
frame_principal = ctk.CTkFrame(
                                master=app, 
                                fg_color="white")
#x=0, y=0 → “origen” del frame en la esquina superior izquierda de la ventana.
#relwidth=1, relheight=1 → el frame se estira para cubrir todo el ancho y alto disponibles, 
#independientemente del tamaño de la ventana.
frame_principal.place(
                      x=0, 
                      y=0, 
                      relwidth=1, 
                      relheight=1)

#contenido del frame_principal
#Imágenes logo y home
logo_principal = ctk.CTkLabel(
                              frame_principal, 
                              image=ctk_logo, 
                              text="")
logo_principal.place(
                     relx=0.14, 
                     rely=0.1, 
                     anchor="center")

home_principal = ctk.CTkLabel(
                              frame_principal, 
                              image=ctk_home, 
                              text="")
home_principal.place(
                     relx=0.95, 
                     rely=0.9, 
                     anchor="center")

#Definición de los botones del frame_principal
boton_auto = ctk.CTkButton(
                            master = frame_principal, 
                            text="Automático",
                            width=150,      
                            height=60, 
                            font=("DejaVu Sans", 15,"bold"),
                            command = evento_btn_auto)
boton_auto.place(
                 relx = 0.25, 
                 rely = 0.85,
                 anchor = tk.CENTER)

boton_manual = ctk.CTkButton(
                             master = frame_principal, 
                             text="Manual",
                             width=150,      
                             height=60, 
                             font=("DejaVu Sans", 15,"bold"),
                             command = evento_btn_manual)
boton_manual.place(
                    relx = 0.5, 
                    rely = 0.85, 
                    anchor = tk.CENTER)

boton_def_alarmas = ctk.CTkButton(
                                  master = frame_principal, 
                                  text="Modificar alarmas",
                                  width=150,      
                                  height=60, 
                                  font=("DejaVu Sans", 15,"bold"),
                                  command = evento_btn_alarmas)
boton_def_alarmas.place(
                        relx = 0.75, 
                        rely = 0.85, 
                        anchor = tk.CENTER)

    #Definir texto en el frame_principal "Laboratorio de ingeniería de control\nUASLP"

#Texto del frame_principal
texto_lab = ctk.CTkLabel(
                         master=frame_principal, text="Laboratorio de ingeniería de control\nUASLP",
                         font=("DejaVu Sans", 30,),     # tamaño y tipo de letra
                         text_color="black",           # color del texto (opcional)
                         justify="center")             #justifica en texto
texto_lab.place(
                relx=0.5, 
                rely=0.4, 
                anchor=tk.CENTER)

texto_sivora_1 = ctk.CTkLabel(
                            master=frame_principal,
                            textvariable=texto_sivora_var,
                            font=("DejaVu Sans", 30,"bold"),     # tamaño y tipo de letra
                            text_color="black",           # color del texto (opcional)
                            justify="center")             #justifica en texto
texto_sivora_1.place(
                    relx=0.9, 
                    rely=0.1, 
                    anchor=tk.CENTER)

texto_info = ctk.CTkLabel(
                            master=frame_principal, 
                            text="Modos de operación",
                            font=("DejaVu Sans", 20),     # tamaño y tipo de letra
                            text_color="black")            # color del texto (opcional)
texto_info.place(
                relx=0.5, 
                rely=0.7, 
                anchor=tk.CENTER)

#CREACION DEL FRAME_ALARMAS==================================================================================
frame_alarmas = ctk.CTkFrame(
                            master=app, 
                            fg_color="white")
#x=0, y=0 → “origen” del frame en la esquina superior izquierda de la ventana.
#relwidth=1, relheight=1 → el frame se estira para cubrir todo el ancho y alto disponibles, 
#independientemente del tamaño de la ventana.
frame_alarmas.place(
                    x=0, 
                    y=0, 
                    relwidth=1, 
                    relheight=1)
frame_principal.lift()

#Contenido del frame_alarmas
logo_principal = ctk.CTkLabel(
                                frame_alarmas, 
                                image=ctk_logo, 
                                text="")
logo_principal.place(
                        relx=0.14,
                        rely=0.1, 
                        anchor="center")

titulo_alarmas = ctk.CTkLabel(frame_alarmas, text="Configurar alarmas",
                                font=("DejaVu Sans", 24, "bold"))
titulo_alarmas.pack(pady=20)

texto_sivora_2 = ctk.CTkLabel(
                            master=frame_alarmas,
                            textvariable=texto_sivora_var,
                            font=("DejaVu Sans", 30,"bold"),     # tamaño y tipo de letra
                            text_color="black",           # color del texto (opcional)
                            justify="center")             #justifica en texto
texto_sivora_2.place(
                    relx=0.9, 
                    rely=0.1, 
                    anchor=tk.CENTER)

#Botón aplicar cambios
btn_aplicar_cambios = ctk.CTkButton(
                                frame_alarmas, 
                                text="Aplicar cambios",
                                font=("DejaVu Sans", 16, "bold"),
                                width=150,      
                                height=60, 
                                command = evento_aplicar_cambios)
btn_aplicar_cambios.place(
                            relx=0.5, 
                            rely=0.9, 
                            anchor=tk.CENTER)

#Botón REGRESAR al frame principal
btn_regresar = ctk.CTkButton(
                                frame_alarmas, 
                                text="Volver",
                                font=("DejaVu Sans", 16, "bold"),
                                width = 150,      
                                height = 60,
                                image = ctk_flecha,
                                compound = "bottom",  
                                command=lambda: mostrar(frame_principal))
btn_regresar.place(
                    relx=0.15, 
                    rely=0.9, 
                    anchor=tk.CENTER)

#CREACION DEL FRAME_MODO_AUTOMÁTICO==========================================================================
frame_modo_automatico = ctk.CTkFrame(
                                        master=app, 
                                        fg_color="white")
frame_modo_automatico.place(
                            x=0, 
                            y=0, 
                            relwidth=1, 
                            relheight=1)
frame_principal.lift()

#Contenido del frame_modo_automatico
logo_principal = ctk.CTkLabel(
                                frame_modo_automatico, 
                                image=ctk_logo, 
                                text="")
logo_principal.place(
                        relx=0.14,
                        rely=0.1, 
                        anchor="center")


AUTO_frame_modo_automatico = ctk.CTkLabel(
                              frame_modo_automatico, 
                              image=ctk_AUTO, 
                              text="")
AUTO_frame_modo_automatico.place(
                     relx=0.95, 
                     rely=0.9, 
                     anchor="center")

titulo_frame_modo_automatico = ctk.CTkLabel(
                                            frame_modo_automatico, 
                                            text="Modo automático",
                                            font=("DejaVu Sans", 24, "bold"))
titulo_frame_modo_automatico.pack(pady=20)

texto_sivora_3 = ctk.CTkLabel(
                            master=frame_modo_automatico,
                            textvariable=texto_sivora_var,
                            font=("DejaVu Sans", 30,"bold"),     # tamaño y tipo de letra
                            text_color="black",           # color del texto (opcional)
                            justify="center")             #justifica en texto
texto_sivora_3.place(
                    relx=0.9, 
                    rely=0.1, 
                    anchor=tk.CENTER)

#===================================================================================================================================================
# Títulos
lbl_spo2_t = ctk.CTkLabel(
    frame_modo_automatico, text="SpO₂",
    font=("DejaVu Sans", 26, "bold"), text_color="black")
lbl_spo2_t.place(relx=0.30, rely=0.55, anchor=tk.CENTER)

lbl_flujo_t = ctk.CTkLabel(
    frame_modo_automatico, text="Flujo",
    font=("DejaVu Sans", 26, "bold"), text_color="black")
lbl_flujo_t.place(relx=0.70, rely=0.55, anchor=tk.CENTER)

# Valores (vinculados a StringVar)
lbl_spo2_v = ctk.CTkLabel(
    frame_modo_automatico, textvariable=spo2_var,
    font=("DejaVu Sans", 44, "bold"), text_color="black")
lbl_spo2_v.place(relx=0.30, rely=0.65, anchor=tk.CENTER)

lbl_flujo_v = ctk.CTkLabel(
    frame_modo_automatico, textvariable=flujo_var,
    font=("DejaVu Sans", 44, "bold"), text_color="black")
lbl_flujo_v.place(relx=0.70, rely=0.65, anchor=tk.CENTER)
#===========================================================================================================================================

#Botón REGRESAR al frame principal
btn_regresar = ctk.CTkButton(
                                frame_modo_automatico, 
                                text="Volver",
                                font=("DejaVu Sans", 16, "bold"),
                                width = 150,      
                                height = 60,
                                image = ctk_flecha,
                                compound = "bottom", 
                                command=lambda: mostrar(frame_principal))
btn_regresar.place(
                    relx=0.15, 
                    rely=0.9, 
                    anchor=tk.CENTER)

#CREACION DEL FRAME_MODO_MANUAL==============================================================================
frame_modo_manual = ctk.CTkFrame(
                                master=app, 
                                fg_color="white")
frame_modo_manual.place(
                        x=0, 
                        y=0, 
                        relwidth=1, 
                        relheight=1)
frame_principal.lift()

#Contenido del frame_alarmas
logo_principal = ctk.CTkLabel(
                                frame_modo_manual, 
                                image=ctk_logo, 
                                text="")
logo_principal.place(
                        relx=0.14, 
                        rely=0.1, 
                        anchor="center")

MANUAL_frame_manual = ctk.CTkLabel(
                              frame_modo_manual, 
                              image=ctk_MANUAL, 
                              text="")
MANUAL_frame_manual.place(
                     relx=0.95, 
                     rely=0.9, 
                     anchor="center")

titulo_modo_manual = ctk.CTkLabel(frame_modo_manual, text="Modo manual",
                                font=("DejaVu Sans", 24, "bold"))
titulo_modo_manual.pack(pady=20)

texto_sivora_4 = ctk.CTkLabel(
                            master=frame_modo_manual,
                            textvariable=texto_sivora_var,
                            font=("DejaVu Sans", 30,"bold"),     # tamaño y tipo de letra
                            text_color="black",           # color del texto (opcional)
                            justify="center")             #justifica en texto
texto_sivora_4.place(
                    relx=0.9, 
                    rely=0.1, 
                    anchor=tk.CENTER)

#Botón REGRESAR al frame principal
btn_regresar = ctk.CTkButton(
                                frame_modo_manual, text="Volver",
                                font=("DejaVu Sans", 16, "bold"),
                                width = 150,      
                                height = 60,
                                image = ctk_flecha,
                                compound = "bottom", 
                                command=lambda: mostrar(frame_principal))
btn_regresar.place(
                    relx=0.15, 
                    rely=0.9, 
                    anchor=tk.CENTER)

# Para salir con la tecla ESC
app.bind("<Escape>", lambda e: app.destroy())




threading.Thread(target=wifi_listener, daemon=True).start()
#LOOP infinito para no cerrar la app
app.mainloop()