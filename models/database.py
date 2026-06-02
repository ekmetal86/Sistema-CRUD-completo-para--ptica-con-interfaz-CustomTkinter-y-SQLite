import sqlite3
import os

# Definimos la ruta de la base de datos para que sea fácil de encontrar
DB_PATH = "inventario_optica.db"

def obtener_conexion():
    """Crea una conexión a la base de datos SQLite."""
    conexion = sqlite3.connect(DB_PATH)
    # Importante: Activar el soporte de llaves foráneas
    conexion.execute("PRAGMA foreign_keys = ON;")
    return conexion

def crear_tablas():
    """Crea las tablas necesarias si no existen."""
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    # 1. Tabla de Proveedores
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS proveedores (
        id_proveedor INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT UNIQUE NOT NULL COLLATE NOCASE,
        telefono TEXT,
        email TEXT,
        direccion TEXT
    )
    """)

    # 2. Tabla de Marcas
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS marcas (
        id_marca INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT UNIQUE NOT NULL COLLATE NOCASE
    )
    """)

    # 3. Tabla de Anteojos (Propiedades físicas) con CANDADO DE UNICIDAD
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS anteojos (
        id_anteojo INTEGER PRIMARY KEY AUTOINCREMENT,
        id_marca INTEGER NOT NULL,
        id_proveedor INTEGER NOT NULL,
        modelo TEXT NOT NULL COLLATE NOCASE,
        forma TEXT,
        color TEXT,
        ruta_foto TEXT,
        activo INTEGER DEFAULT 1,
        FOREIGN KEY (id_marca) REFERENCES marcas(id_marca),
        FOREIGN KEY (id_proveedor) REFERENCES proveedores(id_proveedor),
        UNIQUE(id_marca, modelo, color) -- 🔥 EL CANDADO: Evita que el mismo anteojo exista dos veces
    )
    """)

    # 4. Tabla de Movimientos (Precios, Stock y Fechas)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS movimientos (
        id_movimiento INTEGER PRIMARY KEY AUTOINCREMENT,
        id_anteojo INTEGER NOT NULL,
        tipo_movimiento TEXT NOT NULL, -- 'INGRESO' o 'VENTA'
        cantidad INTEGER NOT NULL,
        precio_unitario REAL NOT NULL,
        fecha TEXT NOT NULL, -- Formato YYYY-MM-DD
        FOREIGN KEY (id_anteojo) REFERENCES anteojos(id_anteojo)
    )
    """)

    conexion.commit()
    conexion.close()
    print("Base de datos y tablas creadas correctamente.")

if __name__ == "__main__":
    crear_tablas()

### Tu tarea:
# 1. Asegúrate de tener el **`(venv)`** activo en la terminal.
# 2. Ejecuta el archivo desde la terminal escribiendo: `python models/database.py`.
# 3. Deberías ver el mensaje: *"Base de datos y tablas creadas correctamente"*.
# 4. Fijate si apareció el archivo `inventario_optica.db` en tu carpeta principal.

# Confirmame si lograste ejecutarlo y si ves el archivo de la base de datos para que pasemos al **Paso 2: El Controlador de Carga Masiva**.