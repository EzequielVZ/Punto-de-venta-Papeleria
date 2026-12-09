import sqlite3
from tkinter import *
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from PIL import Image, ImageTk
import  datetime
import threading
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
import os
import sys

class Ventas(tk.Frame):
    db_name = "BD_PVPapeleria.db"

    def __init__(self, padre):
        super().__init__(padre)
        self.numero_factura = self.obtener_numero_factura_actual()
        self.productos_seleccionados = []
        self.widgets()
        self.cargar_productos()
        self.timer_producto = None

    #Esta funcion se encarga de obtener el numero de factura actual, si no hay ninguna factura se inicia en 1
    def obtener_numero_factura_actual(self):
        try: 
            conn = sqlite3.connect(self.db_name)
            c = conn.cursor()
            c.execute("SELECT MAX(factura) FROM ventas")
            last_invoice_number = c.fetchone()[0]
            conn.close()
            return last_invoice_number + 1 if last_invoice_number is not None else 1  
        except sqlite3.Error as e:
            print(f"Error al obtener el numero de factura: {e}")
            return 1
    
    #Esta funcion se encarga de cargar los productos en la entrada de productos    
    def cargar_productos(self):  
        try:
            conn = sqlite3.connect(self.db_name)
            c = conn.cursor()
            c.execute("SELECT articulo FROM articulos")
            self.products = [producto[0] for producto in c.fetchall()]
            self.entry_producto["values"] = self.products
            conn.close()
        except sqlite3.Error as e:
            print(f"Error al cargar los productos:", e)
    
    #Esta funcion se encarga de filtrar los productos en la entrada de productos
    def filtrar_productos(self, event):
        if  self.timer_producto:
             self.timer_producto.cancel()
        self.timer_producto = threading.Timer(0.5, self._filter_products)
        self.timer_producto.start()
    
    #Esta funcion se encarga de filtrar los productos en la entrada de productos
    def _filter_products(self):
        typed = self.entry_producto.get()

        if typed == '':
            data = self.products
        else:
            data = [item for item in self.products if typed.lower() in item.lower()] 

        if data:
            self.entry_producto['values'] = data
            self.entry_producto.event_generate('<Down>')
        else:
            self.entry_producto['values'] = ['No se encontraron resultados'] 
            self.entry_producto.event_generate('<Down>')
            self.entry_producto.delete(0, tk.END)

    #Esta funcion se encarga de cargar los datos del cliente para agregar productos a la venta
    def agregar_articulo(self):
        cliente = self.entry_cliente.get()
        producto = self.entry_producto.get()
        cantidad = self.entry_cantidad.get()

        if not cliente:
            messagebox.showerror("Error", "Por favor, seleccione un cliente.")

        if not producto:
            messagebox.showerror("Error", "Por favor, seleccione un producto.")

        if not cantidad.isdigit() or int(cantidad) <= 0:
            messagebox.showerror("Error", "Por favor, ingrese una cantidad valida.")
            return             
        
        cantidad = int(cantidad)
        cliente = self.entry_cliente.get()

        try:
            conn = sqlite3.connect(self.db_name)
            c = conn.cursor()
            c.execute("SELECT precio, costo, stock FROM articulos WHERE articulo=?", (producto,))
            resultado = c.fetchone()
            if resultado is None:
                messagebox.showerror("Error", "El producto no existe.")
                return
            
            precio, costo, stock = resultado

            if cantidad > stock:
                messagebox.showerror("Error", "stock insuficiente. Solo hay {stock} unidades disponibles.")                

            total = precio * cantidad
            total_cop = "{:.0f}".format(total)

            self.tre.insert("", "end", values=(self.numero_factura, cliente, producto, "{:,.0f}".format(precio), cantidad, total_cop))
            self.productos_seleccionados.append((self.numero_factura, cliente, producto, precio, cantidad, total_cop, costo))

            conn.close()

            self.entry_producto.set('')
            self.entry_cantidad.delete(0, END)

        except sqlite3.Error as e:
            print(f"Error al agregar el articulo:", e)

        self.calcular_precio_total()
    
    #Esta funcion se encarga de calcular el precio total de la venta
    def calcular_precio_total(self):
        total_pagar = sum(float(str(self.tre.item(item)["values"][-1]).replace("","").replace(",", "")) for item in self.tre.get_children())
        total_pagar_cop = "{:.0f}".format(total_pagar)
        self.label_precio_total.config(text=f"Total a pagar: $ {total_pagar_cop}")
    
    #Esta funcion se encarga de actualizar el stock del producto seleccionado
    def actualizar_stock(self, event=None): 
        producto_seleccionado = self.entry_producto.get()

        try:
            conn = sqlite3.connect(self.db_name)
            c = conn.cursor()
            c.execute("SELECT stock FROM articulos WHERE articulo=?", (producto_seleccionado,))
            stock = c.fetchone()
            conn.close()

            self.label_stock.config(text=f"Stock: {stock}")
        except sqlite3.Error as e:
            print(f"Error al obtener el stock del producto:", e)    

    #Esta funcion se encarga de comprobar si el producto ya fue agregado a la venta para realizar el pago             
    def realizar_pago(self):
        if not self.tre.get_children():
            messagebox.showerror("Error", "No hay productos seleccionados para realizar el pago.")
            return

        total_venta = sum(float(item[5].replace(" ","").replace(",", "")) for item in self.productos_seleccionados)

        total_formateado = "{:,.0f}".format(total_venta)

        #Configuracion de la ventana de pago
        ventana_pago = tk.Toplevel(self)
        ventana_pago.title("Realizar Pago")
        ventana_pago.geometry("400x400+450+80")
        ventana_pago.config(bg="#FFFFFF")
        ventana_pago.resizable(False, False)
        ventana_pago.transient(self.master)
        ventana_pago.grab_set()
        ventana_pago.focus_set()
        ventana_pago.lift()

        label_titulo = tk.Label(ventana_pago, text="Realizar Pago", font=("Nirmala UI", 20, "bold"), fg="#145a32", bg="#FFFFFF")
        label_titulo.place(x=70, y=10)

        label_total = tk.Label(ventana_pago, text=f"Total a pagar: {total_formateado}", font=("Nirmala UI", 16, "bold"), fg="#145a32", bg="#FFFFFF")
        label_total.place(x=80, y=100)

        label_monto = tk.Label(ventana_pago, text="Ingrese el monto pagado: ", font=("Nirmala UI", 16, "bold"), fg="#145a32", bg="#FFFFFF")
        label_monto.place(x=80, y=160)

        entry_monto = ttk.Entry(ventana_pago, font=("Nirmala UI", 20))
        entry_monto.place(x=80, y=210, width=240, height=40)

        button_confirmar_pago = tk.Button(ventana_pago, text="Confirmar Pago", font=("Nirmala UI", 16, "bold"), fg="#FFFFFF", bg="green", command=lambda: self.procesar_pago(entry_monto.get(), ventana_pago, total_venta))
        button_confirmar_pago.place(x=80, y=270, width=240, height=40)
    
    #Esta funcion se encarga de procesar el pago y guardar la venta en la base de datos
    def procesar_pago(self, cantidad_pagada, ventana_pago, total_venta):
        cantidad_pagada = float(cantidad_pagada)
        cliente = self.entry_cliente.get()
        
        if cantidad_pagada < total_venta:
            messagebox.showerror("Error", "El monto pagado es menor al total de la venta.")
            return
        
        cambio = cantidad_pagada - total_venta

        total_formateado = "{:,.0f}".format(total_venta)

        mensaje = f"Total: {total_formateado} \nCantidad pagada: {cantidad_pagada:,.0f} \nCambio: {cambio:,.0f}"
        messagebox.showinfo("Pago Realizado", mensaje)

        try:
            conn = sqlite3.connect(self.db_name)
            c = conn.cursor()

            fecha_actual = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
            hora_actual = datetime.datetime.now().strftime("%H:%M:%S")

            for item in self.productos_seleccionados: 
                factura, cliente, producto, precio, cantidad, total, costo = item
                c.execute("INSERT INTO ventas(factura, cliente, articulo, precio, cantidad, total, fecha, hora, costo) VALUES (?,?,?,?,?,?,?,?,?)", 
                        (factura, cliente, producto, precio, cantidad, total.replace(" ","").replace(",", ""), fecha_actual, hora_actual, costo * cantidad))

                c.execute("UPDATE articulos SET stock = stock - ? WHERE articulo = ?", (cantidad, producto))

            conn.commit()

            self.generar_factura_pdf(total_venta, cliente)

        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Error al registrar la venta: {e}")

        self.numero_factura += 1
        self.label_numero_factura.config(text=str(self.numero_factura))

        self.productos_seleccionados = []
        self.limpiar_campos() 

        ventana_pago.destroy()

    #Esta funcion se encarga de eliminar el producto que queda seleccionado, al hacer una venta  
    def limpiar_campos(self):  
        for item in self.tre.get_children(): 
            self.tre.delete(item)
        self.label_precio_total.config(text="Total a pagar: $ 0 ")

        self.entry_producto.set('')
        self.entry_cantidad.delete(0, END)
    
    #Esta funcion se encarga de limpiar la tabla de ventas y los productos seleccionados
    def limpiar_lista(self):
        self.tre.delete(*self.tre.get_children())
        self.productos_seleccionados.clear()
        self.calcular_precio_total()
    
    #Esta funcion se encarga de eliminar el articulo seleccionado de la tabla de ventas 
    def eliminar_articulo(self):
        item_seleccionado = self.tre.selection()
        if not item_seleccionado:
            messagebox.showerror("Error", "Seleccione un articulo para eliminar.")
            return

        item_id = item_seleccionado[0]
        valores_item = self.tre.item(item_id)["values"]
        factura, cliente, articulo, precio, cantidad, total = valores_item

        self.tre.delete(item_id)

        self.productos_seleccionados = [producto for producto in self.productos_seleccionados if producto[2] != articulo]

        self.calcular_precio_total()

    #Esta funcion se encarga de editar el articulo seleccionado en la tabla de ventas
    def editar_articulo(self):
        selected_item = self.tre.selection()
        if not selected_item:
            messagebox.showerror("Error", "Seleccione un articulo para editar.")
            return
        
        item_values = self.tre.item(selected_item[0], 'values')
        if not item_values:            
            return
        
        current_producto = item_values[2]
        current_cantidad = item_values[4]

        new_cantidad = simpledialog.askinteger("Editar articulo", "Ingrese la nueva cantidad: ", initialvalue=current_cantidad)

        if new_cantidad is not None:
            try: 
                conn = sqlite3.connect(self.db_name)
                c = conn.cursor()
                c.execute("SELECT precio, costo, stock FROM articulos WHERE articulo=?", (current_producto,))
                resultado = c.fetchone()
                
                if resultado is None:
                    messagebox.showerror("Error", "Producto no encontrado")
                    
                precio, costo, stock = resultado

                if new_cantidad > stock:
                    messagebox.showerror("Error", "Stock insuficiente. Solo hay {stock} unidades disponibles") 
                    return
                
                total = precio * new_cantidad
                total_cop = "{:,.0f}".format(total)

                self.tre.item(selected_item[0], values=(self.numero_factura, self.entry_cliente.get(), current_producto, "{:,.0f}".format(precio), new_cantidad, total_cop))
                
                for idx, producto in enumerate(self.productos_seleccionados):
                    if producto[2] == current_producto:
                        self.productos_seleccionados[idx] = (self.numero_factura, self.entry_cliente.get(), current_producto, precio, new_cantidad, total_cop, costo)
                        break

                conn.close()

                self.calcular_precio_total()
            except sqlite3.Error as e:
                print("Error al editar el articulo: ", e)
    
    #Esta funcion de encarga de mostrar las ventas realizadas en una ventana nueva
    def ver_ventas_realizadas(self):
        try:
            conn = sqlite3.connect(self.db_name)
            c = conn.cursor()
            c.execute("SELECT * FROM ventas")
            ventas = c.fetchall()
            conn.close()

            ventana_ventas = tk.Toplevel(self)
            ventana_ventas.title("Ventas Realizadas")
            ventana_ventas.geometry("1100x650+120+20")
            ventana_ventas.configure(bg="#FFFFFF")
            ventana_ventas.resizable(False, False)
            ventana_ventas.transient(self.master)
            ventana_ventas.grab_set()
            ventana_ventas.focus_set()
            ventana_ventas.lift()


            #Esta funcion se encarga de mostrar las las ventas realizadas, y filtrar por cliente o factura
            def filtrar_ventas():
                factura_a_buscar = entry_factura.get()
                cliente_a_buscar = entry_cliente.get()
                for item in tree.get_children():
                    tree.delete(item)

                ventas_filtradas = [
                    venta for venta in ventas 
                    if(str(venta[0]) == factura_a_buscar or not factura_a_buscar) and
                    (venta[1].lower() == cliente_a_buscar.lower() or not cliente_a_buscar)
                ] 

                for venta in ventas_filtradas:
                    venta = list(venta)
                    venta[3] = "{:,.0f}".format(venta[3])
                    venta[5] = "{:,.0f}".format(venta[5])
                    venta[6] = datetime.datetime.strptime(venta[6], "%Y-%m-%d").strftime("%d-%m-%Y")
                    tree.insert("", "end", values=venta)

            label_ventas_realizadas = tk.Label(ventana_ventas, text="Ventas Realizadas", font=("Nirmala UI", 20, "bold"), fg="#145a32", bg="#FFFFFF")
            label_ventas_realizadas.place(x=350, y=20)

            filtro_frame = tk.Frame(ventana_ventas, bg="#FFFFFF")
            filtro_frame.place(x=20, y=60, width=1060, height=60)

            label_factura = tk.Label(filtro_frame, text="Numero de Factura:", font=("Nirmala UI", 16, "bold"), fg="#145a32", bg="#FFFFFF")  
            label_factura.place(x=10, y=15)  

            entry_factura = ttk.Entry(filtro_frame, font=("Nirmala UI", 16))
            entry_factura.place(x=200, y=10, width=200, height=40)

            label_cliente = tk.Label(filtro_frame, text="Cliente:", font=("Nirmala UI", 16, "bold"), fg="#145a32", bg="#FFFFFF")  
            label_cliente.place(x=420, y=15)  

            entry_cliente = ttk.Entry(filtro_frame, font=("Nirmala UI", 16))
            entry_cliente.place(x=620, y=10, width=200, height=40)

            btn_filtrar = tk.Button(filtro_frame, text="Filtrar", font=("Nirmala UI", 16, "bold"), fg="#FFFFFF", bg="green", command=filtrar_ventas)
            btn_filtrar.place(x=840, y=10)

            tree_frame = tk.Frame(ventana_ventas, bg="#FFFFFF")
            tree_frame.place(x=20, y=130, width=1060, height=500)

            Scrollbar_y = ttk.Scrollbar(tree_frame)
            Scrollbar_y.pack(side=RIGHT, fill=Y)

            Scrollbar_x = ttk.Scrollbar(tree_frame, orient=HORIZONTAL)
            Scrollbar_x.pack(side=BOTTOM, fill=X)

            tree = ttk.Treeview(tree_frame, columns=("Factura", "Cliente", "Producto", "Precio", "Cantidad", "Total", "Fecha", "Hora"), show="headings")
            tree.pack(expand=True, fill=BOTH)

            Scrollbar_y.config(command=tree.yview)
            Scrollbar_x.config(command=tree.xview)

            tree.heading("Factura", text="Factura")
            tree.heading("Cliente", text="Cliente")
            tree.heading("Producto", text="Producto")
            tree.heading("Precio", text="Precio")
            tree.heading("Cantidad", text="Cantidad")
            tree.heading("Total", text="Total")
            tree.heading("Fecha", text="Fecha")
            tree.heading("Hora", text="Hora")

            tree.column("Factura", width=60, anchor="center")
            tree.column("Cliente", width=120, anchor="center")
            tree.column("Producto", width=120, anchor="center")
            tree.column("Precio", width=80, anchor="center")
            tree.column("Cantidad", width=80, anchor="center")
            tree.column("Total", width=80, anchor="center")
            tree.column("Fecha", width=80, anchor="center")
            tree.column("Hora", width=80, anchor="center")

            for venta in ventas:
                venta = list(venta)
                venta[3] = "{:,.0f}".format(venta[3])
                venta[5] = "{:,.0f}".format(venta[5])
                venta[6] = datetime.datetime.strptime(venta[6], "%Y-%m-%d %H:%M").strftime("%d/%m/%Y")
                tree.insert("", "end", values=venta)

        except sqlite3.Error as e:
            messagebox.showerror("Error","Error al obtener las ventas: ", e) 

    def generar_factura_pdf(self, total_venta, cliente):
        try:
            factura_path = f"facturas/Factura_{self.numero_factura}.pdf"
            c = canvas.Canvas(factura_path, pagesize=letter)

            empresa_nombre = "Papeleria Doña Rosy"
            empresa_direccion = "Calle mariano matamoros #140"  
            empresa_telefono = "Tel: 9331686206"  
            empresa_whatsapp = "WhatsApp: 9331238490" 

            c.setFont("Helvetica", 18)
            c.setFillColor(colors.darkblue)
            c.drawCentredString(300, 750, "FACTURA DE VENTA")

            c.setFillColor(colors.black)
            c.setFont("Helvetica", 12, "bold")
            c.drawString(50, 710, f"{empresa_nombre}")
            c.setFont("Helvetica", 12)
            c.drawString(50, 690, f"Direccion: {empresa_direccion}")
            c.drawString(50, 670, f"telefono: {empresa_telefono}")
            c.drawString(50, 650, f"Whatsapp: {empresa_whatsapp}")

            c.setLineWidth(0.5)
            c.setStrokeColor(colors.black)
            c.line(50, 620, 550, 620)

            c.setFont("Helvetica", 12)
            c.drawString(50, 600, f"Numero de factura: {self.numero_factura}")
            c.drawString(50, 580, f"Fecha: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            c.line(50, 650, 550, 650)

            c.drawString(50, 540, f"Cliente: {cliente}")
            c.drawString(50, 520, f"Descripcion de productos: ")

            y_offset = 500
            c.setFont("Helvetica", 12, "bold")
            c.drawString(70, y_offset, "Producto")
            c.drawString(270, y_offset, "Cantidad")
            c.drawString(370, y_offset, "Precio")
            c.drawString(470, y_offset, "Total")

            c.line(50, y_offset - 10, 550, y_offset - 10)
            y_offset -= 30
            c.setFont("Helvetica", 12)
            for item in self.productos_seleccionados:
                factura, cliente, producto, precio, cantidad, total, costo = item
                c.drawString(70, y_offset, producto)
                c.drawString(270, y_offset, str(cantidad))
                c.drawString(370, y_offset, "${:,.2f}".format(precio))
                c.drawString(470, y_offset, total)
                y_offset -= 20

            c.line(50, y_offset, 550, y_offset)
            y_offset -= 20

            c.setFont("Helvetica", 14, "bold")
            c.setFillColor(colors.darkblue)
            c.drawString(50, y_offset, "Total a pagar: $ {total_venta:,.2f}")
            c.setFillColor(colors.black)
            c.setFont("Helvetica", 12)

            y_offset -= 20
            c.line(50, y_offset, 550, y_offset)

            c.setFont("Helvetica", 16) 
            c.drawString(150, y_offset - 60, "Gracias por su compra!")  

            y_offset -= 100
            c.setFont("Helvetica", 10)
            c.drawString(50, y_offset, "Terminos y condiciones:")
            c.drawString(50, y_offset - 20, "1. Los productos no tienen garantia, pero si se aceptan cambios dentro de los 3 dias siguientes a la compra.")
            c.drawString(50, y_offset - 40, "2. Los cambios solo se aceptan con el ticket de compra.")
            c.drawString(50, y_offset - 60, "3. No se aceptan devoluciones de dinero.")
            c.drawString(50, y_offset - 80, "4. Los precios pueden variar sin previo aviso.")

            c.save()

            messagebox.showinfo("factura generada", f"Se ha generado la factura en: {factura_path}")

            os.startfile(os.path.abspath(factura_path))

        except Exception as e:
            messagebox.showerror("Error", f"Error al generar la factura: {e}")     

    #En esta sección se crean los widgets de la ventana de ventas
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

        #En esta sección se crean el widget que se encuentra en la parte superior de ventas
        labelframe = tk.LabelFrame(self, text="Ventas", font=("Movie Font", 26, "bold"), fg="Green", bg="#FFFFFF")
        labelframe.place(x=25, y=10, width=1045, height=220)
        
        #En esta sección se crea el label y la entrada para el cliente
        label_cliente = tk.Label(labelframe, text="Cliente:", font=("Nirmala UI", 16, "bold"), fg="#145a32", bg="#FFFFFF")
        label_cliente.place(x=10, y=11)
        self.entry_cliente = ttk.Combobox(labelframe, font=("Nirmala UI", 16))
        self.entry_cliente.place(x=120, y=8, width=260, height=40)

        #En esta sección se crea el label y la entrada para el producto
        label_producto = tk.Label(labelframe, text="Producto:", font=("Nirmala UI", 16, "bold"), fg="#145a32", bg="#FFFFFF")
        label_producto.place(x=10, y=70)
        self.entry_producto = ttk.Combobox(labelframe, font=("Nirmala UI", 16))
        self.entry_producto.place(x=120, y=66, width=260, height=40)
        self.entry_producto.bind('<KeyRelease>', self.filtrar_productos)

        #En esta sección se crea el label y la entrada para la cantidad
        label_cantidad = tk.Label(labelframe, text="Cantidad:", font=("Nirmala UI", 16, "bold"), fg="#145a32", bg="#FFFFFF")
        label_cantidad.place(x=500, y=11)
        self.entry_cantidad = ttk.Entry(labelframe, font=("Nirmala UI", 16))
        self.entry_cantidad.place(x=610, y=8, width=100, height=40)

        #En esta seccion se crea el label para mostrar en la ventana el stock del producto
        self.label_stock = tk.Label(labelframe, text="Stock:", font=("Nirmala UI", 16, "bold"), fg="#145a32", bg="#FFFFFF")
        self.label_stock.place(x=500, y=70)
        self.entry_producto.bind("<<ComboboxSelected>>", self.actualizar_stock)

        #En esta seccion se crea el label para mostrar en la ventana el numero de factura
        label_factura = tk.Label(labelframe, text="Factura:", font=("Nirmala UI", 16, "bold"), fg="#145a32", bg="#FFFFFF")
        label_factura.place(x=750, y=11)

        self.label_numero_factura = tk.Label(labelframe, text=f"{self.numero_factura}", font=("Nirmala UI", 16, "bold"), fg="#145a32", bg="#FFFFFF")
        self.label_numero_factura.place(x=950, y=11)

        #Estos botones son para agregar, eliminar, editar y limpiar los datos de la tabla        
        boton_agregar = tk.Button(labelframe, text="Agregar", font=("Nirmala UI", 16, "bold"), fg="#FFFFFF", bg="green", command=self.agregar_articulo)
        boton_agregar.place(x=90, y=120, width=200, height=40)

        boton_eliminar = tk.Button(labelframe, text="Eliminar", font=("Nirmala UI", 16, "bold"), fg="#FFFFFF", bg="#c0392b", command=self.eliminar_articulo)
        boton_eliminar.place(x=310, y=120, width=200, height=40)

        boton_editar = tk.Button(labelframe, text="Editar", font=("Nirmala UI", 16, "bold"), fg="#FFFFFF", bg="#f1c40f", command=self.editar_articulo)
        boton_editar.place(x=530, y=120, width=200, height=40)

        boton_limpiar = tk.Button(labelframe, text="Limpiar", font=("Nirmala UI", 16, "bold"), fg="#FFFFFF", bg="#3498db", command=self.limpiar_lista) 
        boton_limpiar.place(x=750, y=120, width=200, height=40)

        #En este frame se crea la tabla para mostrar los datos de las ventas
        treFrame = tk.Frame(self, bg="#FFFFFF")
        treFrame.place(x=60, y=240, width=980, height=300)

        scrol_y = ttk.Scrollbar(treFrame)
        scrol_y.pack(side=RIGHT, fill=Y)

        scrol_x = ttk.Scrollbar(treFrame, orient=HORIZONTAL)
        scrol_x.pack(side=BOTTOM, fill=X)
        
        #En esta seccion se configura la tabla que se muestra en el frame anterior
        self.tre = ttk.Treeview(treFrame, yscrollcommand=scrol_y.set, xscrollcommand=scrol_x.set, height=40, columns=("Factura", "Cliente", "Producto", "Precio", "Cantidad","Total"), show="headings")
        self.tre.pack(expand=True, fill=BOTH)

        scrol_y.config(command=self.tre.yview)
        scrol_x.config(command=self.tre.xview)

        self.tre.heading("Factura", text="Factura")
        self.tre.heading("Cliente", text="Cliente")
        self.tre.heading("Producto", text="Producto")
        self.tre.heading("Precio", text="Precio")
        self.tre.heading("Cantidad", text="Cantidad")
        self.tre.heading("Total", text="Total")

        self.tre.column("Factura", width=70, anchor="center")
        self.tre.column("Cliente", width=250, anchor="center")
        self.tre.column("Producto", width=250, anchor="center")
        self.tre.column("Precio", width=120, anchor="center")
        self.tre.column("Cantidad", width=120, anchor="center")
        self.tre.column("Total", width=150, anchor="center")

        self.label_precio_total = tk.Label(self, text="Total a pagar: $ 0 ", font=("Nirmala UI", 16, "bold"), fg="black", bg="#FFFFFF")
        self.label_precio_total.place(x=680, y=550)

        boton_pagar = tk.Button(self, text="Pagar", font=("Nirmala UI", 16, "bold"), fg="#FFFFFF", bg="green", command=self.realizar_pago)
        boton_pagar.place(x=70, y=550, width=180, height=40)

        boton_ver_ventas = tk.Button(self, text="Ver Ventas realizadas", font=("Nirmala UI", 16, "bold"), fg="#FFFFFF", bg="#3498db", command=self.ver_ventas_realizadas)
        boton_ver_ventas.place(x=290, y=550, width=280, height=40)            