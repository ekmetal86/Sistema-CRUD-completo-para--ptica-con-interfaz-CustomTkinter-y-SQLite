import sqlite3
from models.database import obtener_conexion

def obtener_historial_movimientos():
    """Retorna la lista completa de auditoría para la vista de Historial."""
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    query = """
        SELECT 
            mov.id_movimiento,
            mov.fecha,
            mov.tipo_movimiento,
            m.nombre AS marca,
            a.modelo,
            a.color,
            mov.cantidad
        FROM movimientos mov
        JOIN anteojos a ON mov.id_anteojo = a.id_anteojo
        JOIN marcas m ON a.id_marca = m.id_marca
        ORDER BY mov.id_movimiento DESC
    """
    cursor.execute(query)
    registros = cursor.fetchall()
    conexion.close()
    
    return registros