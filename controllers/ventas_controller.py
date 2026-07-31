import sqlite3
from datetime import datetime
from models.database import obtener_conexion, calcular_stock_remanente

def obtener_productos_disponibles():
    """
    Obtiene todos los anteojos activos que tienen un stock disponible mayor a 0.
    Retorna una lista de tuplas: (id_anteojo, marca, modelo, color, stock_remanente, ruta_foto)
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        # Traemos todos los anteojos activos
        cursor.execute("""
            SELECT a.id_anteojo, m.nombre AS marca, a.modelo, a.color, a.ruta_foto
            FROM anteojos a
            INNER JOIN marcas m ON a.id_marca = m.id_marca
            WHERE a.activo = 1
            ORDER BY m.nombre ASC, a.modelo ASC
        """)
        registros = cursor.fetchall()

        productos_con_stock = []
        for reg in registros:
            id_anteojo, marca, modelo, color, ruta_foto = reg
            # Calculamos el stock físico actual
            stock = calcular_stock_remanente(cursor, id_anteojo)
            
            # Filtramos únicamente los que se pueden vender (stock > 0)
            if stock > 0:
                productos_con_stock.append((id_anteojo, marca, modelo, color, stock, ruta_foto))

        return productos_con_stock

    except sqlite3.Error as e:
        print(f"Error al obtener productos disponibles: {e}")
        return []
    finally:
        conexion.close()


def registrar_venta_producto(id_anteojo, cantidad_str):
    """
    Registra una venta de producto descontando stock y registrando el movimiento de auditoría.
    """
    try:
        cantidad = int(cantidad_str)
        if cantidad <= 0:
            return False, "La cantidad a vender debe ser mayor a 0."
    except ValueError:
        return False, "La cantidad ingresada debe ser un número entero válido."

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        # 1. Verificar si el producto existe y está activo
        cursor.execute("""
            SELECT a.id_anteojo, m.nombre, a.modelo, a.color 
            FROM anteojos a
            INNER JOIN marcas m ON a.id_marca = m.id_marca
            WHERE a.id_anteojo = ? AND a.activo = 1
        """, (id_anteojo,))
        producto = cursor.fetchone()

        if not producto:
            return False, "El producto seleccionado no existe o está inactivo."

        _, marca, modelo, color = producto

        # 2. Validar que haya stock suficiente para cubrir la venta
        stock_actual = calcular_stock_remanente(cursor, id_anteojo)
        if cantidad > stock_actual:
            return False, f"Stock insuficiente.\n\nStock disponible: {stock_actual}\nCantidad solicitada: {cantidad}"

        # 3. Registrar el movimiento inmutable de VENTA en la auditoría
        fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute("""
            INSERT INTO movimientos (id_anteojo, tipo_movimiento, cantidad, fecha)
            VALUES (?, 'VENTA', ?, ?)
        """, (id_anteojo, cantidad, fecha_actual))

        conexion.commit()

        nuevo_stock = stock_actual - cantidad
        return True, f"Venta registrada con éxito.\n\nProducto: {marca} {modelo} ({color})\nCantidad vendida: {cantidad}\nStock restante: {nuevo_stock}"

    except sqlite3.Error as e:
        conexion.rollback()
        return False, f"Error al procesar la venta en la base de datos: {e}"
    finally:
        conexion.close()