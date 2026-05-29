import sys
import os
import sqlite3

# Truco técnico para que Python encuentre la carpeta 'models'
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from models.database import obtener_conexion

# --- FUNCIONES DE ESCRITURA (Ingreso de datos) ---

def obtener_o_crear_marca(cursor, nombre_marca):
    cursor.execute("SELECT id_marca FROM marcas WHERE nombre = ?", (nombre_marca.strip(),))
    resultado = cursor.fetchone()
    if resultado: return resultado[0]
    cursor.execute("INSERT INTO marcas (nombre) VALUES (?)", (nombre_marca.strip(),))
    return cursor.lastrowid

def obtener_o_crear_proveedor(cursor, nombre_proveedor):
    cursor.execute("SELECT id_proveedor FROM proveedores WHERE nombre = ?", (nombre_proveedor.strip(),))
    resultado = cursor.fetchone()
    if resultado: return resultado[0]
    cursor.execute("INSERT INTO proveedores (nombre) VALUES (?)", (nombre_proveedor.strip(),))
    return cursor.lastrowid

def registrar_ingreso_anteojo(marca, proveedor, modelo, forma, color, cantidad, precio_unitario, fecha, ruta_foto=None):
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    try:
        id_marca = obtener_o_crear_marca(cursor, marca)
        id_proveedor = obtener_o_crear_proveedor(cursor, proveedor)
        
        cursor.execute("""
            SELECT id_anteojo FROM anteojos 
            WHERE id_marca = ? AND id_proveedor = ? AND modelo = ? AND color = ?
        """, (id_marca, id_proveedor, modelo.strip(), color.strip()))
        
        res = cursor.fetchone()
        id_anteojo = res[0] if res else None
        
        if not id_anteojo:
            cursor.execute("""
                INSERT INTO anteojos (id_marca, id_proveedor, modelo, forma, color, ruta_foto)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (id_marca, id_proveedor, modelo.strip(), forma.strip(), color.strip(), ruta_foto))
            id_anteojo = cursor.lastrowid
            
        cursor.execute("""
            INSERT INTO movimientos (id_anteojo, tipo_movimiento, cantidad, precio_unitario, fecha)
            VALUES (?, 'INGRESO', ?, ?, ?)
        """, (id_anteojo, cantidad, precio_unitario, fecha))
        
        conexion.commit()
        return True
    except sqlite3.Error as e:
        conexion.rollback()
        print(f"Error: {e}")
        return False
    finally:
        conexion.close()

# --- FUNCIONES DE LECTURA (Dashboard y Reportes) ---

def obtener_resumen_inventario():
    """Trae todos los productos de la base de datos real para la interfaz."""
    try:
        conexion = sqlite3.connect("inventario.db")
        # Cambiamos el row_factory para que nos devuelva los datos como diccionarios 
        # en vez de tuplas. Así la vista puede usar p["marca"] en vez de p[0].
        conexion.row_factory = sqlite3.Row 
        cursor = conexion.cursor()
        
        cursor.execute("SELECT id, marca, modelo, color, stock FROM productos")
        filas = cursor.fetchall()
        conexion.close()
        
        # Convertimos el resultado a una lista de diccionarios común de Python
        return [dict(fila) for fila in filas]
        
    except sqlite3.Error as e:
        print(f"Error al leer la BD: {e}")
        return []

def obtener_valoracion_total():
    """Calcula el capital (Acá podés meter tu cuenta matemática con los costos)."""
    # Por ahora, para mantener la app corriendo, hacemos un cálculo estimado:
    # Multiplicamos el stock total por un costo base ficticio de $45000
    productos = obtener_resumen_inventario()
    total_stock = sum(p["stock"] for p in productos)
    return total_stock * 45000

# --- PRUEBA DE FUNCIONAMIENTO ---
if __name__ == "__main__":
    print("Verificando el cerebro del sistema...")
    resumen = obtener_resumen_inventario()
    for item in resumen:
        print(f"-> {item['marca']} {item['modelo']}: {item['stock']} unidades.")
    
    total = obtener_valoracion_total()
    print(f"-> Valor total en estantería: ${total:,.2f}")

# --- FUNCION PARA CARGA ---

def registrar_nuevo_lote(marca, modelo, color, cantidad):
    """Inserta un nuevo registro de anteojos en la base de datos real."""
    # REGLA DE ORO: Siempre usar bloques try/except al tocar una Base de Datos
    try:
        # Asegurate de que la ruta a tu 'inventario.db' sea la correcta
        conexion = sqlite3.connect("inventario.db") 
        cursor = conexion.cursor()
        
        # Supongamos que tu tabla se llama 'productos' o 'anteojos'. 
        # Ajustá los nombres de la tabla y columnas según tu base de datos:
        query = """
            INSERT INTO productos (marca, modelo, color, stock) 
            VALUES (?, ?, ?, ?)
        """
        
        cursor.execute(query, (marca, modelo, color, cantidad))
        conexion.commit() # Guardamos los cambios firmemente en el disco
        conexion.close()
        
        print(f"[BD REAL] Registro insertado con éxito en la base de datos.")
        return True
        
    except sqlite3.Error as e:
        print(f"[ERROR BD] No se pudo guardar el registro: {e}")
        return False

# --- Funciones de edición ---

def eliminar_producto_bd(id_producto):
    """Elimina por completo un producto de la base de datos usando su ID."""
    try:
        conexion = sqlite3.connect("inventario.db")
        cursor = conexion.cursor()
        
        cursor.execute("DELETE FROM productos WHERE id = ?", (id_producto,))
        
        conexion.commit()
        conexion.close()
        return True
    except sqlite3.Error as e:
        print(f"[ERROR BD] No se pudo eliminar: {e}")
        return False


def actualizar_producto_completo_bd(id_producto, marca, modelo, color, stock):
    """Actualiza todos los campos de un producto específico mediante su ID."""
    try:
        conexion = sqlite3.connect("inventario.db")
        cursor = conexion.cursor()
        
        query = """
            UPDATE productos 
            SET marca = ?, modelo = ?, color = ?, stock = ? 
            WHERE id = ?
        """
        cursor.execute(query, (marca, modelo, color, stock, id_producto))
        
        conexion.commit()
        conexion.close()
        return True
    except sqlite3.Error as e:
        print(f"[ERROR BD] No se pudo actualizar el producto: {e}")
        return False