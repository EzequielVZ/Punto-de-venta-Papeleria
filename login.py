import sqlite3
from tkinter import *
import tkinter as tk
from tkinter import ttk, messagebox
from container import Container
from PIL import Image, ImageTk

class Login(tk.Frame):
    db_name = "BD_PVPapeleria.db"

    def __init__(self, padre, controlador):
        super().__init__(padre)
        self.pack()
        self.place(x=0, y=0, width=1100, height=650)
        self.controlador = controlador
        self.widgets()

    def validacion(self, user, pas):
        return len(user) > 0 and len(pas) > 0

    def login(self):
        user = self.username.get()
        pas = self.password.get()
        
        if self.validacion(user, pas):
            consulta = "SELECT * FROM usuarios WHERE username = ? AND password = ?"
            parametros = (user, pas)

            try:
                with sqlite3.connect(self.db_name) as conn:
                    cursor = conn.cursor()
                    cursor.execute(consulta, parametros)
                    result = cursor.fetchall()

                    if result:
                        self.control1()
                    else:
                        self.username.delete(0, 'end')
                        self.password.delete(0, 'end')
                        messagebox.showerror(title="Error", message="Usuario o contraseña incorrectos")
            except sqlite3.Error as e:
                messagebox.showerror(title="Error", message="No se pudo conectar a la base de datos {}" .format(e))
        else:
            messagebox.showerror(title="Error", message="llene todas las casillas")

    def control1(self):
        self.controlador.show_frame(Container)        

    def control2(self):
        self.controlador.show_frame(Registro)                                            

    def widgets(self):
        fondo = tk.Frame(self, bg="#FFFFFF")
        fondo.pack()
        fondo.place(x=0, y=0, width=1100, height=650)

        self.bg_image = Image.open("Imagenes/FondoLogin2.jpg")
        self.bg_image = self.bg_image.resize((1100, 650))
        self.bg_image = ImageTk.PhotoImage(self.bg_image)
        self.bg_label = ttk.Label(fondo, image=self.bg_image)
        self.bg_label.place(x=0, y=0, width=1100, height=650)  

        frame1 = tk.Frame(self, bg="#FFFFFF")        
        frame1.place(x=235, y=40, width=400, height=560)

        self.logo_image = Image.open("Imagenes/LogoPapeleria2.jpeg")        
        self.logo_image = self.logo_image.resize((300, 300))
        self.logo_image = ImageTk.PhotoImage(self.logo_image)
        self.logo_label = tk.Label(frame1, image=self.logo_image, bg="#FFFFFF", borderwidth=0)
        self.logo_label.place(x=55, y=0)

        user = ttk.Label(frame1, text="Usuario", font=("Nirmala UI", 12, "bold"), background="#FFFFFF")
        user.place(x=170, y=300)
        self.username = ttk.Entry(frame1, font=("Nirmala UI", 12, "bold"))
        self.username.place(x=20, y=330, width=360, height=40)

        pas = ttk.Label(frame1, text="Contraseña", font=("Nirmala UI", 12, "bold"), background="#FFFFFF")
        pas.place(x=160, y=380)
        self.password = ttk.Entry(frame1, font=("Nirmala UI", 12, "bold"), show="*")
        self.password.place(x=20, y=410, width=360, height=40)        

        btn1 = tk.Button(frame1, text="Iniciar Sesion", font=("Nirmala UI", 12, "bold"), bg="#00a6ff", fg="white", command=self.login)
        btn1.place(x=20, y=460, width=360, height=40)

        btn2 = tk.Button(frame1, text="Registrar", font=("Nirmala UI", 12, "bold"), bg="#f980ff", fg="white", command=self.control2)
        btn2.place(x=20, y=510, width=360, height=40)                          

class Registro(tk.Frame):
    db_name = "BD_PVPapeleria.db"

    def __init__(self, padre, controlador):
        super().__init__(padre)
        self.pack()
        self.place(x=0, y=0, width=1100, height=650)
        self.controlador = controlador
        self.widgets()

    def validacion(self, user, pas):
        return len(user) > 0 and len(pas) > 0

    def eje_consulta(self, consulta, parametros=()):
        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute(consulta, parametros)
                conn.commit()
        except sqlite3.Error as e:
            messagebox.showerror(title="Error", message="Error al ejecutar la consulta: {}" .format(e))

    def registro(self):
        user = self.username.get()
        pas = self.password.get()
        key = self.key.get()
        if self.validacion(user, pas):
            if len(pas) < 6:
                messagebox.showinfo(title="Error", message="La contraseña debe tener al menos 6 caracteres")
                self.username.delete(0, 'end')
                self.password.delete(0, 'end')
                return

            else: 
                if key == "1234":
                    consulta = "INSERT INTO usuarios (id, username, password) VALUES (?, ?, ?)"
                    parametros = (None, user, pas)
                    self.eje_consulta(consulta, parametros)
                    self.control1()
                else:
                    messagebox.showerror(title="Registro", message="Codigo de registro incorrecto")
        else:
            messagebox.showerror(title="Error", message="llene sus datos")                            

    def control1(self):
        self.controlador.show_frame(Container)

    def control2(self):
        self.controlador.show_frame(Login)                               

    def widgets(self):
        fondo = tk.Frame(self, bg="#FFFFFF")
        fondo.pack()
        fondo.place(x=0, y=0, width=1100, height=650)

        self.bg_image = Image.open("Imagenes/FondoLogin2.jpg")
        self.bg_image = self.bg_image.resize((1100, 650))
        self.bg_image = ImageTk.PhotoImage(self.bg_image)
        self.bg_label = ttk.Label(fondo, image=self.bg_image)
        self.bg_label.place(x=0, y=0, width=1100, height=650)  

        frame1 = tk.Frame(self, bg="#FFFFFF")        
        frame1.place(x=235, y=40, width=400, height=560)

        user = ttk.Label(frame1, text="Usuario", font=("Nirmala UI", 12, "bold"), background="#FFFFFF")
        user.place(x=170, y=220)
        self.username = ttk.Entry(frame1, font=("Nirmala UI", 12, "bold"))
        self.username.place(x=20, y=250, width=360, height=40)

        pas = ttk.Label(frame1, text="Contraseña", font=("Nirmala UI", 12, "bold"), background="#FFFFFF")
        pas.place(x=155, y=300)
        self.password = ttk.Entry(frame1, font=("Nirmala UI", 12, "bold"), show="*")
        self.password.place(x=20, y=330, width=360, height=40)

        key = ttk.Label(frame1, text="Codigo de registro", font=("Nirmala UI", 12, "bold"), background="#FFFFFF")
        key.place(x=135, y=380)
        self.key = ttk.Entry(frame1, font=("Nirmala UI", 12, "bold"), show ="*")
        self.key.place(x=20, y=410, width=360, height=40)

        btn3 = tk.Button(frame1, text="Registrarse", font=("Nirmala UI", 12, "bold"), bg="#00a6ff", fg="white", command=self.registro)
        btn3.place(x=20, y=460, width=360, height=40)

        btn4 = tk.Button(frame1, text="Regresar", font=("Nirmala UI", 12, "bold"), bg="#f980ff", fg="white", command=self.control2)
        btn4.place(x=20, y=510, width=360, height=40)        
        