import os
import customtkinter as ctk
from tkinter import messagebox, filedialog
from views.theme import Theme
from views.camara_modal import CamaraModal
from controllers.ingreso_controller import registrar_nuevo_ingreso

def validar_solo_numeros(nuevo_texto):
    return nuevo_texto.isdigit() or nuevo_texto == ""

class IngresoView(ctk.CTkFrame):
    def __init__(self, parent, controller_app):
        super().__init__(parent, fg_color="transparent")
        self.controller_app = controller_app
        self.cmd_valida = self.register(validar_solo_numeros)
        self.ruta_foto_seleccionada = None
        
        self._construir_ui()

    def _construir_ui(self):
        lbl_titulo = ctk.CTkLabel(
            self, text="Ingreso Físico de Stock", 
            font=Theme.fuente_titulo, text_color=Theme.TEXT_MAIN
        )
        lbl_titulo.pack(anchor="w", pady=(0, 20))

        card = ctk.CTkFrame(self, fg_color=Theme.BG_CARD, corner_radius=12)
        card.pack(fill="both", expand=True, padx=20, pady=10)
        card.grid_columnconfigure((0, 1), weight=1)

        # Campos del formulario
        self.entry_marca = self._crear_campo(card, "Marca del Anteojo:", 0, 0)
        self.entry_proveedor = self._crear_campo(card, "Proveedor:", 0, 1)
        self.entry_modelo = self._crear_campo(card, "Modelo:", 1, 0)
        self.entry_color = self._crear_campo(card, "Color:", 1, 1)
        self.entry_forma = self._crear_campo(card, "Forma / Formato:", 2, 0)
        
        self.entry_cantidad = self._crear_campo(card, "Cantidad a Ingresar:", 2, 1)
        self.entry_cantidad._entry.configure(validate="key", validatecommand=(self.cmd_valida, "%P"))

        # --- SECCIÓN ADJUNTAR IMAGEN ---
        frame_foto = ctk.CTkFrame(card, fg_color="transparent")
        frame_foto.grid(row=3, column=0, columnspan=2, padx=20, pady=15, sticky="ew")

        lbl_foto_tag = ctk.CTkLabel(
            frame_foto, text="Imagen del Producto (Opcional):", 
            font=Theme.fuente_subtitulo, text_color=Theme.TEXT_MUTED
        )
        lbl_foto_tag.pack(anchor="w", pady=(0, 8))

        sub_frame_foto = ctk.CTkFrame(frame_foto, fg_color="transparent")
        sub_frame_foto.pack(fill="x")

        # Botón 1: Subir desde PC
        btn_archivo = ctk.CTkButton(
            sub_frame_foto, text="📂 Abrir Archivo...", 
            font=Theme.fuente_normal, fg_color=Theme.BG_SIDEBAR, 
            hover_color=Theme.ACCENT_HOVER, text_color=Theme.TEXT_MAIN,
            command=self._seleccionar_archivo_local
        )
        btn_archivo.pack(side="left", padx=(0, 10))

        # Botón 2: Sacar foto con Cámara
        btn_camara = ctk.CTkButton(
            sub_frame_foto, text="📸 Usar Cámara", 
            font=Theme.fuente_normal, fg_color=Theme.BG_SIDEBAR, 
            hover_color=Theme.ACCENT_HOVER, text_color=Theme.TEXT_MAIN,
            command=self._abrir_camara
        )
        btn_camara.pack(side="left", padx=(0, 15))

        # Indicador de estado de la foto
        self.lbl_nombre_archivo = ctk.CTkLabel(
            sub_frame_foto, text="Ninguna imagen seleccionada", 
            font=Theme.fuente_normal, text_color=Theme.TEXT_MUTED
        )
        self.lbl_nombre_archivo.pack(side="left")

        # Botón de Submit
        btn_registrar = ctk.CTkButton(
            card, text="💾 Registrar Ingreso en Stock", 
            font=Theme.fuente_subtitulo, fg_color=Theme.ACCENT, 
            hover_color=Theme.ACCENT_HOVER, text_color="#FFFFFF", 
            height=45, command=self._procesar_ingreso
        )
        btn_registrar.grid(row=4, column=0, columnspan=2, padx=20, pady=(20, 30), sticky="ew")

    def _crear_campo(self, parent, label_text, row, col):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.grid(row=row, column=col, padx=20, pady=10, sticky="ew")

        lbl = ctk.CTkLabel(frame, text=label_text, font=Theme.fuente_subtitulo, text_color=Theme.TEXT_MUTED)
        lbl.pack(anchor="w", pady=(0, 5))

        entry = ctk.CTkEntry(
            frame, font=Theme.fuente_normal, 
            fg_color=Theme.BG_INPUT, text_color=Theme.TEXT_MAIN, 
            border_color=Theme.BG_SIDEBAR, height=35
        )
        entry.pack(fill="x")
        return entry

    def _seleccionar_archivo_local(self):
        tipos_archivo = [("Archivos de imagen", "*.png *.jpg *.jpeg *.webp")]
        ruta = filedialog.askopenfilename(title="Seleccionar foto del producto", filetypes=tipos_archivo)
        if ruta:
            self._establecer_imagen_seleccionada(ruta, "📂 Archivo: " + os.path.basename(ruta))

    def _abrir_camara(self):
        CamaraModal(self, al_capturar_callback=self._al_capturar_foto_camara)

    def _al_capturar_foto_camara(self, ruta_temporal):
        self._establecer_imagen_seleccionada(ruta_temporal, "📸 Captura de cámara lista")

    def _establecer_imagen_seleccionada(self, ruta, etiqueta_texto):
        self.ruta_foto_seleccionada = ruta
        self.lbl_nombre_archivo.configure(text=etiqueta_texto, text_color=Theme.ACCENT)

    def _procesar_ingreso(self):
        marca = self.entry_marca.get()
        proveedor = self.entry_proveedor.get()
        modelo = self.entry_modelo.get()
        color = self.entry_color.get()
        forma = self.entry_forma.get()
        cantidad = self.entry_cantidad.get()

        exito, msg = registrar_nuevo_ingreso(
            marca, proveedor, modelo, color, forma, cantidad, self.ruta_foto_seleccionada
        )

        if exito:
            messagebox.showinfo("Éxito", msg)
            self._limpiar_formulario()
        else:
            messagebox.showerror("Error", msg)

    def _limpiar_formulario(self):
        self.entry_marca.delete(0, "end")
        self.entry_proveedor.delete(0, "end")
        self.entry_modelo.delete(0, "end")
        self.entry_color.delete(0, "end")
        self.entry_forma.delete(0, "end")
        self.entry_cantidad.delete(0, "end")
        self.ruta_foto_seleccionada = None
        self.lbl_nombre_archivo.configure(text="Ninguna imagen seleccionada", text_color=Theme.TEXT_MUTED)

    def _seleccionar_foto_existente(self):
        """Abre el explorador de archivos directamente en la carpeta de imágenes de la óptica."""
        from controllers.ingreso_controller import asegurar_carpeta_imagenes
        carpeta_base = asegurar_carpeta_imagenes()
        
        archivo = filedialog.askopenfilename(
            title="Seleccionar foto existente",
            initialdir=os.path.abspath(carpeta_base),
            filetypes=[("Imágenes", "*.jpg *.jpeg *.png *.webp")]
        )
        if archivo:
            self._establecer_imagen_seleccionada(archivo, "📂 Archivo: " + os.path.basename(archivo))

    def _abrir_carpeta_fotos(self):
        """Abre la carpeta en Windows Explorer."""
        from controllers.ingreso_controller import abrir_carpeta_imagenes_sistema
        exito, msg = abrir_carpeta_imagenes_sistema()
        if not exito:
            messagebox.showerror("Error", msg)