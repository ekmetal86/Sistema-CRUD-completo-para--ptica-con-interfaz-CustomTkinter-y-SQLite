import os
import subprocess
import sqlite3
from datetime import datetime
from models.database import obtener_conexion, calcular_stock_remanente

CARPETA_IMAGENES = os.path.join(os.getcwd(), "imagenes_productos")


def asegurar_carpeta_imagenes():
    """Garantiza que la carpeta de almacenamiento de fotos exista en el sistema."""
    if not os.path.exists(CARPETA_IMAGENES):
        os.makedirs(CARPETA_IMAGENES)
    return CARPETA_IMAGENES


def abrir_carpeta_imagenes_sistema():
    """Abre la ventana del Explorador de Windows nativo en la carpeta de imágenes."""
    ruta = asegurar_carpeta_imagenes()
    try:
        subprocess.Popen(f'explorer "{os.path.abspath(ruta)}"')
        return True, "Carpeta abierta correctamente."
    except Exception as e:
        return False, f"No se pudo abrir la carpeta: {e}"


def _obtener_o_crear_id_generico(cursor, tabla, columna_id, columna_nombre, valor_texto, valor_default):
    """Busca o crea registros de marcas/proveedores asegurando el nombre exacto de la clave primaria."""
    nombre = valor_texto.strip() if valor_texto and valor_texto.strip() else valor_default
    
    # Buscar ID existente usando el nombre exacto de columna recibido
    cursor.execute(f"SELECT {columna_id} FROM {tabla} WHERE LOWER({columna_nombre}) = LOWER(?)", (nombre,))
    res = cursor.fetchone()
    
    if res:
        return res[0]
    else:
        # Insertar si no existe
        cursor.execute(f"INSERT INTO {tabla} ({columna_nombre}) VALUES (?)", (nombre,))
        return cursor.lastrowid


def registrar_nuevo_ingreso(marca, proveedor, modelo, color, forma, cantidad_str, ruta_foto):
    """
    Función adaptada EXACTAMENTE a ingreso_view.py.
    Acepta campos opcionales con valores por defecto y firma coincidente.
    """
    # 1. Fallbacks para campos de texto vacíos
    modelo = modelo.strip() if modelo and modelo.strip() else "Genérico"
    color = color.strip() if color and color.strip() else "Varios"
    forma = forma.strip() if forma and forma.strip() else "Estándar"

    # 2. Validación y fallback para Cantidad
    try:
        cantidad = int(cantidad_str) if cantidad_str and cantidad_str.strip() else 1
        if cantidad <= 0:
            cantidad = 1
    except ValueError:
        cantidad = 1

    ruta_foto = ruta_foto if ruta_foto else ""

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        # 3. Obtener o crear IDs para Marca y Proveedor pasando las columnas exactas
        id_marca = _obtener_o_crear_id_generico(cursor, "marcas", "id_marca", "nombre", marca, "Sin Marca")
        id_proveedor = _obtener_o_crear_id_generico(cursor, "proveedores", "id_proveedor", "nombre", proveedor, "Sin Proveedor")

        # 4. Verificar si el anteojo ya existe en la BD
        cursor.execute("""
            SELECT id_anteojo, activo 
            FROM anteojos 
            WHERE id_marca = ? AND LOWER(modelo) = LOWER(?) AND LOWER(color) = LOWER(?)
        """, (id_marca, modelo, color))
        
        registro = cursor.fetchone()

        if registro:
            id_anteojo, activo = registro
            if activo == 0:
                cursor.execute("""
                    UPDATE anteojos 
                    SET activo = 1, forma = ?, id_proveedor = ?, 
                        ruta_foto = COALESCE(NULLIF(?, ''), ruta_foto)
                    WHERE id_anteojo = ?
                """, (forma, id_proveedor, ruta_foto, id_anteojo))
            elif ruta_foto:
                cursor.execute("UPDATE anteojos SET ruta_foto = ? WHERE id_anteojo = ?", (ruta_foto, id_anteojo))
        else:
            cursor.execute("""
                INSERT INTO anteojos (id_marca, id_proveedor, modelo, forma, color, ruta_foto, activo)
                VALUES (?, ?, ?, ?, ?, ?, 1)
            """, (id_marca, id_proveedor, modelo, forma, color, ruta_foto))
            id_anteojo = cursor.lastrowid

        # 5. Registrar el movimiento de stock inmutable
        fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute("""
            INSERT INTO movimientos (id_anteojo, tipo_movimiento, cantidad, fecha)
            VALUES (?, 'INGRESO', ?, ?)
        """, (id_anteojo, cantidad, fecha_actual))

        conexion.commit()

        stock_nuevo = calcular_stock_remanente(cursor, id_anteojo)
        return True, f"Ingreso registrado con éxito.\n\nModelo: {modelo}\nColor: {color}\nCantidad: {cantidad}\nStock actual: {stock_nuevo}"

    except sqlite3.Error as e:
        conexion.rollback()
        return False, f"Error en la base de datos: {e}"
    finally:
        conexion.close()