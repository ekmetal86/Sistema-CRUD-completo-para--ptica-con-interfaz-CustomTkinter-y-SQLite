import customtkinter as ctk
from tkinter import ttk, messagebox
from views.theme import Theme

# Cambiamos la función obsoleta por nuestra solución basada en Ledger
from controllers.inventario_controller import (
    obtener_resumen_inventario, 
    eliminar_producto_bd, 
    actualizar_datos_y_ajustar_stock,
    buscar_productos_bd  
)

class InventarioView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        
        # 1. TÍTULO
        self.lbl_titulo = ctk.CTkLabel(
            self, text="Inventario de Stock", 
            font=Theme.fuente_titulo(), text_color=Theme.TEXT_MAIN
        )
        self.lbl_titulo.pack(anchor="w", pady=(0, 15))
        
        # 2. BARRA DE BÚSQUEDA DINÁMICA
        self.txt_buscador = ctk.CTkEntry(
            self, 
            placeholder_text="🔍 Buscar por marca, modelo o color... (Tipeá para filtrar)", 
            font=Theme.fuente_normal(),
            height=35
        )
        self.txt_buscador.pack(fill="x", pady=(0, 15))
        
        self.txt_buscador.bind("<KeyRelease>", self._handler_buscar)
        
        # Configuración de estilos de la tabla
        estilo = ttk.Style()
        estilo.theme_use("default")
        estilo.configure("Treeview", background="#1E293B", foreground="#F8FAFC", rowheight=35, fieldbackground="#1E293B", font=("Arial", 12))
        estilo.configure("Treeview.Heading", background="#334155", foreground="#DEFF9A", font=("Helvetica", 12, "bold"))
        
        # 3. ESTRUCTURA DE TABLA
        columnas = ("id", "marca", "modelo", "color", "stock")
        self.tabla = ttk.Treeview(self, columns=columnas, show="headings", selectmode="browse")
        
        self.tabla.heading("id", text="ID")
        self.tabla.heading("marca", text="MARCA")
        self.tabla.heading("modelo", text="MODELO")
        self.tabla.heading("color", text="COLOR")
        self.tabla.heading("stock", text="STOCK ACTUAL")
        
        self.tabla.column("id", anchor="center", width=50)
        self.tabla.column("marca", anchor="w", width=180)
        self.tabla.column("modelo", anchor="w", width=220)
        self.tabla.column("color", anchor="center", width=150)
        self.tabla.column("stock", anchor="center", width=120)
        
        self.tabla.pack(fill="both", expand=True, pady=(0, 15))
        
        # 4. PANEL DE BOTONES DE ACCIÓN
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
            fg_color="#991B1B", hover_color="#B91C1C", width=180, height=35,
            command=self._handler_eliminar
        )
        self.btn_eliminar.pack(side="left")
        
        self._cargar_datos_en_tabla()
        
    def _cargar_datos_en_tabla(self, productos=None):
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)
            
        if productos is None:
            productos = obtener_resumen_inventario()
        
        for p in productos:
            id_prod = p.get("id", "N/A")
            self.tabla.insert("", "end", values=(id_prod, p["marca"], p["modelo"], p["color"], f"{p['stock']} u."))

    def _handler_buscar(self, event=None):
        criterio = self.txt_buscador.get().strip()
        if not criterio:
            self._cargar_datos_en_tabla()
        else:
            productos_filtrados = buscar_productos_bd(criterio)
            self._cargar_datos_en_tabla(productos_filtrados)
            
    def _obtener_id_seleccionado(self):
        item_seleccionado = self.tabla.selection()
        if not item_seleccionado:
            messagebox.showwarning("Atención", "Por favor, seleccioná un anteojo de la lista.")
            return None
        valores_fila = self.tabla.item(item_seleccionado, "values")
        return valores_fila[0]

    def _handler_editar(self):
        item_seleccionado = self.tabla.selection()
        if not item_seleccionado:
            messagebox.showwarning("Atención", "Por favor, seleccioná un anteojo de la lista.")
            return
            
        valores_fila = self.tabla.item(item_seleccionado, "values")
        
        # Levanta la ventana modal pasándole los datos seleccionados
        VentanaEditarProducto(
            self, 
            datos_actuales=valores_fila, 
            callback_guardar=self._cargar_datos_en_tabla
        )

    def _handler_eliminar(self):
        id_prod = self._obtener_id_seleccionado()
        if not id_prod:
            return
            
        confirmar = messagebox.askyesno("Confirmar Baja", "¿Estás seguro de que querés dar de baja este producto del catálogo?")
        if confirmar:
            if eliminar_producto_bd(id_prod):
                messagebox.showinfo("Eliminado", "El producto fue marcado como inactivo.")
                self._cargar_datos_en_tabla()


