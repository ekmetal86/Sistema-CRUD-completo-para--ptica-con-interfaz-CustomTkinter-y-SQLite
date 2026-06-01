import sqlite3

DB_PATH = "inventario.db"

def _ejecutar_consulta(query, parametros=(), de_la_lectura=False, como_diccionario=False):
    """
    Función auxiliar interna para centralizar la conexión a la base de datos 
    y evitar repetir bloques try/except/commit/close.
    """
    try:
        conexion = sqlite3.connect(DB_PATH)
        if como_diccionario:
            conexion.row_factory = sqlite3.Row
            
        cursor = conexion.cursor()
        cursor.execute(query, parametros)
        
        if de_la_lectura:
            filas = cursor.fetchall()
            resultado = [dict(f) for f in filas] if como_diccionario else filas
        else:
            conexion.commit()
            resultado = True
            
        conexion.close()
        return resultado
    except sqlite3.Error as e:
        print(f"[ERROR BD] Falló la operación: {e}")
        return [] if de_la_lectura else False


def obtener_resumen_inventario():
    """Recupera la lista completa de productos para el Treeview de la interfaz."""
    query = "SELECT id, marca, modelo, color, stock FROM productos"
    return _ejecutar_consulta(query, de_la_lectura=True, como_diccionario=True)


def obtener_metricas_dashboard():
    """Calcula las estadísticas analíticas agregadas para el panel de control."""
    query = """
        SELECT 
            COUNT(*), 
            COALESCE(SUM(stock), 0),
            COUNT(DISTINCT marca)
        FROM productos
    """
    resultado = _ejecutar_consulta(query, de_la_lectura=True)
    
    if resultado:
        datos = resultado[0]
        return {
            "total_modelos": datos[0],
            "total_unidades": datos[1],
            "total_marcas": datos[2]
        }
    return {"total_modelos": 0, "total_unidades": 0, "total_marcas": 0}


def registrar_nuevo_lote(marca, modelo, color, cantidad):
    """Inserta un nuevo producto aplicando valores por defecto si vienen vacíos."""
    
    # Evaluamos si los strings están vacíos después del strip.
    # Si están vacíos, asignamos un valor estandarizado para mantener limpia la BD.
    marca_limpia = marca.strip() if marca.strip() else "Sin Marca"
    color_limpio = color.strip() if color.strip() else "Sin Color"
    modelo_limpio = modelo.strip() if modelo.strip() else "Genérico"

    query = """
        INSERT INTO productos (marca, modelo, color, stock) 
        VALUES (?, ?, ?, ?)
    """
    return _ejecutar_consulta(query, (marca_limpia, modelo_limpio, color_limpio, cantidad))


def actualizar_producto_completo_bd(id_producto, marca, modelo, color, stock):
    """Modifica los campos de un producto aplicando los mismos valores por defecto."""
    marca_limpia = marca.strip() if marca.strip() else "Sin Marca"
    color_limpio = color.strip() if color.strip() else "Sin Color"
    modelo_limpio = modelo.strip() if modelo.strip() else "Genérico"

    query = """
        UPDATE productos 
        SET marca = ?, modelo = ?, color = ?, stock = ? 
        WHERE id = ?
    """
    return _ejecutar_consulta(query, (marca_limpia, modelo_limpio, color_limpio, stock, id_producto))


def eliminar_producto_bd(id_producto):
    """Elimina definitivamente un registro del catálogo mediante su ID."""
    query = "DELETE FROM productos WHERE id = ?"
    return _ejecutar_consulta(query, (id_producto,))