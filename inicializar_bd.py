import sqlite3

def crear_base_de_datos():
    # Conectamos (si no existe, lo crea, pero ahora le metemos las tablas inmediatamente)
    conexion = sqlite3.connect("inventario.db")
    cursor = conexion.cursor()
    
    print("Creando tabla de inventario...")
    
    # Creamos la tabla definiendo los tipos de datos profesionales
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            marca TEXT NOT NULL,
            modelo TEXT NOT NULL,
            color TEXT,
            stock INTEGER NOT NULL DEFAULT 0
        )
    """)
    
    # Insertamos un registro semilla (el Ray-Ban de prueba) para verificar que funcione
    # Usamos INSERT OR IGNORE o una verificación para no duplicar cada vez que corramos el script
    cursor.execute("SELECT COUNT(*) FROM productos")
    if cursor.fetchone()[0] == 0:
        print("Insertando datos de prueba (Semilla)...")
        cursor.execute("""
            INSERT INTO productos (marca, modelo, color, stock)
            VALUES ('Ray-Ban', 'Aviator 3025-L', 'Dorado / Verde G-15', 24)
        """)
    
    conexion.commit()
    conexion.close()
    print("¡Base de datos inicializada con éxito!")

if __name__ == "__main__":
    crear_base_de_datos()