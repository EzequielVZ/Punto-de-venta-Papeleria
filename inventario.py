import sqlite3
from tkinter import *
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
import threading
import sys
import os

class Inventario(tk.Frame):

    def __init__(self, padre):
       # Constructor de la clase Inventario, recibe como parámetro el contenedor padre
       super().__init__(padre)  # Llama al constructor de la clase base (tk.Frame)
       # Llama al método widgets para inicializar y configurar los elementos gráficos de la interfaz
       self.widgets()
       # Llama al método articulos_combobox para cargar los artículos en el combobox
       self.articulos_combobox()
       # Llama al método cargar_articulos para cargar los artículos en la interfaz
       self.cargar_articulos()
       # Inicializa un temporizador para manejar eventos relacionados con los artículos (como filtrado)
       self.timer_articulos = None
       # Define la carpeta donde se almacenarán las imágenes de los artículos
       self.image_folder = "Articulos"
       # Verifica si la carpeta de imágenes existe; si no, la crea
       if not os.path.exists(self.image_folder):
           os.makedirs(self.image_folder)

    def widgets(self):

        #Esta parte es para la imagen del fondo de la ventana inventario
        fondo = tk.Frame(self, bg="#FFFFFF")
        fondo.pack()
        fondo.place(x=0, y=0, width=1100, height=650)

        self.bg_image = Image.open("Imagenes/BordeCrayolas.jpg")
        self.bg_image = self.bg_image.resize((1100, 650))
        self.bg_image = ImageTk.PhotoImage(self.bg_image)
        self.bg_label = ttk.Label(fondo, image=self.bg_image)
        self.bg_label.place(x=0, y=0, width=1100, height=650)

    #=============================================================================================================    
        #En esta sección se crea el label frame que contiene los articulos
        canvas_articulos = tk.LabelFrame(self, text="Articulos", fg="blue", bg="#FFFFFF", font=("Movie Font", 22, "bold"))
        canvas_articulos.place(x=300, y=10, width=780, height=580)

        self.canvas = tk.Canvas(canvas_articulos, bg="#FFFFFF")
        self.scrollbar = tk.Scrollbar(canvas_articulos, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg="#FFFFFF")

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
    #=============================================================================================================
        #En esta seccion se crea el label frame de busqueda de los articulos
        #y el label frame que contiene los labels de los articulos        
        lblframe_buscar = LabelFrame(self, text="Buscar", fg="blue" ,bg="#FFFFFF", font=("Movie Font", 22, "bold"))
        lblframe_buscar.place(x=10, y=10, width=280, height=80)

        self.comboboxbuscar = ttk.Combobox(lblframe_buscar, font=("Nirmala UI", 12, "bold"))
        self.comboboxbuscar.place(x=5, y=5, width=260, height=40)
        self.comboboxbuscar.bind("<<ComboboxSelected>>", self.on_combobox_select)
        self.comboboxbuscar.bind("<KeyRelease>", self.filtrar_articulos)
    #=============================================================================================================
        #Esta sección es para el label frame que contiene los labels de el articulo que se selecciono
        lblframe_seleccion = LabelFrame(self, text="Seleccionar", fg="blue",bg="#FFFFFF", font=("Movie Font", 22, "bold"))
        lblframe_seleccion.place(x=10, y=95, width=280, height=190)

        self.label1 = tk.Label(lblframe_seleccion, text="Articulo:", bg="#FFFFFF", font=("Nirmala UI", 12), wraplength=300)
        self.label1.place(x=5, y=5)

        self.label2 = tk.Label(lblframe_seleccion, text="Precio:", bg="#FFFFFF", font=("Nirmala UI", 12), wraplength=300)
        self.label2.place(x=5, y=40)

        self.label3 = tk.Label(lblframe_seleccion, text="Costo:", bg="#FFFFFF", font=("Nirmala UI", 12 ), wraplength=300)
        self.label3.place(x=5, y=70)

        self.label4 = tk.Label(lblframe_seleccion, text="Stock:", bg="#FFFFFF", font=("Nirmala UI", 12), wraplength=300)
        self.label4.place(x=5, y=100)

        self.label5 = tk.Label(lblframe_seleccion, text="Estado:", bg="#FFFFFF", font=("Nirmala UI", 12), wraplength=300)
        self.label5.place(x=5, y=130)
    #=============================================================================================================
        #Esta sección es para el label frame que contiene los botones de agregar y editar
        lblframe_botones = LabelFrame(self, text="Botones", fg="blue", bg="#FFFFFF", font=("Movie Font", 22, "bold")) 
        lblframe_botones.place(x=10, y=295, width=280, height=295)

        btn1 = tk.Button(lblframe_botones, text="Agregar", font=("Nirmala UI", 12, "bold"), fg="#3acd2b",bg="#FFFFFF", command=self.agregar_articulo)
        btn1.place(x=20, y=20, width=180, height=40)

        btn2 = tk.Button(lblframe_botones, text="Editar", font=("Nirmala UI", 12, "bold"), fg="#e22b2b",bg="#FFFFFF", command=self.editar_articulo)
        btn2.place(x=20, y=80, width=180, height=40)

    #Esta funcion es para cargar las imagenes de los articulos en el programa 
    def load_image(self):
        file_path = filedialog.askopenfilename()
        if file_path:
            image = Image.open(file_path)
            image = image.resize((200, 200), Image.LANCZOS)
            image_name = os.path.basename(file_path)
            image_save_path = os.path.join(self.image_folder, image_name)
            image.save(image_save_path) 

            self.image_tk = ImageTk.PhotoImage(image)

            self.product_image = self.image_tk
            self.image_path = image_save_path

            img_label = tk.Label(self.frameimg, image=self.image_tk)
            img_label.place(x=0, y=0, width=200, height=200)
    #Esta función es para conectar la base de datos y cargar los articulos en el combobox de busqueda
    def articulos_combobox(self):
        self.con = sqlite3.connect("BD_PVPapeleria.db")
        self.cur = self.con.cursor()
        self.cur.execute("SELECT articulo FROM articulos")
        self.articulos = [row[0] for row in self.cur.fetchall()]
        self.comboboxbuscar['values'] = self.articulos        
    #Esta función permite al usuario agregar nuevos artículos al inventario de manera interactiva,
    #incluyendo información detallada y una imagen asociada.
    def agregar_articulo(self):
        top = tk.Toplevel(self)
        top.title("agregar articulo")
        top.geometry("700x400+200+50")
        top.config(bg="#FFFFFF")
        top.resizable(False, False)

        top.transient(self.master)
        top.grab_set()
        top.focus_set()
        top.lift()

        tk.Label(top, text="Articulo:", font=("Nirmala UI", 14, "bold"), bg="#FFFFFF", fg="blue").place(x=20, y=20, width="80", height=25)
        entry_articulo = ttk.Entry(top, font=("Nirmala UI", 12, "bold"))
        entry_articulo.place(x=120, y=20, width=250, height=30)

        tk.Label(top, text="Precio:", font=("Nirmala UI", 14, "bold"), bg="#FFFFFF", fg="blue").place(x=20, y=60, width="80", height=25)
        entry_precio = ttk.Entry(top, font=("Nirmala UI", 12, "bold"))
        entry_precio.place(x=120, y=60, width=250, height=30)

        tk.Label(top, text="Costo:", font=("Nirmala UI", 14, "bold"), bg="#FFFFFF", fg="blue").place(x=20, y=100, width="80", height=25)
        entry_costo = ttk.Entry(top, font=("Nirmala UI", 12, "bold"))
        entry_costo.place(x=120, y=100, width=250, height=30)

        tk.Label(top, text="Stock:", font=("Nirmala UI", 14, "bold"), bg="#FFFFFF", fg="blue").place(x=20, y=140, width="80", height=25)
        entry_stock = ttk.Entry(top, font=("Nirmala UI", 12, "bold"))
        entry_stock.place(x=120, y=140, width=250, height=30)

        tk.Label(top, text="Estado:", font=("Nirmala UI", 14, "bold"), bg="#FFFFFF", fg="blue").place(x=20, y=180, width="80", height=25)
        entry_estado = ttk.Entry(top, font=("Nirmala UI", 12, "bold"))
        entry_estado.place(x=120, y=180, width=250, height=30)

        self.frameimg = tk.Frame(top, bg="#FFFFFF", highlightbackground="gray", highlightthickness=1)
        self.frameimg.place(x=440, y=30, width=200, height=200)

        btnimage = tk.Button(top, text="Cargar Imagen", font=("Nirmala UI", 12, "bold"), bg="#00a6ff", fg="#FFFFFF", command=self.load_image)
        btnimage.place(x=470, y=260, width=150, height=40)

        def guardar():
            articulo = entry_articulo.get()
            precio = entry_precio.get()
            costo = entry_costo.get()
            stock = entry_stock.get()
            estado = entry_estado.get()

            if not articulo or not precio or not costo or not stock or not estado:
                #lógica para guardar el artículo en la base de datos o en un archivo
                messagebox.showerror("Error", "Por favor, completa todos los campos")                
                return
            
            try:
                precio = float(precio)
                costo = float(costo)
                stock = int(stock)
            except ValueError:
                messagebox.showerror("Error", "Precio, Costo y Stock deben ser números")
                return

            if hasattr(self, 'image_path'):
                #ruta de la imagen en la base de datos o en un archivo
                image_path = self.image_path
            else:
                #ruta de la imagen por defecto si no se seleccionó ninguna
                image_path = (r"Imagenes/default.png")
                
            try: 
                self.cur.execute("INSERT INTO articulos (articulo, precio, costo, stock, estado, image_path) VALUES(?, ?, ?, ?, ?, ?)", 
                                 (articulo, precio, costo, stock, estado, image_path))
                self.con.commit()
                messagebox.showinfo("Exito", "Articulo agregado correctamente")
                top.destroy()
                self.cargar_articulos()
                self.articulos_combobox()
            except sqlite3.Error as e:
                print("Error al guardar el artículo:", e)
                messagebox.showerror("Error", "Error al guardar el artículo")   

        tk.Button(top, text="Guardar", font=("Nirmala UI", 12, "bold"), bg="green", fg="#FFFFFF", command=guardar).place(x=50, y=260, width=150, height=40)
        tk.Button(top, text="Cancelar", font=("Nirmala UI", 12, "bold"), bg="red", fg="#FFFFFF", command=top.destroy).place(x=260, y=260, width=150, height=40)
    #Esta funcion llama a la funcion _cargar_articulos para cargar los articulos en la ventana
    def cargar_articulos(self, filtro=None, categoria=None):
        self.after(0, self._cargar_articulos, filtro, categoria)
    #Esta funcion es para cargar y mostrar los artículos en la interfaz gráfica. 
    #Se conecta a la base de datos, obtiene los datos de los artículos y 
    #los organiza en un diseño de cuadrícula dentro de un contenedor desplazable.
    def _cargar_articulos(self, filtro=None, categoria=None):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        query = "SELECT articulo, precio, image_path FROM articulos"
        params = []    

        if filtro:
            query += " WHERE articulo LIKE ?"
            params.append(f'%{filtro}%')
        
        self.cur.execute(query, params)
        articulos = self.cur.fetchall()

        self.row = 0
        self.column = 0

        for articulo, precio, image_path in articulos:
            self.mostrar_articulo(articulo, precio, image_path)
    #Esta funcion se encarga de mostrar un artículo en la interfaz gráfica 
    #dentro de un contenedor desplazable.
    def mostrar_articulo(self, articulo, precio, image_path):
        article_frame = tk.Frame(self.scrollable_frame, bg="white", relief="solid")
        article_frame.grid(row=self.row, column=self.column, padx=10, pady=10) 

        if image_path and os.path.exists(image_path):
            image = Image.open(image_path)
            image = image.resize((150, 150), Image.LANCZOS)
            imagen = ImageTk.PhotoImage(image)
            image_label = tk.Label(article_frame, image=imagen)
            image_label.image = imagen
            image_label.pack(expand=True, fill="both")
        

        name_label =tk.Label(article_frame, text=articulo, bg="white", anchor="w", wraplength=150, font=("Nirmala UI", 12, "bold"))
        name_label.pack(side="top", fill="x")

        precio_label = tk.Label(article_frame, text=f"Precio: ${precio:.2f}", bg="white", anchor="w",wraplength=150, font=("Nirmala UI", 12, "bold"))
        precio_label.pack(side="bottom", fill="x")

        self.column += 1
        if self.column > 3:
            self.column = 0
            self.row += 1
    #Esta funcion se encarga de actualizar el label de los articulos seleccionados en el combobox
    #cuando se selecciona un articulo en el combobox
    def on_combobox_select(self, event):
        self.actualizar_label()
    #En esta funcion se actualizan los labels de los articulos seleccionados en el combobox
    def actualizar_label(self, event = None):
        articulo_seleccionado = self.comboboxbuscar.get() 

        try:
            self.cur.execute("SELECT articulo, precio, costo, stock, estado FROM articulos WHERE articulo=?", (articulo_seleccionado,))         
            resultado = self.cur.fetchone()

            if resultado is not None:
                articulo, precio, costo, stock, estado = resultado

                self.label1.config(text=f"Articulo: {articulo}")
                self.label2.config(text=f"Precio: ${precio:.2f}")
                self.label3.config(text=f"Costo: ${costo:.2f}")
                self.label4.config(text=f"Stock: {stock}")

                self.label5.config(text=f"Estado: {estado}")
                if estado.lower() == "activo":
                    self.label5.config(fg="green")
                elif estado.lower() == "inactivo":
                    self.label5.config(fg="red")
                else:
                    self.label5.config(fg="black")

            else:
                self.label1.config(text="Articulo no encontrado")
                self.label1.config(text="Precio N/A")
                self.label1.config(text="Costo N/A")
                self.label1.config(text="Stock N/A")
                self.label1.config(text="Estado N/A", FG="black")             
                        

        except sqlite3.Error as e:
            print("Error al obtener el artículo:", e)
            messagebox.showerror("Error", "Error al obtener el artículo")
       
    def filtrar_articulos(self, event):
        if self.timer_articulos:
            self.timer_articulos.cancel()
        self.timer_articulos = threading.Timer(0.5, self._filter_articulos)   
        self.timer_articulos.start()
    #Esta funcion se encarga de filtrar los articulos en el combobox de busqueda
    #cuando el usuario escribe en el combobox de busqueda
    def _filter_articulos(self):
        typed = self.comboboxbuscar.get()

        if typed == '':
            self.cargar_articulos()
        else:
            data = [item for item in self.articulos if typed.lower() in item.lower()]

        if data:
            self.comboboxbuscar['values'] = data
            self.comboboxbuscar.event_generate('<Down>')
        else:
            self.comboboxbuscar['values'] = ['No se encontraron resultados']
            self.comboboxbuscar.event_generate('<Down>')

        self.cargar_articulos(filtro=typed) 
    #Esta funcion se encarga de editar un articulo en la base de datos y en la interfaz grafica,
    #permitiendo al usuario modificar los detalles del articulo seleccionado.
    def editar_articulo(self):
        selected_item = self.comboboxbuscar.get()

        if not selected_item:
            messagebox.showerror("Error", "Por favor, selecciona un artículo para editar")
            return
        
        self.cur.execute("SELECT articulo, precio, costo, stock, estado, image_path FROM articulos WHERE articulo=?", (selected_item,))
        resultado = self.cur.fetchone()

        if not resultado:
            messagebox.showerror("Error", "Artículo no encontrado")
            return
        
        top = tk.Toplevel(self)
        top.title("Editar articulo")
        top.geometry("700x400+200+50")
        top.config(bg="#FFFFFF")
        top.resizable(False, False)

        top.transient(self.master)
        top.grab_set()
        top.focus_set()
        top.lift() 

        (articulo, precio, costo, stock, estado, image_path) = resultado

        tk.Label(top, text="Articulo:", font=("Nirmala UI", 12, "bold"), bg="#FFFFFF", fg="blue").place(x=20, y=20, width="80", height=25)
        entry_articulo = ttk.Entry(top, font=("Nirmala UI", 12, "bold"))
        entry_articulo.place(x=120, y=20, width=250, height=30)
        entry_articulo.insert(0, articulo)

        tk.Label(top, text="Precio:", font=("Nirmala UI", 12, "bold"), bg="#FFFFFF", fg="blue").place(x=20, y=60, width="80", height=25)
        entry_precio = ttk.Entry(top, font=("Nirmala UI", 12, "bold"))
        entry_precio.place(x=120, y=60, width=250, height=30)
        entry_precio.insert(0, precio)

        tk.Label(top, text="Costo:", font=("Nirmala UI", 12, "bold"), bg="#FFFFFF", fg="blue").place(x=20, y=100, width="80", height=25)
        entry_costo = ttk.Entry(top, font=("Nirmala UI", 12, "bold"))
        entry_costo.place(x=120, y=100, width=250, height=30)
        entry_costo.insert(0, costo)
        
        tk.Label(top, text="Stock:", font=("Nirmala UI", 12, "bold"), bg="#FFFFFF", fg="blue").place(x=20, y=140, width="80", height=25)
        entry_stock = ttk.Entry(top, font=("Nirmala UI", 12, "bold"))
        entry_stock.place(x=120, y=140, width=250, height=30)
        entry_stock.insert(0, stock)

        tk.Label(top, text="Estado:", font=("Nirmala UI", 12, "bold"), bg="#FFFFFF", fg="blue").place(x=20, y=180, width="80", height=25)
        entry_estado = ttk.Entry(top, font=("Nirmala UI", 12, "bold"))
        entry_estado.place(x=120, y=180, width=250, height=30)
        entry_estado.insert(0, estado)

        self.frameimg = tk.Frame(top, bg="#FFFFFF", highlightbackground="gray", highlightthickness=1)
        self.frameimg.place(x=440, y=30, width=200, height=200)

        if image_path and os.path.exists(image_path):
            image = Image.open(image_path)
            image = image.resize((200, 200), Image.LANCZOS)
            self.product_image = ImageTk.PhotoImage(image)
            self.image_path = image_path
            imagen_label = tk.Label(self.frameimg, image=self.product_image)
            imagen_label.pack(expand=True, fill="both")

        btnimagen = tk.Button(top, text="Cargar Imagen", font=("Nirmala UI", 12, "bold"), bg="#00a6ff", fg="#FFFFFF", command=self.load_image) 
        btnimagen.place(x=470, y=260, width=150, height=40) 

        def guardar():
            nuevo_articulo = entry_articulo.get()
            precio = entry_precio.get()
            costo = entry_costo.get()
            stock = entry_stock.get()
            estado = entry_estado.get()

            if not nuevo_articulo or not precio or not costo or not stock or not estado:
                messagebox.showerror("Error", "Por favor, completa todos los campos")
                return

            try:
                precio = float(precio)
                costo = float(costo)
                stock = int(stock)
            except ValueError:
                messagebox.showerror("Error", "Precio, Costo y Stock deben ser numeros")
                

            if hasattr(self, 'image_path'):
                #ruta de la imagen en la base de datos o en un archivo
                image_path = self.image_path
            else:
                #ruta de la imagen por defecto si no se seleccionó ninguna
                image_path = (r"Imagenes/default.png")

            self.cur.execute("UPDATE articulos SET articulo=?, precio=?, costo=?, stock=?, estado=?, image_path=? WHERE articulo=?",
                             (nuevo_articulo, precio, costo, stock, estado, image_path, selected_item)) 
            self.con.commit()

            self.articulos_combobox()

            self.after(0,lambda: self.cargar_articulos(filtro=nuevo_articulo))

            top.destroy()
            messagebox.showinfo("Exito", "Articulo editado correctamente")

        btn_guardar = tk.Button(top, text="Guardar", font=("Nirmala UI", 12, "bold"), bg="green", fg="#FFFFFF", command=guardar)
        btn_guardar.place(x=260, y=260, width=150, height=40)

