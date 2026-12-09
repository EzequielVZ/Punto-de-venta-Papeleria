# Punto de Venta - Papelería Doña Rosy

Aplicación de escritorio en **Python** y **Tkinter** para la gestión de un punto de venta de papelería, desarrollada como proyecto escolar de Ingeniería de Software.

## Funcionalidades principales

- **Autenticación y registro de usuarios** (`login.py`): inicio de sesión y registro con validación contra base de datos SQLite.
- **Módulo de Ventas** (`ventas.py`):
  - Búsqueda y filtrado de productos con consulta de stock disponible.
  - Carrito de venta (agregar, editar, eliminar artículos y limpiar lista).
  - Registro de ventas con cálculo de total y actualización de inventario.
  - Historial de ventas realizadas con filtros por número de factura y cliente.
  - Generación automática de facturas en PDF (`facturas/`).
- **Módulo de Inventario** (`inventario.py`):
  - Visualización de artículos con imágenes (`Articulos/`).
  - Búsqueda y filtrado de productos.
  - Alta y edición de artículos (nombre, precio, costo, stock, estado e imagen).
- **Base de datos local** (`BD_PVPapeleria.db`): persistencia en SQLite incluida con datos de ejemplo.

## Estructura del proyecto

```text
.
├── index.py             # Punto de entrada de la aplicación
├── manager.py           # Ventana principal y navegación entre vistas
├── container.py         # Contenedor de módulos (Ventas, Inventario, Clientes)
├── login.py             # Inicio de sesión y registro
├── ventas.py            # Gestión de ventas y generación de facturas PDF
├── inventario.py        # Gestión de artículos y stock
├── clientes.py          # Módulo de clientes
├── pedidos.py           # Módulo de pedidos
├── proveedor.py         # Módulo de proveedores
├── informacion.py       # Módulo de información
├── BD_PVPapeleria.db    # Base de datos SQLite
├── Articulos/           # Imágenes de los productos
├── Imagenes/            # Fondos y logotipos de la interfaz
├── Borrador/            # Bocetos iniciales de la interfaz
├── facturas/            # Carpeta donde se guardan las facturas PDF generadas
└── requirements.txt     # Dependencias de Python
```

## Requisitos

- Python 3.8 o superior
- `Pillow`
- `reportlab`

## Instalación y ejecución

1. Clona este repositorio:
   ```bash
   git clone https://github.com/EzequielVZ/Punto-de-venta-Papeleria.git
   cd Punto-de-venta-Papeleria
   ```

2. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```

3. Ejecuta la aplicación:
   ```bash
   python index.py
   ```
