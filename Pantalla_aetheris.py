from PIL import Image
import customtkinter as ctk
import tkinter as tk

import json
#json es el módulo estándar de Python para trabajar con JSON (JavaScript Object Notation), 
#un formato de texto muy usado para intercambiar datos entre programas, dispositivos o servicios web.
#PARA ENVÍAR O GUARDAR DATOS: es serializar o codificar
#PARA LEER O USAR EN UN PROGRAMA: deserializar o decodificar

import threading
#crear y manejar hilos de ejecución (threads) dentro de un mismo programa.
#Un hilo es como un “subproceso ligero” que corre en paralelo con el programa principal.
#En este caso lo estoy usando para leer los datos de los ADCS mientras se actualiza la ventana gráfica (GUI).

import serial

#NUEVO: imports para gráfica y cola
import queue
#Es el módulo estándar de Python para crear colas seguras entre hilos (threads).
from collections import deque
#Sirve para pasar datos desde el hilo del ESP32 (lector_serial) hacia el hilo principal de la GUI sin que se mezclen o pierdan.
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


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
#========================================================================================================================
SERIAL_PORT = "/dev/ttyACM0"   # SERIAL_PORT: es la ruta del dispositivo serie en Linux donde la RPi “ve” al ESP32.
#para encontrar el nombre del puerto serie con linux es "ls /dev/ttyUSB*"
BAUDRATE    = 115200 #BAUDRATE: es la velocidad de la comunicación UART en baudios (bits/seg).

# --- Variables que se verán en el modo automático ---
spo2_var  = tk.StringVar(master=app, value="--.- %")
    #tk.StringVar: es un contenedor de texto reactivo de Tkinter.
    #Se pasa a un Label (u otro widget) con textvariable=spo2_var o textvariable=flujo_var.
flujo_var = tk.StringVar(master=app, value="--.- L/min")
    #master=app: dice que la variable pertenece a la ventana principal app.
    #value="--.- %" y "--.- L/min": son valores iniciales (placeholders) que verás en pantalla hasta que lleguen datos reales.
#===============================================================================================================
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

