import sqlite3
import re
from datetime import datetime
# Importamos la conexión única y oficial de tu arquitectura relacional
from models.database import obtener_conexion

def _normalizar_fonetica_avanzada(texto):
    """Algoritmo de reducción fonética para evitar errores ortográficos."""
    if not texto:
        return ""
    texto = str(texto).lower().strip().replace("-", "").replace(" ", "")
    texto = texto.replace("z", "s").replace("c", "s")
    return re.sub(r'(.)\1+', r'\1', texto)


def _ejecutar_consulta_relacional(query, parametros=(), de_la_lectura=False, como_diccionario=False):
    """
    Función auxiliar interna adaptada al modelo relacional.
    Inyecta la función FONETICA y respeta la configuración de claves foráneas.
    """
    try:
        conexion = obtener_conexion() # Activa PRAGMA foreign_keys = ON;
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
        print(f"[ERROR BD RELACIONAL] Falló la operación: {e}")
        return [] if de_la_lectura else False


def obtener_resumen_inventario():
    """
    Calcula el stock real combinando ingresos y ventas, 
    y cruza los IDs con los nombres reales de las marcas.
    """
    query = """
        SELECT 
            a.id_anteojo AS id,
            m.nombre AS marca,
            a.modelo AS modelo,
            a.color AS color,
            COALESCE(SUM(
                CASE 
                    WHEN mov.tipo_movimiento = 'INGRESO' THEN mov.cantidad
                    WHEN mov.tipo_movimiento = 'VENTA' THEN -mov.cantidad
                    ELSE 0 
                END
            ), 0) AS stock
        FROM anteojos a
        JOIN marcas m ON a.id_marca = m.id_marca
        LEFT JOIN movimientos mov ON a.id_anteojo = mov.id_anteojo
        WHERE a.activo = 1
        GROUP BY a.id_anteojo;
    """
    return _ejecutar_consulta_relacional(query, de_la_lectura=True, como_diccionario=True)


def obtener_metricas_dashboard():
    """Calcula estadísticas analíticas agregadas leyendo el libro de movimientos."""
    query = """
        SELECT 
            (SELECT COUNT(*) FROM anteojos WHERE activo = 1),
            COALESCE(SUM(CASE WHEN tipo_movimiento = 'INGRESO' THEN cantidad WHEN tipo_movimiento = 'VENTA' THEN -cantidad ELSE 0 END), 0),
            (SELECT COUNT(*) FROM marcas)
        FROM movimientos;
    """
    resultado = _ejecutar_consulta_relacional(query, de_la_lectura=True)
    
    if resultado and resultado[0][0] is not None:
        datos = resultado[0]
        return {
            "total_modelos": datos[0],
            "total_unidades": datos[1],
            "total_marcas": datos[2]
        }
    return {"total_modelos": 0, "total_unidades": 0, "total_marcas": 0}


