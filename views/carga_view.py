import customtkinter as ctk
from views.theme import Theme
from controllers.inventario_controller import (
    registrar_nuevo_lote, 
    obtener_lista_marcas, 
    obtener_lista_proveedores
)

class CargaView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        
        # TÍTULO DE LA PANTALLA
        self.lbl_titulo = ctk.CTkLabel(
            self, text="Ingreso de Nuevo Stock", 
            font=Theme.fuente_titulo(), text_color=Theme.TEXT_MAIN
        )
        self.lbl_titulo.pack(anchor="w", pady=(0, 15))
        
        # 🔥 CORRECCIÓN ARQUITECTÓNICA: Transformamos el Frame en Scrollable
        # Ahora, si la ventana se achica, aparece una barra de scroll lateral automáticamente.
        self.form_card = ctk.CTkScrollableFrame(self, fg_color=Theme.BG_CARD, corner_radius=12)
        self.form_card.pack(fill="both", expand=True, padx=5, pady=5) # 'both' y 'expand=True' son claves
        
        lista_marcas = obtener_lista_marcas()
        lista_proveedores = obtener_lista_proveedores()
        
        # --- CAMPOS DEL FORMULARIO ---
        
        # 1. Marca
        self.lbl_marca = ctk.CTkLabel(self.form_card, text="Marca (*)", font=Theme.fuente_normal(), text_color=Theme.TEXT_MAIN)
        self.lbl_marca.pack(anchor="w", padx=20, pady=(10, 2))
        self.txt_marca = ctk.CTkComboBox(self.form_card, values=lista_marcas, font=Theme.fuente_normal(), height=35, dropdown_font=Theme.fuente_normal())
        self.txt_marca.pack(fill="x", padx=20, pady=(0, 10))
        self.txt_marca.set("")
        
        # 2. Proveedor
        self.lbl_proveedor = ctk.CTkLabel(self.form_card, text="Proveedor (*)", font=Theme.fuente_normal(), text_color=Theme.TEXT_MAIN)
        self.lbl_proveedor.pack(anchor="w", padx=20, pady=(5, 2))
        self.txt_proveedor = ctk.CTkComboBox(self.form_card, values=lista_proveedores, font=Theme.fuente_normal(), height=35, dropdown_font=Theme.fuente_normal())
        self.txt_proveedor.pack(fill="x", padx=20, pady=(0, 10))
        self.txt_proveedor.set("")
        
        # 3. Modelo
        self.lbl_modelo = ctk.CTkLabel(self.form_card, text="Modelo (*)", font=Theme.fuente_normal(), text_color=Theme.TEXT_MAIN)
        self.lbl_modelo.pack(anchor="w", padx=20, pady=(5, 2))
        self.txt_modelo = ctk.CTkEntry(self.form_card, placeholder_text="Ej: Aviator 3025", font=Theme.fuente_normal(), height=35)
        self.txt_modelo.pack(fill="x", padx=20, pady=(0, 10))
        
        # 4. Color
        self.lbl_color = ctk.CTkLabel(self.form_card, text="Color Frame / Cristales (*)", font=Theme.fuente_normal(), text_color=Theme.TEXT_MAIN)
        self.lbl_color.pack(anchor="w", padx=20, pady=(5, 2))
        self.txt_color = ctk.CTkEntry(self.form_card, placeholder_text="Ej: Negro Mate / Verde G-15", font=Theme.fuente_normal(), height=35)
        self.txt_color.pack(fill="x", padx=20, pady=(0, 10))

        # 5. Forma
        self.lbl_forma = ctk.CTkLabel(self.form_card, text="Forma del Marco", font=Theme.fuente_normal(), text_color=Theme.TEXT_MAIN)
        self.lbl_forma.pack(anchor="w", padx=20, pady=(5, 2))
        self.txt_forma = ctk.CTkEntry(self.form_card, placeholder_text="Ej: Aviador, Redondo, Cuadrado", font=Theme.fuente_normal(), height=35)
        self.txt_forma.pack(fill="x", padx=20, pady=(0, 10))
        
        # 6. Cantidad
        self.lbl_cantidad = ctk.CTkLabel(self.form_card, text="Cantidad de Unidades (*)", font=Theme.fuente_normal(), text_color=Theme.TEXT_MAIN)
        self.lbl_cantidad.pack(anchor="w", padx=20, pady=(5, 2))
        self.txt_cantidad = ctk.CTkEntry(self.form_card, placeholder_text="Ej: 12", font=Theme.fuente_normal(), height=35)
        self.txt_cantidad.pack(fill="x", padx=20, pady=(0, 15))
        
        # --- FEEDBACK Y BOTÓN ---
        self.lbl_feedback = ctk.CTkLabel(self.form_card, text="", font=Theme.fuente_normal())
        self.lbl_feedback.pack(pady=(0, 5))
        
        self.btn_guardar = ctk.CTkButton(
            self.form_card, 
            text="Registrar Lote en Historial", 
            font=Theme.fuente_subtitulo(),
            fg_color=Theme.ACCENT,
            hover_color=Theme.ACCENT_HOVER,
            text_color=("#0F172A", "#0F172A"), 
            height=40,
            command=self._procesar_formulario
        )
        self.btn_guardar.pack(fill="x", padx=20, pady=(0, 15))
        
        # Vinculación del teclado
        self.bind("<Return>", self._procesar_formulario)
        self.txt_marca.focus()
        
    def _procesar_formulario(self, event=None):
        marca = self.txt_marca.get().strip()
        proveedor = self.txt_proveedor.get().strip()
        modelo = self.txt_modelo.get().strip()
        color = self.txt_color.get().strip()
        forma = self.txt_forma.get().strip()
        cantidad_raw = self.txt_cantidad.get().strip()
        
        if not all([marca, proveedor, modelo, color, cantidad_raw]):
            self._mostrar_feedback("Error: Todos los campos con (*) son obligatorios", "red")
            return
            
        try:
            amount = int(cantidad_raw)
            if amount <= 0:
                raise ValueError()
        except ValueError:
            self._mostrar_feedback("Error: La cantidad debe ser un número entero mayor a 0", "red")
            return
            
        exito = registrar_nuevo_lote(
            nombre_marca=marca, 
            nombre_proveedor=proveedor, 
            modelo=modelo, 
            color=color, 
            forma=forma if forma else "Sin definir", 
            cantidad=amount
        )

        if exito:
            self._mostrar_feedback("¡Éxito! Lote registrado en el historial.", "#DEFF9A")
            self._limpiar_formulario()
            self._actualizar_desplegables()
        else:
            self._mostrar_feedback("Error interno: Operación rechazada en BD.", "red")

    def _mostrar_feedback(self, mensaje, color):
        self.lbl_feedback.configure(text=mensaje, text_color=color)
        
    def _limpiar_formulario(self):
        self.txt_marca.set("")
        self.txt_proveedor.set("")
        self.txt_modelo.delete(0, "end")
        self.txt_color.delete(0, "end")
        self.txt_forma.delete(0, "end")
        self.txt_cantidad.delete(0, "end")
        self.txt_marca.focus()

    def _actualizar_desplegables(self):
        self.txt_marca.configure(values=obtener_lista_marcas())
        self.txt_proveedor.configure(values=obtener_lista_proveedores())