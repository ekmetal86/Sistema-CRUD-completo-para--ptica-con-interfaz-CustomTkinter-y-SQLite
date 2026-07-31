import sqlite3
import os

# ==============================================================================
# 1. RUTA ABSOLUTA DINÁMICA
# ==============================================================================
# os.path.abspath(__file__) -> Obtiene la ruta de database.py
# os.path.dirname(...) x2    -> Sube dos niveles hasta la raíz del proyecto.
# Esto asegura que "inventario_optica.db" SIEMPRE se cree/abra en la raíz,
# independientemente de desde qué carpeta ejecutes el programa o el .exe
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "inventario_optica.db")


# ==============================================================================
# 2. CONEXIÓN Y CONFIGURACIÓN
# ==============================================================================
def obtener_conexion():
    """
    Crea y retorna una conexión limpia a la base de datos SQLite.
    
    IMPORTANTE: Por defecto, SQLite NO fuerza las Claves Foráneas (Foreign Keys).
    Ejecutamos 'PRAGMA foreign_keys = ON;' en cada conexión para evitar que se 
    puedan borrar marcas o proveedores asignados a anteojos existentes.
    """
    conexion = sqlite3.connect(DB_PATH)
    conexion.execute("PRAGMA foreign_keys = ON;")
    return conexion


# ==============================================================================
# 3. FUNCIONES HELPER (PRINCIPIO DRY)
# ==============================================================================
def calcular_stock_remanente(cursor, id_anteojo):
    """
    Calcula el stock real acumulado analizando el historial inmutable de movimientos:
    Sumatoria de INGRESO minus Sumatoria de VENTA.
    """
    cursor.execute("""
        SELECT 
            SUM(CASE WHEN tipo_movimiento = 'INGRESO' THEN cantidad ELSE 0 END) -
            SUM(CASE WHEN tipo_movimiento = 'VENTA' THEN cantidad ELSE 0 END) AS stock_total
        FROM movimientos
        WHERE id_anteojo = ?
    """, (id_anteojo,))
    
    resultado = cursor.fetchone()
    if resultado and resultado[0] is not None:
        return max(0, resultado[0])
    return 0

# ==============================================================================
# 4. INICIALIZACIÓN DEL ESQUEMA (TABLAS)
# ==============================================================================
def crear_tablas():
    """
    Crea las tablas relacionales e inserta los registros genéricos iniciales.
    Si las tablas ya existen, no hace nada.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        # Tabla: Proveedores
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS proveedores (
            id_proveedor INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT UNIQUE NOT NULL COLLATE NOCASE,
            telefono TEXT,
            email TEXT,
            direccion TEXT
        )
        """)

        # Tabla: Marcas
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS marcas (
            id_marca INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT UNIQUE NOT NULL COLLATE NOCASE
        )
        """)

        # Tabla: Anteojos (Ficha de Producto)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS anteojos (
            id_anteojo INTEGER PRIMARY KEY AUTOINCREMENT,
            id_marca INTEGER NOT NULL DEFAULT 1,
            id_proveedor INTEGER NOT NULL DEFAULT 1,
            modelo TEXT NOT NULL COLLATE NOCASE,
            forma TEXT,
            color TEXT,
            ruta_foto TEXT,
            activo INTEGER DEFAULT 1,
            FOREIGN KEY (id_marca) REFERENCES marcas(id_marca) ON DELETE RESTRICT,
            FOREIGN KEY (id_proveedor) REFERENCES proveedores(id_proveedor) ON DELETE RESTRICT,
            UNIQUE(id_marca, modelo, color)
        )
        """)

        # Tabla: Movimientos (Auditoría de Stock)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS movimientos (
            id_movimiento INTEGER PRIMARY KEY AUTOINCREMENT,
            id_anteojo INTEGER NOT NULL,
            tipo_movimiento TEXT NOT NULL CHECK(tipo_movimiento IN ('INGRESO', 'VENTA', 'BAJA')), 
            cantidad INTEGER NOT NULL CHECK(cantidad > 0),
            fecha TEXT NOT NULL,           
            FOREIGN KEY (id_anteojo) REFERENCES anteojos(id_anteojo) ON DELETE CASCADE
        )
        """)

        # Insertar registros genéricos por defecto (para evitar errores si no se selecciona marca/proveedor)
        cursor.execute("INSERT OR IGNORE INTO marcas (id_marca, nombre) VALUES (1, 'Genérica');")
        cursor.execute("INSERT OR IGNORE INTO proveedores (id_proveedor, nombre) VALUES (1, 'Proveedor Genérico');")

        conexion.commit()
        print("✅ Base de datos verificada e inicializada correctamente.")

    except sqlite3.Error as e:
        conexion.rollback()
        print(f"❌ Error crítico al inicializar la base de datos: {e}")
        raise e
    finally:
        conexion.close()


# Permitir probar la inicialización ejecutando este archivo directamente
if __name__ == "__main__":
    crear_tablas()