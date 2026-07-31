import os
import shutil
import sqlite3
from datetime import datetime
from models.database import obtener_conexion, calcular_stock_remanente

CARPETA_IMAGENES = "imagenes_productos"

def _procesar_y_copiar_imagen(id_anteojo, ruta_origen):
    """
    Copia físicamente la imagen externa a la carpeta interna del proyecto
    y la renombra usando el ID del anteojo para evitar duplicados y rutas rotas.
    """
    if not ruta_origen or not os.path.exists(ruta_origen):
        return None

    # 1. Asegurar que la carpeta de destino existe
    if not os.path.exists(CARPETA_IMAGENES):
        os.makedirs(CARPETA_IMAGENES)

    # 2. Extraer la extensión del archivo original (.png, .jpg, etc.)
    _, extension = os.path.splitext(ruta_origen)
    extension = extension.lower()

    # 3. Construir el nuevo nombre único y la ruta relativa
    nombre_archivo_destino = f"anteojo_{id_anteojo}{extension}"
    ruta_destino = os.path.join(CARPETA_IMAGENES, nombre_archivo_destino)

    # 4. Copiar el archivo físicamente (reemplaza si ya existía una versión anterior)
    shutil.copy2(ruta_origen, ruta_destino)

    # Devolvemos la ruta relativa normalizada para guardar en SQLite
    return ruta_destino.replace("\\", "/")


def registrar_nuevo_ingreso(marca, proveedor, modelo, color, forma, cantidad, ruta_foto_origen=None):
    """
    Registra un ingreso de stock y encapsula la persistencia de imágenes de forma segura.
    """
    marca = marca.strip()
    proveedor = proveedor.strip()
    modelo = modelo.strip()
    color = color.strip()
    forma = forma.strip()

    if not marca or not modelo or not color:
        return False, "Los campos Marca, Modelo y Color son obligatorios."

    try:
        cant_num = int(cantidad)
        if cant_num <= 0:
            return False, "La cantidad ingresada debe ser mayor a 0."
    except ValueError:
        return False, "La cantidad debe ser un número entero válido."

    if not proveedor:
        proveedor = "Proveedor Genérico"

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        # 1. Gestionar Marca
        cursor.execute("SELECT id_marca FROM marcas WHERE nombre = ? COLLATE NOCASE", (marca,))
        row_marca = cursor.fetchone()
        id_marca = row_marca[0] if row_marca else cursor.execute("INSERT INTO marcas (nombre) VALUES (?)", (marca,)).lastrowid

        # 2. Gestionar Proveedor
        cursor.execute("SELECT id_proveedor FROM proveedores WHERE nombre = ? COLLATE NOCASE", (proveedor,))
        row_prov = cursor.fetchone()
        id_proveedor = row_prov[0] if row_prov else cursor.execute("INSERT INTO proveedores (nombre) VALUES (?)", (proveedor,)).lastrowid

        # 3. Buscar o crear el Anteojo
        cursor.execute("""
            SELECT id_anteojo, ruta_foto FROM anteojos 
            WHERE id_marca = ? AND modelo = ? AND color = ? COLLATE NOCASE
        """, (id_marca, modelo, color))
        row_anteojo = cursor.fetchone()

        if row_anteojo:
            id_anteojo = row_anteojo[0]
            ruta_foto_db = row_anteojo[1]
        else:
            cursor.execute("""
                INSERT INTO anteojos (id_marca, id_proveedor, modelo, forma, color, ruta_foto, activo)
                VALUES (?, ?, ?, ?, ?, NULL, 1)
            """, (id_marca, id_proveedor, modelo, forma, color))
            id_anteojo = cursor.lastrowid
            ruta_foto_db = None

        # 4. Gestión segura de la imagen (Copiar e Inmunizar ruta)
        if ruta_foto_origen:
            ruta_final_guardada = _procesar_y_copiar_imagen(id_anteojo, ruta_foto_origen)
        else:
            ruta_final_guardada = ruta_foto_db

        # Actualizar registro con la ruta interna segura y asegurar estado activo
        cursor.execute("""
            UPDATE anteojos 
            SET activo = 1, ruta_foto = ?, forma = ?
            WHERE id_anteojo = ?
        """, (ruta_final_guardada, forma, id_anteojo))

        # 5. Registrar la transacción en la auditoría
        fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute("""
            INSERT INTO movimientos (id_anteojo, tipo_movimiento, cantidad, fecha)
            VALUES (?, 'INGRESO', ?, ?)
        """, (id_anteojo, cant_num, fecha_actual))

        conexion.commit()

        stock_actual = calcular_stock_remanente(cursor, id_anteojo)
        return True, f"Ingreso registrado correctamente.\n\nProducto: {marca} {modelo} ({color})\nStock Físico Total: {stock_actual}"

    except Exception as e:
        conexion.rollback()
        return False, f"Error al procesar el ingreso: {e}"
    finally:
        conexion.close()