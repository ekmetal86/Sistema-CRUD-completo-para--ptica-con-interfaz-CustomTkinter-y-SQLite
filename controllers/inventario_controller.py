import sqlite3
import re

# Tu ruta original de base de datos
DB_PATH = "inventario.db"

def _normalizar_fonetica_avanzada(texto):
    """
    Algoritmo de reducción fonética.
    Transforma 'Gattizoni', 'Gatisoni' y 'Gattissoni' en el mismo token: 'gatisoni'.
    Esto permite que la búsqueda sea ultra tolerante a errores de ortografía.
    """
    if not texto:
        return ""
    
    # 1. Todo a minúsculas y eliminación de ruidos visuales (espacios y guiones)
    texto = str(texto).lower().strip().replace("-", "").replace(" ", "")
    
    # 2. Homogeneizar el siseo (las letras traicioneras Z y C pasan a S)
    texto = texto.replace("z", "s").replace("c", "s")
    
    # 3. Colapsar letras duplicadas consecutivas usando Expresiones Regulares
    # Convierte 'tt' -> 't', 'ss' -> 's', 'zz' -> 's'
    texto = re.sub(r'(.)\1+', r'\1', texto)
    
    return texto


def _ejecutar_consulta(query, parametros=(), de_la_lectura=False, como_diccionario=False):
    """
    Función auxiliar interna centralizada. 
    Ahora posee la inyección de la función FONETICA para SQLite.
    """
    try:
        conexion = sqlite3.connect(DB_PATH)
        
        # 🔥 REGISTRO DE LA FUNCIÓN CUSTOM
        # Esto le enseña a SQLite a entender la palabra 'FONETICA' dentro de cualquier query
        conexion.create_function("FONETICA", 1, _normalizar_fonetica_avanzada)
        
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


from datetime import datetime
from models.database import obtener_conexion

def registrar_nuevo_lote(id_marca, id_proveedor, modelo, color, forma, cantidad, precio_unitario):
    """
    Registra un lote en el sistema relacional. 
    Asegura la existencia del anteojo único y genera su movimiento de INGRESO.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    
    try:
        # Iniciamos una transacción explícita
        cursor.execute("BEGIN TRANSACTION;")
        
        # 1. Insertamos el anteojo. Si ya existe la combinación marca-modelo-color, lo ignora.
        query_anteojo = """
            INSERT OR IGNORE INTO anteojos (id_marca, id_proveedor, modelo, color, forma)
            VALUES (?, ?, ?, ?, ?);
        """
        cursor.execute(query_anteojo, (id_marca, id_proveedor, modelo.strip(), color.strip(), forma.strip()))
        
        # 2. Obtenemos el ID del anteojo (ya sea el que acabamos de crear o el que ya existía)
        query_buscar_id = """
            SELECT id_anteojo FROM anteojos 
            WHERE id_marca = ? AND modelo = ? AND color = ?;
        """
        cursor.execute(query_buscar_id, (id_marca, modelo.strip(), color.strip()))
        id_anteojo = cursor.fetchone()[0]
        
        # 3. Registramos el movimiento de INGRESO en el libro contable
        fecha_actual = datetime.now().strftime("%Y-%m-%d")
        query_movimiento = """
            INSERT INTO movimientos (id_anteojo, tipo_movimiento, cantidad, precio_unitario, fecha)
            VALUES (?, 'INGRESO', ?, ?, ?);
        """
        cursor.execute(query_movimiento, (id_anteojo, cantidad, precio_unitario, fecha_actual))
        
        # Si todo salió bien, guardamos los cambios definitivamente
        conexion.commit()
        print(f"[ÉXITO] Lote registrado. {cantidad} unidades añadidas al id_anteojo: {id_anteojo}")
        return True

    except Exception as e:
        # Si algo falló (ej: se cortó la luz a mitad de camino), revertimos todo para no dejar datos basura
        conexion.rollback()
        print(f"[ERROR TRANSACCIÓN] Se canceló la carga del lote: {e}")
        return False
    finally:
        conexion.close()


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


def buscar_productos_bd(criterio):
    """
    Busca productos aplicando una normalización fonética avanzada (Fuzzy Search)
    tanto en el término buscado como en la BD, optimizando la velocidad del filtrado.
    """
    # Procesamos lo que el usuario escribió en la interfaz
    criterio_procesado = _normalizar_fonetica_avanzada(criterio)
    comodin = f"%{criterio_procesado}%"
    
    # Reemplazamos los viejos REPLACE anidados de SQL por nuestra nueva función limpia
    query = """
        SELECT id, marca, modelo, color, stock 
        FROM productos 
        WHERE 
            FONETICA(marca) LIKE ? OR 
            FONETICA(modelo) LIKE ? OR 
            FONETICA(color) LIKE ?
    """
    return _ejecutar_consulta(query, (comodin, comodin, comodin), de_la_lectura=True, como_diccionario=True)