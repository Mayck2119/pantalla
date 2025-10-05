import tkinter as tk

# Crear ventana principal
root = tk.Tk()
root.title("Hola ARD-510")

# Pantalla completa (fullscreen)
root.attributes('-fullscreen', True)
root.configure(bg="#101418")

# Texto principal
label = tk.Label(
    root,
    text="¡Hola desde la Raspberry Pi con VS Code!",
    font=("DejaVu Sans", 24),
    fg="white",
    bg="#101418"
)
label.pack(expand=True)

# Acción al presionar botón
def on_button_click():
    label.config(text="¡Tocaste la pantalla! 👆")

# Botón para probar touch
button = tk.Button(
    root,
    text="Toca la pantalla",
    font=("DejaVu Sans", 20),
    command=on_button_click,
    bg="#2d89ef",
    fg="white",
    relief="raised",
    padx=20,
    pady=10
)
button.pack(pady=30)

# Para salir con la tecla ESC
root.bind("<Escape>", lambda e: root.destroy())

# Iniciar loop
root.mainloop()
