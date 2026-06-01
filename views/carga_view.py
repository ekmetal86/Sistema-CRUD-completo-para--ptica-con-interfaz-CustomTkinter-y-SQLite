import customtkinter as ctk
from views.theme import Theme
from controllers.inventario_controller import registrar_nuevo_lote

class CargaView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        
        # TÍTULO DE LA PANTALLA
        self.lbl_titulo = ctk.CTkLabel(
            self, text="Ingreso de Nuevo Stock", 
            font=Theme.fuente_titulo(), text_color=Theme.TEXT_MAIN
        )
        self.lbl_titulo.pack(anchor="w", pady=(0, 25))
        
        # CONTENEDOR DEL FORMULARIO (Tarjeta de estilo)
        self.form_card = ctk.CTkFrame(self, fg_color=Theme.BG_CARD, corner_radius=12)
        self.form_card.pack(fill="x", padx=5, pady=5)
        
        # --- CAMPOS DEL FORMULARIO ---
        # Marca (Opcional)
        self.lbl_marca = ctk.CTkLabel(self.form_card, text="Marca", font=Theme.fuente_normal(), text_color=Theme.TEXT_MAIN)
        self.lbl_marca.pack(anchor="w", padx=20, pady=(15, 2))
        self.txt_marca = ctk.CTkEntry(self.form_card, placeholder_text="Ej: Ray-Ban (Dejar vacío si es genérico)", font=Theme.fuente_normal(), height=35)
        self.txt_marca.pack(fill="x", padx=20, pady=(0, 10))
        
        # Modelo (Opcional)
        self.lbl_modelo = ctk.CTkLabel(self.form_card, text="Modelo", font=Theme.fuente_normal(), text_color=Theme.TEXT_MAIN)
        self.lbl_modelo.pack(anchor="w", padx=20, pady=(5, 2))
        self.txt_modelo = ctk.CTkEntry(self.form_card, placeholder_text="Ej: Aviator 3025 / Número de proveedor", font=Theme.fuente_normal(), height=35)
        self.txt_modelo.pack(fill="x", padx=20, pady=(0, 10))
        
        # Color (Opcional)
        self.lbl_color = ctk.CTkLabel(self.form_card, text="Color Frame / Cristales", font=Theme.fuente_normal(), text_color=Theme.TEXT_MAIN)
        self.lbl_color.pack(anchor="w", padx=20, pady=(5, 2))
        self.txt_color = ctk.CTkEntry(self.form_card, placeholder_text="Ej: Negro Mate / Verde G-15", font=Theme.fuente_normal(), height=35)
        self.txt_color.pack(fill="x", padx=20, pady=(0, 10))
        
        # Cantidad (Único obligatorio)
        self.lbl_cantidad = ctk.CTkLabel(self.form_card, text="Cantidad de Unidades (*)", font=Theme.fuente_normal(), text_color=Theme.TEXT_MAIN)
        self.lbl_cantidad.pack(anchor="w", padx=20, pady=(5, 2))
        self.txt_cantidad = ctk.CTkEntry(self.form_card, placeholder_text="Ej: 12", font=Theme.fuente_normal(), height=35)
        self.txt_cantidad.pack(fill="x", padx=20, pady=(0, 20))
        
        # --- MENSAJE DE FEEDBACK ---
        self.lbl_feedback = ctk.CTkLabel(self.form_card, text="", font=Theme.fuente_normal())
        self.lbl_feedback.pack(pady=(0, 10))
        
        # --- BOTÓN DE ACCIÓN ---
        self.btn_guardar = ctk.CTkButton(
            self.form_card, 
            text="Registrar en Inventario", 
            font=Theme.fuente_subtitulo(),
            fg_color=Theme.ACCENT,
            hover_color=Theme.ACCENT_HOVER,
            text_color=("#0F172A", "#0F172A"), 
            height=40,
            command=self._procesar_formulario
        )
        self.btn_guardar.pack(fill="x", padx=20, pady=(0, 20))
        
        # 🔥 VINCULACIÓN DEL ENTER: Escucha el teclado en todo este panel
        self.bind("<Return>", self._procesar_formulario)
        
        # Foco inicial automático en la marca para empezar a escribir directo
        self.txt_marca.focus()
        
    def _procesar_formulario(self, event=None):
        """Valida los inputs mínimos indispensables y delega el resto al controlador."""
        marca = self.txt_marca.get().strip()
        modelo = self.txt_modelo.get().strip()
        color = self.txt_color.get().strip()
        cantidad_raw = self.txt_cantidad.get().strip()
        
        # 1. VALIDACIÓN FILTRADA: Ahora solo exigimos que exista una cantidad ingresada
        if not cantidad_raw:
            self._mostrar_feedback("Error: La cantidad de unidades es obligatoria (*)", "red")
            return
            
        # 2. VALIDACIÓN DE TIPO DE DATO
        try:
            cantidad = int(cantidad_raw)
            if cantidad <= 0:
                raise ValueError() 
        except ValueError:
            self._mostrar_feedback("Error: La cantidad debe ser un número entero mayor a 0", "red")
            return
            
        # 3. ENVÍO DIRECTO AL CONTROLADOR (Él se encarga de los vacíos de marca/modelo/color)
        if registrar_nuevo_lote(marca, modelo, color, cantidad):
            self._mostrar_feedback(f"¡Éxito! Lote registrado correctamente.", "#DEFF9A")
            self._limpiar_formulario()

    def _mostrar_feedback(self, mensaje, color):
        self.lbl_feedback.configure(text=mensaje, text_color=color)
        
    def _limpiar_formulario(self):
        """Borra las cajas de texto y devuelve el foco al inicio para mantener la agilidad."""
        self.txt_marca.delete(0, "end")
        self.txt_modelo.delete(0, "end")
        self.txt_color.delete(0, "end")
        self.txt_cantidad.delete(0, "end")
        
        # Retornamos el foco al primer campo para que el usuario no tenga que clickear con el mouse
        self.txt_marca.focus()