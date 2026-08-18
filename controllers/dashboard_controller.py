import sqlite3
from models.database import obtener_conexion, calcular_stock_remanente

def obtener_resumen_stock_por_marca():
    """
    Retorna una lista con el nombre de cada marca y su stock total acumulado.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    
    try:
        cursor.execute("SELECT id_marca, nombre FROM marcas ORDER BY nombre ASC")
        marcas = cursor.fetchall()
        
        resumen = []
        for id_marca, nombre_marca in marcas:
            cursor.execute("SELECT id_anteojo FROM anteojos WHERE id_marca = ? AND activo = 1", (id_marca,))
            anteojos = cursor.fetchall()
            
            stock_marca = 0
            for (id_anteojo,) in anteojos:
                stock_marca += calcular_stock_remanente(cursor, id_anteojo)
                
            resumen.append({
                "id_marca": id_marca,
                "marca": nombre_marca,
                "stock_total": stock_marca
            })
            
        return resumen
    finally:
        conexion.close()


def obtener_modelos_por_marca(id_marca):
    """
    Retorna los anteojos y el stock disponible para una marca seleccionada.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    
    try:
        cursor.execute("""
            SELECT id_anteojo, modelo, color, forma, ruta_foto 
            FROM anteojos 
            WHERE id_marca = ? AND activo = 1
            ORDER BY modelo ASC
        """, (id_marca,))
        anteojos = cursor.fetchall()
        
        detalles = []
        for id_anteojo, modelo, color, forma, ruta_foto in anteojos:
            stock = calcular_stock_remanente(cursor, id_anteojo)
            if stock > 0:
                detalles.append({
                    "id_anteojo": id_anteojo,
                    "modelo": modelo,
                    "color": color,
                    "forma": forma,
                    "stock": stock,
                    "ruta_foto": ruta_foto
                })
        return detalles
    finally:
        conexion.close()