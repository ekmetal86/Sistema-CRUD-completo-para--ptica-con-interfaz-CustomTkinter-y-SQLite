import sqlite3

try:
    conexion = sqlite3.connect("inventario.db")
    cursor = conexion.cursor()
    
    # Esta consulta le pide a SQLite que nos devuelva los nombres de todas las tablas existentes
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tablas = cursor.fetchall()
    
    print("--- INSPECTOR DE BASE DE DATOS ---")
    if not tablas:
        print("Alerta: La base de datos está completamente VACÍA o se creó un archivo nuevo sin tablas.")
    else:
        print("Tablas encontradas en 'inventario.db':")
        for t in tablas:
            print(f"- {t[0]}")
            
    conexion.close()

except sqlite3.Error as e:
    print(f"Error al conectar: {e}")