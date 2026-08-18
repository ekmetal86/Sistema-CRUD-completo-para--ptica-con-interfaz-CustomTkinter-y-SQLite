import os
import csv
import sqlite3
from datetime import datetime
from models.database import obtener_conexion, calcular_stock_remanente

CARPETA_REPORTES = os.path.join(os.getcwd(), "reportes")


def asegurar_carpeta_reportes():
    """Garantiza que la carpeta de reportes exista en el sistema."""
    if not os.path.exists(CARPETA_REPORTES):
        os.makedirs(CARPETA_REPORTES)
    return CARPETA_REPORTES


def generar_reporte_csv():
    """
    Exporta el inventario actual con su stock remanente a un archivo CSV.
    """
    asegurar_carpeta_reportes()
    
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        # Obtener todos los anteojos activos con sus marcas y proveedores
        cursor.execute("""
            SELECT a.id_anteojo, m.nombre AS marca, p.nombre AS proveedor, 
                   a.modelo, a.forma, a.color
            FROM anteojos a
            LEFT JOIN marcas m ON a.id_marca = m.id_marca
            LEFT JOIN proveedores p ON a.id_proveedor = p.id_proveedor
            WHERE a.activo = 1
            ORDER BY m.nombre, a.modelo
        """)
        productos = cursor.fetchall()

        if not productos:
            return False, "No hay productos registrados en el inventario para exportar."

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre_archivo = f"inventario_{timestamp}.csv"
        ruta_archivo = os.path.join(CARPETA_REPORTES, nombre_archivo)

        # Crear y escribir el archivo CSV (encoding utf-8-sig para compatibilidad con Excel)
        with open(ruta_archivo, mode="w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow(["ID Anteojo", "Marca", "Proveedor", "Modelo", "Forma", "Color", "Stock Actual"])

            for prod in productos:
                id_anteojo, marca, proveedor, modelo, forma, color = prod
                stock_actual = calcular_stock_remanente(cursor, id_anteojo)
                writer.writerow([id_anteojo, marca, proveedor, modelo, forma, color, stock_actual])

        return True, f"Reporte de stock generado con éxito en:\n{nombre_archivo}"

    except sqlite3.Error as e:
        return False, f"Error en la base de datos al generar reporte: {e}"
    except Exception as e:
        return False, f"Error al guardar el archivo CSV: {e}"
    finally:
        conexion.close()


def generar_reporte_ventas_csv():
    """
    Exporta el historial completo de ventas registradas a un archivo CSV.
    """
    asegurar_carpeta_reportes()

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute("""
            SELECT m.fecha, mar.nombre AS marca, a.modelo, a.color, a.forma, m.cantidad 
            FROM movimientos m
            JOIN anteojos a ON m.id_anteojo = a.id_anteojo
            LEFT JOIN marcas mar ON a.id_marca = mar.id_marca
            WHERE m.tipo_movimiento = 'VENTA'
            ORDER BY m.fecha DESC
        """)
        ventas = cursor.fetchall()

        if not ventas:
            return False, "No hay registro de ventas registradas para exportar."

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre_archivo = f"ventas_historico_{timestamp}.csv"
        ruta_archivo = os.path.join(CARPETA_REPORTES, nombre_archivo)

        with open(ruta_archivo, mode="w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow(["Fecha y Hora", "Marca", "Modelo", "Color", "Forma", "Cantidad Vendida"])

            for fila in ventas:
                writer.writerow(fila)

        return True, f"Reporte de ventas generado con éxito en:\n{nombre_archivo}"

    except sqlite3.Error as e:
        return False, f"Error en la base de datos al generar reporte de ventas: {e}"
    except Exception as e:
        return False, f"Error al guardar el archivo CSV: {e}"
    finally:
        conexion.close()