#===============0=====================================================================
def lector_serial():#Lee líneas JSON del ESP32 y actualiza las StringVar sin bloquear la GUI.
    try:#Intento de abrir el puerto serie
        ser = serial.Serial(SERIAL_PORT, BAUDRATE, timeout=1)#ser es simplemente el nombre de una variable
        print(f"[Serial] Conectado a {SERIAL_PORT} @ {BAUDRATE}")
        #serial.Serial(...) abre la conexión UART/USB con el ESP32.
        #SERIAL_PORT es el nombre del puerto, por ejemplo "/dev/ttyUSB0".
        #BAUDRATE es la velocidad (bits por segundo), aquí 115200.
        #timeout=1 hace que readline() espere máximo 1 s antes de devolver.

        #Si no se puede abrir, captura la excepción (except) y sale con return.
    except Exception as e:#except → Si dentro del bloque try ocurre cualquier error, Python salta aquí en vez de detener el programa
            #Exception es la clase base de casi todos los errores en Python.
            #Es decir, captura prácticamente cualquier tipo de error.
            #as e → guarda el objeto de error en la variable e.
            #Ese objeto tiene información sobre qué pasó: tipo de error, mensaje, etc.
        print(f"[Serial] No se pudo abrir {SERIAL_PORT}: {e}")
        #Es una f-string (“formatted string”) de Python:
        #Una cadena de texto que permite incrustar variables dentro de {}.
        #Cómo funciona
        #Todo lo que va dentro de {} se evalúa y se convierte en texto.
        #Aquí se insertan:
        #SERIAL_PORT → la cadena con el nombre del puerto, por ejemplo "/dev/ttyUSB0".
        #e → el objeto de la excepción, que contiene el mensaje de error que devolvió Python (por ejemplo No such file or directory).
        return


    while True:
        #Es un bucle infinito: se repite para siempre mientras el programa esté en marcha.
        #Aquí se usa porque queremos escuchar continuamente los datos que envía el ESP32.
        try:#Primer try (protege la lectura del puerto)
            line = ser.readline()
            #ser.readline() lee una línea completa desde el puerto serie, hasta encontrar un salto de línea (\n) o que se acabe el timeout (aquí es 1 s).
            #Devuelve un objeto tipo bytes.
            #line es simplemente una variable local que tú estás creando en ese momento para guardar lo que devuelve ser.readline().
            if not line:
                continue
                #Si la línea está vacía (b''), no hay datos.
                #continue salta a la siguiente iteración del bucle sin ejecutar lo demás.
            try:#Segundo try (intenta interpretar la línea como JSON)
                
                data = json.loads(line.decode("utf-8").strip())
                    #line.decode("utf-8") → convierte los bytes en una cadena de texto usando codificación UTF-8.
                    #.strip() → quita espacios o saltos de línea al inicio/fin.
                    #json.loads(...) → deserializa la cadena en un diccionario de Python.

                spo2  = float(data.get("spo2", 0.0))
                flujo = float(data.get("flujo", 0.0))
                        #data.get("spo2", 0.0) → busca la clave "spo2" en el diccionario.
                        #Si no existe, devuelve 0.0 como valor por defecto.
                        #float(...) → asegura que el resultado sea un número decimal.
                        #Igual para "flujo".

                # Actualizar GUI de forma segura
                def _upd(): #Aquí se define una función llamada _upd.
                            #El nombre empieza con guion bajo solo para indicar que es una función “interna” o de uso local, pero no cambia su funcionamiento.
                    spo2_var.set(f"{spo2:0.1f} %")
                                #spo2_var es un tk.StringVar que controla el texto de un Label en la GUI.
                                #.set(...) cambia el valor de ese StringVar.
                                #→ En cuanto cambias el valor, el Label que usa ese StringVar se actualiza en pantalla.
                                #Dentro de .set() hay una f-string:
                    flujo_var.set(f"{flujo:0.2f} L/min")
                    ys_spo2.append(spo2)     # <-- agrega el nuevo dato
                    ys_flujo.append(flujo)   # <-- agrega el nuevo dato
                app.after(0, _upd)
                        #app.after(...) es un método de Tkinter
                        #app es tu ventana principal (CTk() hereda de tk.Tk()).
                        #El método after(ms, func) de Tkinter sirve para programar la ejecución de una función en el futuro:
                        #ms = tiempo de espera en milisegundos.
                        #func = referencia a la función que quieres que se ejecute (sin paréntesis).
                        #Cuando llega ese tiempo, Tkinter llama a esa función en el hilo principal de la GUI.
                try:
                    q_spo2.put_nowait(spo2)
                except queue.Full:
                    pass
            except Exception:
                # línea corrupta o no-JSON; la ignoramos
                pass
        except Exception as e:
            print(f"[Serial] Error de lectura: {e}")
            break
#=====================================================================================================================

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

# titulo_frame_modo_automatico = ctk.CTkLabel(
#                                             frame_modo_automatico, 
#                                             text="Modo automático",
#                                             font=("DejaVu Sans", 24, "bold"))
# titulo_frame_modo_automatico.pack(pady=20)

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
#================================================================================
#frame_grafica_combox_flujo_spo2
frame_grafica_combox_flujo_spo2 = ctk.CTkFrame(
                                        master = frame_modo_automatico,
                                        width = 525,
                                        height = 300,
                                        fg_color = "white",
                                        corner_radius = 10,
                                        border_width = 1,         # grosor del borde
                                        border_color = "black"
                                    )
frame_grafica_combox_flujo_spo2.place(
                    relx=0.65, 
                    rely=0.5, 
                    anchor=tk.CENTER)