def registrar_nuevo_lote(nombre_marca, nombre_proveedor, modelo, color, forma, cantidad):
    """
    Registra un lote sin requerir precio de costo desde la UI.
    Hardcodea 0.0 en el precio_unitario del movimiento para mantener compatibilidad con la BD.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    
    marca_n = nombre_marca.strip()
    prov_n = nombre_proveedor.strip()
    
    if not marca_n or not prov_n:
        print("[ERROR VAV] Marca y Proveedor no pueden estar vacíos.")
        return False

    try:
        cursor.execute("BEGIN TRANSACTION;")
        
        # 1. Resolver ID de la Marca
        cursor.execute("INSERT OR IGNORE INTO marcas (nombre) VALUES (?);", (marca_n,))
        cursor.execute("SELECT id_marca FROM marcas WHERE nombre = ? COLLATE NOCASE;", (marca_n,))
        id_marca = cursor.fetchone()[0]
        
        # 2. Resolver ID del Proveedor
        cursor.execute("INSERT OR IGNORE INTO proveedores (nombre) VALUES (?);", (prov_n,))
        cursor.execute("SELECT id_proveedor FROM proveedores WHERE nombre = ? COLLATE NOCASE;", (prov_n,))
        id_proveedor = cursor.fetchone()[0]
        
        # 3. Insertar o Ignorar el Anteojo
        query_anteojo = """
            INSERT OR IGNORE INTO anteojos (id_marca, id_proveedor, modelo, color, forma)
            VALUES (?, ?, ?, ?, ?);
        """
        cursor.execute(query_anteojo, (id_marca, id_proveedor, modelo.strip(), color.strip(), forma.strip()))
        
        # 4. Obtener ID del anteojo
        query_buscar_id = """
            SELECT id_anteojo FROM anteojos WHERE id_marca = ? AND modelo = ? AND color = ?;
        """
        cursor.execute(query_buscar_id, (id_marca, modelo.strip(), color.strip()))
        id_anteojo = cursor.fetchone()[0]
        
        # 5. Insertar el movimiento con precio 0.0 por defecto
        fecha_actual = datetime.now().strftime("%Y-%m-%d")
        query_movimiento = """
            INSERT INTO movimientos (id_anteojo, tipo_movimiento, cantidad, precio_unitario, fecha)
            VALUES (?, 'INGRESO', ?, 0.0, ?);
        """
        cursor.execute(query_movimiento, (id_anteojo, cantidad, fecha_actual))
        
        conexion.commit()
        print(f"[ÉXITO] Lote procesado (sin costo) para '{marca_n}' - '{modelo.strip()}'.")
        return True
    except Exception as e:
        conexion.rollback()
        print(f"[ERROR] Transacción cancelada: {e}")
        return False
    finally:
        conexion.close()

        
def eliminar_producto_bd(id_anteojo):
    """Baja lógica de un producto. No borra el historial de movimientos."""
    query = "UPDATE anteojos SET activo = 0 WHERE id_anteojo = ?"
    return _ejecutar_consulta_relacional(query, (id_anteojo,))


def buscar_productos_bd(criterio):
    """Busca productos aplicando el algoritmo fonético sobre marcas, modelos o colores relacionales."""
    criterio_procesado = _normalizar_fonetica_avanzada(criterio)
    comodin = f"%{criterio_procesado}%"
    
    query = """
        SELECT 
            a.id_anteojo AS id,
            m.nombre AS marca,
            a.modelo AS modelo,
            a.color AS color,
            COALESCE(SUM(CASE WHEN mov.tipo_movimiento = 'INGRESO' THEN mov.cantidad WHEN mov.tipo_movimiento = 'VENTA' THEN -mov.cantidad ELSE 0 END), 0) AS stock
        FROM anteojos a
        JOIN marcas m ON a.id_marca = m.id_marca
        LEFT JOIN movimientos mov ON a.id_anteojo = mov.id_anteojo
        WHERE a.activo = 1 AND (
            FONETICA(m.nombre) LIKE ? OR 
            FONETICA(a.modelo) LIKE ? OR 
            FONETICA(a.color) LIKE ?
        )
        GROUP BY a.id_anteojo;
    """
    return _ejecutar_consulta_relacional(query, (comodin, comodin, comodin), de_la_lectura=True, como_diccionario=True)

def obtener_lista_marcas():
    """Devuelve una lista ordenada con los nombres de todas las marcas."""
    query = "SELECT nombre FROM marcas ORDER BY nombre ASC;"
    resultados = _ejecutar_consulta_relacional(query, de_la_lectura=True)
    return [fila[0] for fila in resultados]

def obtener_lista_proveedores():
    """Devuelve una lista ordenada con los nombres de todos los proveedores."""
    query = "SELECT nombre FROM proveedores ORDER BY nombre ASC;"
    resultados = _ejecutar_consulta_relacional(query, de_la_lectura=True)
    return [fila[0] for fila in resultados]

def actualizar_datos_y_ajustar_stock(id_anteojo, nombre_marca, modelo, color, nuevo_stock):
    """
    Actualiza los datos descriptivos del anteojo. Si el stock fue modificado,
    calcula la diferencia (delta) y genera un movimiento contable para balancear el Ledger.
    """
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    try:
        cursor.execute("BEGIN TRANSACTION;")
        
        # 1. Resolver el ID de la marca (por si el usuario la corrigió/cambió)
        marca_n = nombre_marca.strip()
        cursor.execute("INSERT OR IGNORE INTO marcas (nombre) VALUES (?);", (marca_n,))
        cursor.execute("SELECT id_marca FROM marcas WHERE nombre = ? COLLATE NOCASE;", (marca_n,))
        id_marca = cursor.fetchone()[0]
        
        # 2. Actualizar la metadata del anteojo
        query_update = """
            UPDATE anteojos 
            SET id_marca = ?, modelo = ?, color = ? 
            WHERE id_anteojo = ?;
        """
        cursor.execute(query_update, (id_marca, modelo.strip(), color.strip(), id_anteojo))
        
        # 3. Calcular el stock actual en tiempo real para evaluar discrepancias
        query_stock_actual = """
            SELECT COALESCE(SUM(
                CASE 
                    WHEN tipo_movimiento = 'INGRESO' THEN cantidad
                    WHEN tipo_movimiento = 'VENTA' THEN -cantidad
                    ELSE 0 
                END
            ), 0) FROM movimientos WHERE id_anteojo = ?;
        """
        cursor.execute(query_stock_actual, (id_anteojo,))
        stock_actual = cursor.fetchone()[0]
        
        # 4. Si el stock tipeado difiere del real, generamos el asiento de ajuste
        diferencia = nuevo_stock - stock_actual
        if diferencia != 0:
            fecha_actual = datetime.now().strftime("%Y-%m-%d")
            # Si faltaban unidades es una VENTA de ajuste; si sobraban es un INGRESO
            tipo_mov = "INGRESO" if diferencia > 0 else "VENTA"
            cantidad_ajuste = abs(diferencia)
            
            query_mov_ajuste = """
                INSERT INTO movimientos (id_anteojo, tipo_movimiento, cantidad, precio_unitario, fecha)
                VALUES (?, ?, ?, 0.0, ?);
            """
            cursor.execute(query_mov_ajuste, (id_anteojo, tipo_mov, cantidad_ajuste, fecha_actual))
            
        conexion.commit()
        return True
    except Exception as e:
        conexion.rollback()
        print(f"[ERROR AJUSTE/EDICION] Operación abortada: {e}")
        return False
    finally:
        conexion.close()