from models.database import crear_tablas
from views.main_window import MainWindow

if __name__ == "__main__":
    # 1. Verifica/crea la base de datos y sus tablas
    crear_tablas()
    
    # 2. Levanta la interfaz gráfica
    app = MainWindow()
    app.mainloop()