#================================================================================
#CREACION DEL COMBO BOX DE LA GRÁFICA 
# Ventana de tiempo para la gráfica 
tiempo_muestra = 0.3                 # periodo de llegada de datos desde el ESP32 
PUNTOS_POR_MINUTO  = int(60 / tiempo_muestra)   # ~200 puntos/min si tiempo_muestra=0.3
PUNTOS_GRAFICAR   = PUNTOS_POR_MINUTO * 1          # valor inicial: 1 min

def cambio_variable(opcion):
    # Esta función se ejecuta cada vez que el usuario cambia el valor del ComboBox
    # print 
    print("Graficar:", opcion)

def on_cambio_rango(value):
    # value será "1 min", "2 min", ... "5 min"
    mins = int(value.split()[0])      # toma el número (1..5)
    global PUNTOS_GRAFICAR
    PUNTOS_GRAFICAR = PUNTOS_POR_MINUTO * mins
  

combobox_rango_grafica = ctk.CTkComboBox(
    master = frame_grafica_combox_flujo_spo2,
    values = ["1 min","2 min","3 min","4 min","5 min"],
    command = on_cambio_rango
)
combobox_rango_grafica.set("1 min")  # valor inicial visible
combobox_rango_grafica.place(
    relx=0.65, rely=0.93, anchor=tk.CENTER
)


texto_rango_grafica = ctk.CTkLabel(
                            master=frame_grafica_combox_flujo_spo2,
                            text="Rango de gráfica",
                            font=("DejaVu Sans", 15,"bold"),     # tamaño y tipo de letra
                            text_color="black",           # color del texto (opcional)
                            justify="center")             #justifica en texto
texto_rango_grafica.place(
                    relx=0.35, 
                    rely=0.93, 
                    anchor=tk.CENTER)

combobox_flujo_spo2 = ctk.CTkComboBox (
                                        master = frame_grafica_combox_flujo_spo2,
                                        values = ["Flujo","SpO₂"],
                                        command = cambio_variable                                        
                                        )

combobox_flujo_spo2.set("SpO₂")     # Valor inicial
combobox_flujo_spo2.place(
                            relx=0.5, 
                            rely=0.08, 
                            anchor=tk.CENTER
                            )
#sirven para crear listas vacías que luego se irán llenando con los datos que vayan llegando
ys_spo2  = []
ys_flujo = []


#=================================================================================
#grafica tiempo real
fig = Figure(figsize=(5.4, 2.2), dpi=100)
#dpi dots per inch, entre más dpi más resolución
ax = fig.add_subplot(111)
#Primer dígito: número de filas de la cuadrícula de subplots → 1 fila.
#Segundo dígito: número de columnas → 1 columna.
#Tercer dígito: posición del subplot → 1 (o sea, el único).
ax.grid(True)

linea, = ax.plot([], [], linewidth=2)  
#ax.plot(x, y) dibuja una curva con los puntos (x, y).
#Aquí se pasan listas vacías ([] , []) → significa que la línea empieza sin datos.

canvas = FigureCanvasTkAgg(fig, master=frame_grafica_combox_flujo_spo2)
#Muestra la gráfica de Matplotlib dentro de Tkinter (para verla en tu GUI)
canvas_widget = canvas.get_tk_widget()
#obtiene el widget que contiene la figura.
canvas_widget.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=520, height=220)

