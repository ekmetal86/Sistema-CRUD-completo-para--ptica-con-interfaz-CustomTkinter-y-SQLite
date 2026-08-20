import sqlite3
from datetime import datetime
from models.database import obtener_conexion, calcular_stock_remanente

def obtener_inventario_completo():
    """
    Obtiene todos los productos activos calculando su stock físico remanente al vuelo.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    
    query = """
        SELECT a.id_anteojo, m.nombre AS marca, a.modelo, a.color, a.forma, p.nombre AS proveedor, a.ruta_foto
        FROM anteojos a
        JOIN marcas m ON a.id_marca = m.id_marca
        JOIN proveedores p ON a.id_proveedor = p.id_proveedor
        WHERE a.activo = 1
        ORDER BY a.id_anteojo DESC
    """
    cursor.execute(query)
    filas = cursor.fetchall()
    
    inventario = []
    for f in filas:
        id_prod, marca, modelo, color, forma, proveedor, ruta_foto = f
        # Cálculo de stock físico por auditoría de movimientos (DRY)
        stock = calcular_stock_remanente(cursor, id_prod)
        inventario.append((id_prod, marca, modelo, color, forma, proveedor, stock, ruta_foto))
    
    conexion.close()
    return inventario


def actualizar_producto_completo(id_prod, marca_nombre, prov_nombre, modelo, color, forma, stock_nuevo_str):
    """
    Actualiza la ficha técnica y aplica ajuste compensatorio en movimientos si cambió el stock.
    """
    marca_nombre = marca_nombre.strip()
    prov_nombre = prov_nombre.strip()
    modelo = modelo.strip()
    color = color.strip()
    forma = forma.strip()

    if not marca_nombre or not modelo or not color:
        return False, "Marca, Modelo y Color son requeridos."

    try:
        stock_nuevo = int(stock_nuevo_str)
        if stock_nuevo < 0:
            return False, "El stock no puede ser negativo."
    except ValueError:
        return False, "El stock debe ser un número entero válido."

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        # 1. Obtener o crear Marca
        cursor.execute("SELECT id_marca FROM marcas WHERE nombre = ? COLLATE NOCASE", (marca_nombre,))
        r_m = cursor.fetchone()
        if r_m:
            id_marca = r_m[0]
        else:
            cursor.execute("INSERT INTO marcas (nombre) VALUES (?)", (marca_nombre,))
            id_marca = cursor.lastrowid

        # 2. Obtener o crear Proveedor
        if not prov_nombre:
            prov_nombre = "Proveedor Genérico"
            
        cursor.execute("SELECT id_proveedor FROM proveedores WHERE nombre = ? COLLATE NOCASE", (prov_nombre,))
        r_p = cursor.fetchone()
        if r_p:
            id_prov = r_p[0]
        else:
            cursor.execute("INSERT INTO proveedores (nombre) VALUES (?)", (prov_nombre,))
            id_prov = cursor.lastrowid

        # 3. Actualizar datos base del anteojo
        cursor.execute("""
            UPDATE anteojos 
            SET id_marca = ?, id_proveedor = ?, modelo = ?, color = ?, forma = ?
            WHERE id_anteojo = ?
        """, (id_marca, id_prov, modelo, color, forma, id_prod))

        # 4. Ajuste compensatorio de auditoría
        stock_actual = calcular_stock_remanente(cursor, id_prod)
        diferencia = stock_nuevo - stock_actual
        fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if diferencia > 0:
            cursor.execute("""
                INSERT INTO movimientos (id_anteojo, tipo_movimiento, cantidad, fecha)
                VALUES (?, 'INGRESO', ?, ?)
            """, (id_prod, diferencia, fecha_actual))
        elif diferencia < 0:
            cursor.execute("""
                INSERT INTO movimientos (id_anteojo, tipo_movimiento, cantidad, fecha)
                VALUES (?, 'BAJA', ?, ?)
            """, (id_prod, abs(diferencia), fecha_actual))

        conexion.commit()
        return True, "Producto y stock actualizados correctamente."

    except sqlite3.Error as e:
        conexion.rollback()
        return False, f"Error en base de datos: {e}"
    finally:
        conexion.close()


def asociar_foto_a_producto(id_prod, ruta_foto):
    """Actualiza la ruta de la imagen vinculada al anteojo."""
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    try:
        cursor.execute("UPDATE anteojos SET ruta_foto = ? WHERE id_anteojo = ?", (ruta_foto, id_prod))
        conexion.commit()
        return True, "Foto asociada exitosamente."
    except sqlite3.Error as e:
        conexion.rollback()
        return False, f"Error al vincular foto: {e}"
    finally:
        conexion.close()


def desvincular_foto_producto(id_prod):
    """
    Quita la asociación de la foto del producto en la base de datos (ruta_foto = NULL).
    El archivo físico en disco NO se elimina por seguridad.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    try:
        cursor.execute("UPDATE anteojos SET ruta_foto = NULL WHERE id_anteojo = ?", (id_prod,))
        conexion.commit()
        return True, "Imagen desvinculada del producto correctamente."
    except sqlite3.Error as e:
        conexion.rollback()
        return False, f"Error al desvincular la foto: {e}"
    finally:
        conexion.close()


def registrar_baja_stock(id_prod, cantidad=1, motivo="Baja manual"):
    """Registra una baja en la auditoría sin borrar el registro histórico."""
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    try:
        stock_actual = calcular_stock_remanente(cursor, id_prod)
        if stock_actual < cantidad:
            return False, f"No hay suficiente stock físico para dar de baja ({stock_actual} disponibles)."

        fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute("""
            INSERT INTO movimientos (id_anteojo, tipo_movimiento, cantidad, fecha)
            VALUES (?, 'BAJA', ?, ?)
        """, (id_prod, cantidad, fecha_actual))

        conexion.commit()
        return True, "Baja de stock registrada en auditoría."
    except sqlite3.Error as e:
        conexion.rollback()
        return False, f"Error al procesar baja: {e}"
    finally:
        conexion.close()