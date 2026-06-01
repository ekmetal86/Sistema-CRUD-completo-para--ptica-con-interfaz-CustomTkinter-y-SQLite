import customtkinter as ctk
from tkinter import ttk, messagebox
from views.theme import Theme

from controllers.inventario_controller import obtener_resumen_inventario, eliminar_producto_bd, actualizar_producto_completo_bd

class InventarioView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        
        # 1. TÍTULO Y CONTENEDOR
        self.lbl_titulo = ctk.CTkLabel(
            self, text="Inventario de Stock", 
            font=Theme.fuente_titulo(), text_color=Theme.TEXT_MAIN
        )
        self.lbl_titulo.pack(anchor="w", pady=(0, 20))
        
        # Configuración de estilos de la tabla (Igual que antes)
        estilo = ttk.Style()
        estilo.theme_use("default")
        estilo.configure("Treeview", background="#1E293B", foreground="#F8FAFC", rowheight=35, fieldbackground="#1E293B", font=("Arial", 12))
        estilo.configure("Treeview.Heading", background="#334155", foreground="#DEFF9A", font=("Helvetica", 12, "bold"))
        
        # 2. NUEVA ESTRUCTURA DE TABLA (Agregamos la columna 'id')
        columnas = ("id", "marca", "modelo", "color", "stock")
        self.tabla = ttk.Treeview(self, columns=columnas, show="headings", selectmode="browse")
        
        # Encabezados
        self.tabla.heading("id", text="ID")
        self.tabla.heading("marca", text="MARCA")
        self.tabla.heading("modelo", text="MODELO")
        self.tabla.heading("color", text="COLOR")
        self.tabla.heading("stock", text="STOCK ACTUAL")
        
        # Anchos de columna (El ID lo hacemos chiquito)
        self.tabla.column("id", anchor="center", width=50)
        self.tabla.column("marca", anchor="w", width=180)
        self.tabla.column("modelo", anchor="w", width=220)
        self.tabla.column("color", anchor="center", width=150)
        self.tabla.column("stock", anchor="center", width=120)
        
        self.tabla.pack(fill="both", expand=True, pady=(0, 15))
        
        # 3. PANEL DE BOTONES DE ACCIÓN (Abajo de la tabla)
        self.panel_acciones = ctk.CTkFrame(self, fg_color="transparent")
        self.panel_acciones.pack(fill="x")
        
        self.btn_editar = ctk.CTkButton(
            self.panel_acciones, text="✏️ Editar Producto", font=Theme.fuente_normal(),
            fg_color="#334155", hover_color="#475569", width=150, height=35,
            command=self._handler_editar
        )
        self.btn_editar.pack(side="left", padx=(0, 10))
        
        self.btn_eliminar = ctk.CTkButton(
            self.panel_acciones, text="❌ Dar de Baja Producto", font=Theme.fuente_normal(),
            fg_color="#991B1B", hover_color="#B91C1C", width=180, height=35, # Rojo para advertencia
            command=self._handler_eliminar
        )
        self.btn_eliminar.pack(side="left")
        
        # Cargar datos iniciales
        self._cargar_datos_en_tabla()
        
    def _cargar_datos_en_tabla(self):
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)
            
        # Modificamos tu controlador anterior para que el SELECT traiga también el ID
        # Nota: si tu función 'obtener_resumen_inventario' ya trae todos los campos, p["id"] va a funcionar solo.
        productos = obtener_resumen_inventario()
        
        for p in productos:
            # Aseguramos que el ID se renderice en la primera columna
            id_prod = p.get("id", "N/A")
            self.tabla.insert("", "end", values=(id_prod, p["marca"], p["modelo"], p["color"], f"{p['stock']} u."))

    # --- LÓGICA DE INTERACCIÓN ---
    
    def _obtener_id_seleccionado(self):
        """Método auxiliar para saber qué ID tocó el usuario."""
        item_seleccionado = self.tabla.selection()
        if not item_seleccionado:
            messagebox.showwarning("Atención", "Por favor, seleccioná un anteojo de la lista.")
            return None
        
        # Extraemos los valores de la fila seleccionada
        valores_fila = self.tabla.item(item_seleccionado, "values")
        return valores_fila[0] # El ID es el primer elemento (índice 0)

    def _handler_editar(self):
        item_seleccionado = self.tabla.selection()
        if not item_seleccionado:
            messagebox.showwarning("Atención", "Por favor, seleccioná un anteojo de la lista.")
            return
            
        # Obtenemos todos los valores de la fila seleccionada como una tupla
        valores_fila = self.tabla.item(item_seleccionado, "values")
        
        # Instanciamos nuestra ventana Toplevel pasándole los datos y el método para recargar la tabla
        ventana_edicion = VentanaEditarProducto(
            self, 
            datos_actuales=valores_fila, 
            callback_guardar=self._cargar_datos_en_tabla
        )

    def _handler_eliminar(self):
        id_prod = self._obtener_id_seleccionado()
        if not id_prod:
            return
            
        # Pregunta de confirmación obligatoria para evitar desastres
        confirmar = messagebox.askyesno("Confirmar Baja", "¿Estás seguro de que querés eliminar este producto del sistema por completo?")
        if confirmar:
            if eliminar_producto_bd(id_prod):
                messagebox.showinfo("Eliminado", "El producto fue dado de baja del catálogo.")
                self._cargar_datos_en_tabla()