def actualizar_grafica():
    #Actualiza la gráfica según la selección del ComboBox
    opcion = combobox_flujo_spo2.get()

    if opcion == "SpO₂":
        datos = ys_spo2
        ax.set_title(" ")
        ax.set_ylim(0, 100)
        ax.set_ylabel("%")
    else:
        datos = ys_flujo
        ax.set_title(" ")
        ax.set_ylim(0, 15)
        ax.set_ylabel("L/min")

    # recortar los datos en Y según 'PUNTOS_GRAFICAR'
    if len(datos) > PUNTOS_GRAFICAR:
        #len() es una función integrada que devuelve la longitud (cantidad de elementos) de una estructura como una lista, cadena, diccionario, etc.
        #Si ya hay más datos que PUNTOS_GRAFICAR, se toma solo la última parte:
        #datos[-PUNTOS_GRAFICAR:] → por ejemplo, si hay 1000 datos y PUNTOS_GRAFICAR = 200, solo se usan los últimos 200.
        datos_vis = datos[-PUNTOS_GRAFICAR:]
    else:
        datos_vis = datos[:]
        #Si todavía hay pocos datos (< 200), se usan todos (datos[:]).

    #PARA EL EJE X
    xs = list(range(len(datos_vis)))
        #range(n) genera una secuencia de números enteros desde 0 hasta n-1.
        #list() Convierte lo que le pases en una lista de Python.
    linea.set_data(xs, datos_vis)
        #xs → genera una lista [0, 1, 2, …, n] que será el eje X (índice de las muestras).
        #linea.set_data(xs, datos_vis) → actualiza la línea ya creada con los nuevos valores en X e Y.

    # ajusta eje X a la ventana seleccionada
    if len(xs) < PUNTOS_GRAFICAR:
        ax.set_xlim(0, PUNTOS_GRAFICAR)
    else:
        ax.set_xlim(len(xs) - PUNTOS_GRAFICAR, len(xs))
        #Si todavía hay menos puntos que PUNTOS_GRAFICAR → fija el eje X de 0 a PUNTOS_GRAFICAR (ventana estática con espacio vacío).
        #Si ya hay más puntos → mueve la ventana para que siempre se vean solo los últimos datos.
        #Ejemplo: si PUNTOS_GRAFICAR = 200 y ya vamos en 1000 muestras → el eje X mostrará de 800 a 1000.

    canvas.draw_idle()#le dice a Matplotlib/Tkinter que refresque la gráfica en pantalla.
    app.after(150, actualizar_grafica)#programa que esta misma función se ejecute otra vez en 150

actualizar_grafica()

#=====================================================================================0
#frame de spo2 y flujo
frameTexto_spo2_flujo = ctk.CTkFrame(
                                        master = frame_modo_automatico,
                                        width = 200,
                                        height = 300,
                                        fg_color = "white",
                                        corner_radius = 10,
                                        border_width = 1,         # grosor del borde
                                        border_color = "black"
                                    )
frameTexto_spo2_flujo.place(
                    relx=0.15, 
                    rely=0.5, 
                    anchor=tk.CENTER)


# Títulos
lbl_spo2_t = ctk.CTkLabel(
    master = frameTexto_spo2_flujo, 
    text="SpO₂:", 
    font=("DejaVu Sans", 15, "bold"), 
    text_color="black")
lbl_spo2_t.place(relx=0.17, rely=0.80, anchor=tk.CENTER)

lbl_flujo_t = ctk.CTkLabel(
    master = frameTexto_spo2_flujo, 
    text="Flujo:", 
    font=("DejaVu Sans", 15, "bold"), 
    text_color="black")
lbl_flujo_t.place(relx=0.17, rely=0.93, anchor=tk.CENTER)

# Valores (vinculados a StringVar)
lbl_spo2_v = ctk.CTkLabel(
    master = frameTexto_spo2_flujo, 
    textvariable=spo2_var,
    font=("DejaVu Sans", 15, "bold"), 
    text_color="black"
    )
lbl_spo2_v.place(relx=0.45, rely=0.80, anchor=tk.CENTER)

lbl_flujo_v = ctk.CTkLabel(
    master = frameTexto_spo2_flujo, 
    textvariable=flujo_var,
    font=("DejaVu Sans", 15, "bold"), 
    text_color="black"
    )
lbl_flujo_v.place(relx=0.54, rely=0.93, anchor=tk.CENTER)
#=================================================================================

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

# Arrancar el hilo lector (se cerrará al cerrar la app)
threading.Thread(target=lector_serial, daemon=True).start()


#LOOP infinito para no cerrar la app
app.mainloop()