class VentanaEditarProducto(ctk.CTkToplevel):
    def __init__(self, master, datos_actuales, callback_guardar):
        super().__init__(master)
        self.title("Editar Anteojo")
        self.geometry("400x480")
        self.resizable(False, False)
        
        self.transient(master)
        self.grab_set()
        
        self.id_producto = datos_actuales[0]
        marca_inicial = datos_actuales[1]
        modelo_inicial = datos_actuales[2]
        color_inicial = datos_actuales[3]
        stock_inicial = datos_actuales[4].replace(" u.", "").strip()
        
        self.callback_guardar = callback_guardar
        
        # --- UI DE LA VENTANA MODAL ---
        self.lbl_marca = ctk.CTkLabel(self, text="Marca:", font=Theme.fuente_normal())
        self.lbl_marca.pack(anchor="w", padx=30, pady=(20, 2))
        self.txt_marca = ctk.CTkEntry(self, font=Theme.fuente_normal())
        self.txt_marca.pack(fill="x", padx=30)
        self.txt_marca.insert(0, marca_inicial)
        
        self.lbl_modelo = ctk.CTkLabel(self, text="Modelo:", font=Theme.fuente_normal())
        self.lbl_modelo.pack(anchor="w", padx=30, pady=(15, 2))
        self.txt_modelo = ctk.CTkEntry(self, font=Theme.fuente_normal())
        self.txt_modelo.pack(fill="x", padx=30)
        self.txt_modelo.insert(0, modelo_inicial)
        
        self.lbl_color = ctk.CTkLabel(self, text="Color:", font=Theme.fuente_normal())
        self.lbl_color.pack(anchor="w", padx=30, pady=(15, 2))
        self.txt_color = ctk.CTkEntry(self, font=Theme.fuente_normal())
        self.txt_color.pack(fill="x", padx=30)
        self.txt_color.insert(0, color_inicial)
        
        self.lbl_stock = ctk.CTkLabel(self, text="Forzar Stock Total (*):", font=Theme.fuente_normal())
        self.lbl_stock.pack(anchor="w", padx=30, pady=(15, 2))
        self.txt_stock = ctk.CTkEntry(self, font=Theme.fuente_normal())
        self.txt_stock.pack(fill="x", padx=30)
        self.txt_stock.insert(0, stock_inicial)
        
        self.btn_guardar = ctk.CTkButton(
            self, text="Guardar Cambios", font=Theme.fuente_subtitulo(),
            fg_color=Theme.ACCENT, text_color=("#0F172A", "#0F172A"),
            command=self._procesar_edicion
        )
        self.btn_guardar.pack(fill="x", padx=30, pady=30)
        
        self.bind("<Return>", self._procesar_edicion)
        self.txt_marca.focus()

    def _procesar_edicion(self, event=None):
        marca = self.txt_marca.get().strip()
        modelo = self.txt_modelo.get().strip()
        color = self.txt_color.get().strip()
        stock_raw = self.txt_stock.get().strip()
        
        if not all([marca, modelo, color, stock_raw]):
            messagebox.showerror("Error", "Todos los campos son obligatorios para actualizar el registro.")
            return
            
        try:
            stock = int(stock_raw)
            if stock < 0: 
                raise ValueError()
        except ValueError:
            messagebox.showerror("Error", "El stock debe ser un número entero mayor o igual a 0.")
            return
            
        # Invocamos la lógica relacional atómica
        if actualizar_datos_y_ajustar_stock(self.id_producto, marca, modelo, color, stock):
            messagebox.showinfo("Éxito", "Registro modificado e historial contable balanceado.")
            self.callback_guardar() 
            self.destroy()
        else:
            messagebox.showerror("Error", "La base de datos rechazó la modificación por integridad.")