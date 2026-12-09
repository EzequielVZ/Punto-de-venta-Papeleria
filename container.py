from tkinter import *
import tkinter as tk
from ventas import Ventas
from inventario import Inventario
from clientes import Clientes
from pedidos import Pedidos
from proveedor import Proveedor
from informacion import Informacion
import sys
import os

class Container(tk.Frame):
    def __init__(self, padre, controlador):
        super().__init__(padre)
        self.controlador = controlador
        self.pack()
        self.place(x=0, y=0, width=1100, height=650)
        self.widgets()
        self.frames = {}
        self.buttons = []
        for i in (Ventas, Inventario, Clientes):
            frame = i(self)
            self.frames[i] = frame
            frame.pack()
            frame.config(bg="#FFFFFF", highlightbackground="White", highlightthickness=1)
            frame.place(x=0, y=40, width=1100, height=610)
        self.show_frames(Ventas)

    def show_frames(self, container):
        frame = self.frames[container]
        frame.tkraise()

    def ventas(self):
        self.show_frames(Ventas)

    def inventario(self):
        self.show_frames(Inventario)

    def clientes(self):
        self.show_frames(Clientes)

    def pedidos(self):
        self.show_frames(Pedidos)

    def proveedor(self):
        self.show_frames(Proveedor)

    def informacion(self):
        self.show_frames(Informacion)                        

    def widgets(self):
        frame2 = tk.Frame(self)
        frame2.place(x=0, y=0, width=1100, height=40)

        self.btn_ventas = Button(frame2, fg="Navy", text="Ventas", command=self.ventas, font=("Movie Font", 20, "bold"))
        self.btn_ventas.place(x=0, y=0, width=366, height=40)

        self.btn_inventario = Button(frame2, fg="Navy", text="Inventario", command=self.inventario, font=("Movie Font", 20, "bold"))
        self.btn_inventario.place(x=366, y=0, width=366, height=40)

        self.btn_clientes = Button(frame2, fg="Navy", text="Clientes", command=self.clientes, font=("Movie Font", 20, "bold"))
        self.btn_clientes.place(x=732, y=0, width=366, height=40)

        #self.btn_pedidos = Button(frame2, fg="Navy", text="Pedidos", command=self.pedidos, font=("Nirmala UI", 12, "bold"))
        #self.btn_pedidos.place(x=554, y=0, width=184, height=40)

        #self.btn_proveedor = Button(frame2, fg="Navy", text="Proveedor", command=self.proveedor, font=("Nirmala UI", 12, "bold"))
        #self.btn_proveedor.place(x=739, y=0, width=184, height=40)

        #self.btn_informacion = Button(frame2, fg="Navy", text="Informacion", command=self.informacion, font=("Nirmala UI", 12, "bold"))
        #self.btn_informacion.place(x=923, y=0, width=184, height=40)

        self.buttons = [self.btn_ventas, self.btn_inventario, self.btn_clientes] #, self.btn_pedidos, self.btn_proveedor, self.btn_informacion]