import csv
import sqlite3
from models.database import obtener_conexion

def exportar_auditoria_csv(ruta_destino):
    """Genera un archivo CSV con la auditoría completa de movimientos."""
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    query = """
        SELECT 
            mov.id_movimiento,
            mov.fecha,
            mov.tipo_movimiento,
            m.nombre AS marca,
            p.nombre AS proveedor,
            a.modelo,
            a.color,
            a.forma,
            mov.cantidad
        FROM movimientos mov
        JOIN anteojos a ON mov.id_anteojo = a.id_anteojo
        JOIN marcas m ON a.id_marca = m.id_marca
        JOIN proveedores p ON a.id_proveedor = p.id_proveedor
        ORDER BY mov.id_movimiento DESC
    """
    cursor.execute(query)
    filas = cursor.fetchall()
    conexion.close()

    try:
        with open(ruta_destino, mode="w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f, delimiter=";")
            # Encabezados en español técnico
            writer.writerow([
                "ID Movimiento", "Fecha y Hora", "Tipo Movimiento", 
                "Marca", "Proveedor", "Modelo", "Color", "Forma", "Cantidad"
            ])
            writer.writerows(filas)
            
        return True, f"Reporte exportado exitosamente en:\n{ruta_destino}"
    except Exception as e:
        return False, f"Error al escribir el archivo CSV: {e}"