class VentanaEditarProducto(ctk.CTkToplevel):
    def __init__(self, master, datos_actuales, callback_guardar):
        super().__init__(master)
        self.title("Editar Anteojo")
        self.geometry("400x480")
        self.resizable(False, False)
        
        # Configuraciones de enfoque para ventanas flotantes en Tkinter
        self.transient(master)
        self.grab_set()
        
        # Desempaquetamos los datos que vienen del Treeview (tu tupla de la fila)
        # Ajustá los índices [0], [1], etc., según el orden exactas de tus columnas
        self.id_producto = datos_actuales[0]
        marca_inicial = datos_actuales[1]
        modelo_inicial = datos_actuales[2]
        color_inicial = datos_actuales[3]
        stock_inicial = datos_actuales[4]
        
        self.callback_guardar = callback_guardar
        
        # --- DISEÑO DE LA INTERFAZ ---
        
        # Campo: MARCA
        self.lbl_marca = ctk.CTkLabel(self, text="Marca:", font=Theme.fuente_normal())
        self.lbl_marca.pack(anchor="w", padx=30, pady=(20, 2))
        self.txt_marca = ctk.CTkEntry(self, font=Theme.fuente_normal())
        self.txt_marca.pack(fill="x", padx=30)
        self.txt_marca.insert(0, marca_inicial) # Precarga el dato actual
        
        # Campo: MODELO
        self.lbl_modelo = ctk.CTkLabel(self, text="Modelo:", font=Theme.fuente_normal())
        self.lbl_modelo.pack(anchor="w", padx=30, pady=(15, 2))
        self.txt_modelo = ctk.CTkEntry(self, font=Theme.fuente_normal())
        self.txt_modelo.pack(fill="x", padx=30)
        self.txt_modelo.insert(0, modelo_inicial)
        
        # Campo: COLOR
        self.lbl_color = ctk.CTkLabel(self, text="Color:", font=Theme.fuente_normal())
        self.lbl_color.pack(anchor="w", padx=30, pady=(15, 2))
        self.txt_color = ctk.CTkEntry(self, font=Theme.fuente_normal())
        self.txt_color.pack(fill="x", padx=30)
        self.txt_color.insert(0, color_inicial)
        
        # Campo: STOCK
        self.lbl_stock = ctk.CTkLabel(self, text="Stock en Cantidad:", font=Theme.fuente_normal())
        self.lbl_stock.pack(anchor="w", padx=30, pady=(15, 2))
        self.txt_stock = ctk.CTkEntry(self, font=Theme.fuente_normal())
        self.txt_stock.pack(fill="x", padx=30)
        self.txt_stock.insert(0, str(stock_inicial))
        
        # BOTÓN GUARDAR
        self.btn_guardar = ctk.CTkButton(
            self, text="Guardar Cambios", font=Theme.fuente_subtitulo(),
            fg_color=Theme.ACCENT, text_color=("#0F172A", "#0F172A"),
            command=self._procesar_edicion
        )
        self.btn_guardar.pack(fill="x", padx=30, pady=30)
        
        # 🔥 VINCULACIÓN DEL ENTER: Escucha la tecla en toda la ventana
        self.bind("<Return>", self._procesar_edicion)
        
        # Forzamos el foco inicial en el primer campo para no usar el mouse al abrir
        self.txt_marca.focus()

    # 🔥 PARÁMETRO HÍBRIDO: 'event=None' acepta llamados de mouse o de teclado
    def _procesar_edicion(self, event=None):
        marca = self.txt_marca.get().strip()
        modelo = self.txt_modelo.get().strip()
        color = self.txt_color.get().strip()
        stock_raw = self.txt_stock.get().strip()
        
        # Validaciones de consistencia de datos
        if not marca or not modelo or not stock_raw:
            messagebox.showerror("Error", "Los campos obligatorios no pueden quedar vacíos.")
            return
            
        try:
            stock = int(stock_raw)
            if stock < 0: raise ValueError()
        except ValueError:
            messagebox.showerror("Error", "El stock debe ser un número entero mayor o igual a 0.")
            return
            
        # Ejecución contra el controlador refactorizado
        if actualizar_producto_completo_bd(self.id_producto, marca, modelo, color, stock):
            messagebox.showinfo("Éxito", "Producto actualizado correctamente.")
            self.callback_guardar() # Refresca el Treeview de la vista padre
            self.destroy() # Cierra la ventana flotante