import customtkinter as ctk
from views.theme import Theme
# Simulamos o importamos la función de inserción de tu controlador
# Nota: Asegurate de tener una función que inserte en tu controlador, acá la emulamos para la interfaz.
try:
    from controllers.inventario_controller import registrar_nuevo_lote
except ImportError:
    # Definimos una función de respaldo si todavía no creaste este método en tu controlador
    def registrar_nuevo_lote(marca, modelo, color, cantidad):
        print(f"[Simulación] Guardando en BD: {marca} {modelo} - {cantidad} u.")
        return True

class CargaView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        
        # TÍTULO
        self.lbl_titulo = ctk.CTkLabel(
            self, text="Ingreso de Nuevo Stock", 
            font=Theme.fuente_titulo(), text_color=Theme.TEXT_MAIN
        )
        self.lbl_titulo.pack(anchor="w", pady=(0, 25))
        
        # CONTENEDOR DEL FORMULARIO (Tarjeta de estilo)
        self.form_card = ctk.CTkFrame(self, fg_color=Theme.BG_CARD, corner_radius=12)
        self.form_card.pack(fill="x", padx=5, pady=5)
        
        # --- CAMPOS DEL FORMULARIO ---
        # Marca
        self.lbl_marca = ctk.CTkLabel(self.form_card, text="Marca (*)", font=Theme.fuente_normal(), text_color=Theme.TEXT_MAIN)
        self.lbl_marca.pack(anchor="w", padx=20, pady=(15, 2))
        self.txt_marca = ctk.CTkEntry(self.form_card, placeholder_text="Ej: Ray-Ban, Vulk", font=Theme.fuente_normal(), height=35)
        self.txt_marca.pack(fill="x", padx=20, pady=(0, 10))
        
        # Modelo
        self.lbl_modelo = ctk.CTkLabel(self.form_card, text="Modelo (*)", font=Theme.fuente_normal(), text_color=Theme.TEXT_MAIN)
        self.lbl_modelo.pack(anchor="w", padx=20, pady=(5, 2))
        self.txt_modelo = ctk.CTkEntry(self.form_card, placeholder_text="Ej: Aviator 3025, Wayfarer", font=Theme.fuente_normal(), height=35)
        self.txt_modelo.pack(fill="x", padx=20, pady=(0, 10))
        
        # Color
        self.lbl_color = ctk.CTkLabel(self.form_card, text="Color Frame / Cristales", font=Theme.fuente_normal(), text_color=Theme.TEXT_MAIN)
        self.lbl_color.pack(anchor="w", padx=20, pady=(5, 2))
        self.txt_color = ctk.CTkEntry(self.form_card, placeholder_text="Ej: Negro Mate / Verde G-15", font=Theme.fuente_normal(), height=35)
        self.txt_color.pack(fill="x", padx=20, pady=(0, 10))
        
        # Cantidad (Stock)
        self.lbl_cantidad = ctk.CTkLabel(self.form_card, text="Cantidad de Unidades (*)", font=Theme.fuente_normal(), text_color=Theme.TEXT_MAIN)
        self.lbl_cantidad.pack(anchor="w", padx=20, pady=(5, 2))
        self.txt_cantidad = ctk.CTkEntry(self.form_card, placeholder_text="Ej: 12", font=Theme.fuente_normal(), height=35)
        self.txt_cantidad.pack(fill="x", padx=20, pady=(0, 20))
        
        # --- MENSAJE DE FEEDBACK (Invisible por defecto) ---
        self.lbl_feedback = ctk.CTkLabel(self.form_card, text="", font=Theme.fuente_normal())
        self.lbl_feedback.pack(pady=(0, 10))
        
        # --- BOTÓN DE ACCIÓN ---
        self.btn_guardar = ctk.CTkButton(
            self.form_card, 
            text="Registrar en Inventario", 
            font=Theme.fuente_subtitulo(),
            fg_color=Theme.ACCENT,
            hover_color=Theme.ACCENT_HOVER,
            text_color=("#0F172A", "#0F172A"), # Forzamos texto oscuro para contraste sobre el verde lima
            height=40,
            command=self._procesar_formulario
        )
        self.btn_guardar.pack(fill="x", padx=20, pady=(0, 20))
        
    def _procesar_formulario(self):
        """Valida los inputs del usuario antes de tocar el controlador."""
        # Recuperamos los strings limpiando espacios vacíos en los extremos (.strip())
        marca = self.txt_marca.get().strip()
        modelo = self.txt_modelo.get().strip()
        color = self.txt_color.get().strip() or "Estándar" # Valor por defecto si lo dejan vacío
        cantidad_raw = self.txt_cantidad.get().strip()
        
        # 1. VALIDACIÓN DE CAMPOS VACÍOS Obligatorios
        if not marca or not modelo or not cantidad_raw:
            self._mostrar_feedback("Error: Completá todos los campos obligatorios (*)", "red")
            return
            
        # 2. VALIDACIÓN DE TIPO DE DATO (Casteo seguro)
        try:
            cantidad = int(cantidad_raw)
            if cantidad <= 0:
                raise ValueError() # Forzamos que vaya al except si meten 0 o negativos
        except ValueError:
            self._mostrar_feedback("Error: La cantidad debe ser un número entero mayor a 0", "red")
            return
            
        # 3. ENVÍO AL CONTROLADOR REAL
        exito = registrar_nuevo_lote(marca, modelo, color, cantidad)
        
        if exito:
            self._mostrar_feedback(f"¡Éxito! Se añadieron {cantidad} u. de {marca} {modelo}.", "#DEFF9A")
            self._limpiar_formulario()
            
    def _mostrar_feedback(self, mensaje, color):
        self.lbl_feedback.configure(text=mensaje, text_color=color)
        
    def _limpiar_formulario(self):
        """Borra el texto de las cajas para dejar el formulario listo otra vez."""
        self.txt_marca.delete(0, "end")
        self.txt_modelo.delete(0, "end")
        self.txt_color.delete(0, "end")
        self.txt_cantidad.delete(0, "end")