import os
import shutil
import re
import time
import customtkinter as ctk
from tkinter import ttk, filedialog, messagebox
from PIL import Image
from PIL import Image, ImageOps  # 👈 Sumamos ImageOps
from views.theme import Theme
from controllers.inventario_controller import (
    obtener_inventario_completo, 
    actualizar_producto_completo, 
    asociar_foto_a_producto,
    desvincular_foto_producto,
    registrar_baja_stock
)

def validar_solo_numeros(nuevo_texto):
    """Permite solo dígitos o campo vacío (para borrar)."""
    return nuevo_texto.isdigit() or nuevo_texto == ""


class InventarioView(ctk.CTkFrame):
    def __init__(self, parent, controller_app):
        super().__init__(parent, fg_color="transparent")
        self.controller_app = controller_app

        self._construir_encabezado()
        self._construir_tabla()
        self.cargar_datos()

    def _construir_encabezado(self):
        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.pack(fill="x", pady=(0, 15))

        lbl_titulo = ctk.CTkLabel(top_frame, text="Inventario de Stock Físico", font=Theme.fuente_titulo, text_color=Theme.TEXT_MAIN)
        lbl_titulo.pack(side="left")

        # Buscador en tiempo real
        self.txt_buscar = ctk.CTkEntry(top_frame, placeholder_text="🔍 Buscar por marca, modelo o color...", font=Theme.fuente_normal, fg_color=Theme.BG_CARD, text_color=Theme.TEXT_MAIN, width=320, height=38)
        self.txt_buscar.pack(side="right", padx=10)
        self.txt_buscar.bind("<KeyRelease>", self._filtrar_busqueda)

        btn_baja = ctk.CTkButton(top_frame, text="🗑️ Dar de Baja", font=Theme.fuente_subtitulo, fg_color=Theme.DANGER, hover_color="#DC2626", text_color="#FFFFFF", height=38, command=self._procesar_baja_seleccionada)
        btn_baja.pack(side="right", padx=5)

    def _construir_tabla(self):
        style = ttk.Style()
        style.theme_use("clam")
        
        style.configure("Treeview", background=Theme.BG_CARD, foreground=Theme.TEXT_MAIN, fieldbackground=Theme.BG_CARD, rowheight=30, font=Theme.fuente_normal)
        style.configure("Treeview.Heading", background=Theme.BG_SIDEBAR, foreground=Theme.ACCENT, font=Theme.fuente_subtitulo)
        style.map("Treeview", background=[("selected", Theme.ACCENT)], foreground=[("selected", "#FFFFFF")])

        columnas = ("id", "marca", "modelo", "color", "forma", "proveedor", "stock")
        self.tabla = ttk.Treeview(self, columns=columnas, show="headings", selectmode="extended")

        headers = [("ID", 50), ("Marca", 130), ("Modelo", 150), ("Color", 110), ("Forma", 110), ("Proveedor", 150), ("Stock Físico", 100)]
        for col, (texto, ancho) in zip(columnas, headers):
            self.tabla.heading(col, text=texto)
            self.tabla.column(col, width=ancho, anchor="center" if col in ("id", "stock") else "w")

        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscroll=scrollbar.set)

        self.tabla.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tabla.bind("<Double-1>", self._abrir_modal_edicion)

    def cargar_datos(self, filtro=""):
        for item in self.tabla.get_children():
            self.tabla.delete(item)

        todos_los_productos = obtener_inventario_completo()
        
        for p in todos_los_productos:
            # p: (id, marca, modelo, color, forma, proveedor, stock, ruta_foto)
            cadena_busqueda = f"{p[0]} {p[1]} {p[2]} {p[3]} {p[4]} {p[5]}".lower()
            if filtro.lower() in cadena_busqueda:
                self.tabla.insert("", "end", values=(p[0], p[1], p[2], p[3], p[4], p[5], p[6]), tags=(str(p[7]),))

    def _filtrar_busqueda(self, event):
        self.cargar_datos(self.txt_buscar.get())

    def _abrir_modal_edicion(self, event):
        item_sel = self.tabla.selection()
        if not item_sel:
            return
        
        valores_fila = self.tabla.item(item_sel[0], "values")
        ruta_foto = self.tabla.item(item_sel[0], "tags")[0]
        
        datos_completos = list(valores_fila) + [ruta_foto]
        VentanaEditarProducto(self, datos_completos, self.cargar_datos)

    def _procesar_baja_seleccionada(self):
        items = self.tabla.selection()
        if not items:
            messagebox.showwarning("Atención", "Seleccioná al menos un ítem para dar de baja.")
            return

        if messagebox.askyesno("Confirmar Baja", f"¿Estás seguro de registrar la baja física de {len(items)} producto(s)?"):
            for item in items:
                val = self.tabla.item(item, "values")
                id_prod = val[0]
                stock_actual = int(val[6])
                if stock_actual > 0:
                    registrar_baja_stock(id_prod, cantidad=1, motivo="Baja manual desde inventario")
            self.cargar_datos()


# ==============================================================================
# MODAL DE EDICIÓN CON FIX DE MEMORIA Y VALIDACIÓN DE TECLADO
# ==============================================================================
class VentanaEditarProducto(ctk.CTkToplevel):
    def __init__(self, parent, datos_fila, callback_recarga):
        super().__init__(parent)
        self.callback_recarga = callback_recarga
        self.cmd_valida = self.register(validar_solo_numeros)

        self.id_prod, self.marca, self.modelo, self.color, self.forma, self.proveedor, self.stock, self.ruta_foto = datos_fila

        self.title(f"Editar Producto #{self.id_prod}")
        self.geometry("750x600")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.configure(fg_color=Theme.BG_MAIN)

        self.grid_columnconfigure(0, weight=4)
        self.grid_columnconfigure(1, weight=3)

        self.form_frame = ctk.CTkFrame(self, fg_color=Theme.BG_CARD, corner_radius=12)
        self.form_frame.grid(row=0, column=0, padx=15, pady=15, sticky="nsew")

        self.photo_frame = ctk.CTkFrame(self, fg_color=Theme.BG_CARD, corner_radius=12)
        self.photo_frame.grid(row=0, column=1, padx=(0, 15), pady=15, sticky="nsew")

        self._construir_formulario()
        self._construir_modulo_foto()

    def _construir_formulario(self):
        campos = [
            ("Marca:", "txt_marca", self.marca, False),
            ("Proveedor:", "txt_proveedor", self.proveedor, False),
            ("Modelo:", "txt_modelo", self.modelo, False),
            ("Color:", "txt_color", self.color, False),
            ("Forma:", "txt_forma", self.forma, False),
            ("Stock Actual Físico:", "txt_stock", str(self.stock), True) # True = Bloquear letras
        ]

        for idx, (label_text, attr_name, valor_inicial, solo_num) in enumerate(campos):
            lbl = ctk.CTkLabel(self.form_frame, text=label_text, font=Theme.fuente_normal, text_color=Theme.TEXT_MAIN)
            lbl.grid(row=idx*2, column=0, padx=20, pady=(6, 2), sticky="w")

            kwargs = {"font": Theme.fuente_normal, "fg_color": Theme.BG_MAIN, "text_color": Theme.TEXT_MAIN, "height": 32}
            if solo_num:
                kwargs["validate"] = "key"
                kwargs["validatecommand"] = (self.cmd_valida, "%P")

            entry = ctk.CTkEntry(self.form_frame, **kwargs)
            entry.insert(0, valor_inicial)
            entry.grid(row=idx*2+1, column=0, padx=20, pady=(0, 4), sticky="ew")
            setattr(self, attr_name, entry)

        self.btn_guardar = ctk.CTkButton(self.form_frame, text="💾 Guardar Cambios", font=Theme.fuente_subtitulo, fg_color=Theme.ACCENT, hover_color=Theme.ACCENT_HOVER, text_color="#FFFFFF", height=38, command=self._procesar_guardado)
        self.btn_guardar.grid(row=12, column=0, padx=20, pady=(15, 10), sticky="ew")

    def _construir_modulo_foto(self):
        self.lbl_contenedor_foto = ctk.CTkLabel(self.photo_frame, text="")
        self.lbl_contenedor_foto.pack(fill="both", expand=True, padx=15, pady=15)
        
        self.imagen_persistente = None
        self._renderizar_miniatura_foto()

        # Frame contenedor para distribuir los dos botones de foto
        frame_acciones_foto = ctk.CTkFrame(self.photo_frame, fg_color="transparent")
        frame_acciones_foto.pack(fill="x", padx=15, pady=(0, 15))

        self.btn_cambiar_foto = ctk.CTkButton(
            frame_acciones_foto, text="📸 Subir Foto", 
            font=Theme.fuente_normal, fg_color=Theme.BG_SIDEBAR, 
            hover_color=Theme.BG_INPUT, text_color=Theme.TEXT_MAIN, height=36, 
            command=self._subir_foto
        )
        self.btn_cambiar_foto.pack(side="left", fill="x", expand=True, padx=(0, 5))

        self.btn_eliminar_foto = ctk.CTkButton(
            frame_acciones_foto, text="🗑️ Eliminar", 
            font=Theme.fuente_normal, fg_color="#D32F2F", 
            hover_color="#9A0007", text_color="#FFFFFF", height=36, 
            command=self._eliminar_foto
        )
        self.btn_eliminar_foto.pack(side="right", fill="x", expand=True, padx=(5, 0))

    def _renderizar_miniatura_foto(self):
        self.lbl_contenedor_foto.configure(image=None)
        
        if self.ruta_foto and self.ruta_foto != "None" and os.path.exists(str(self.ruta_foto)):
            try:
                # 'with' para cerrar el archivo en disco e img.copy() para pasarlo a RAM
                with Image.open(self.ruta_foto) as img_pil:
                    # NORMALIZAR ORIENTACIÓN EXIF (Corrige fotos giradas)
                    img_orientada = ImageOps.exif_transpose(img_pil)
                    img_copia = img_orientada.copy()
                
                self.imagen_persistente = ctk.CTkImage(light_image=img_copia, dark_image=img_copia, size=(240, 220))
                self.lbl_contenedor_foto.configure(image=self.imagen_persistente, text="")
                
                # ANCLAJE ANTI GARBAGE COLLECTOR
                self.lbl_contenedor_foto.image = self.imagen_persistente
                return
            except Exception as e: 
                print(f"Error renderizado foto: {e}")
                
        self.lbl_contenedor_foto.configure(image=None, text="🖼️\n\nSin Foto", font=Theme.fuente_subtitulo, text_color=Theme.TEXT_MUTED)

    def _subir_foto(self):
        ruta_origen = filedialog.askopenfilename(filetypes=[("Imágenes", "*.jpg *.jpeg *.png *.webp")])
        if not ruta_origen:
            return  

        try:
            m = re.sub(r'[^a-zA-Z0-9]', '', self.txt_marca.get().replace(" ", "_")).lower()
            mod = re.sub(r'[^a-zA-Z0-9]', '', self.txt_modelo.get().replace(" ", "_")).lower()
            _, ext = os.path.splitext(ruta_origen)
            
            # TIMESTAMP ANTI CACHÉ VISUAL
            timestamp_unico = int(time.time())
            ruta_destino = f"imagenes_productos/{m}_{mod}_{self.id_prod}_{timestamp_unico}{ext.lower()}"
            
            if not os.path.exists("imagenes_productos"): 
                os.makedirs("imagenes_productos")
                
            shutil.copy(ruta_origen, ruta_destino)
            
            exito, msg = asociar_foto_a_producto(self.id_prod, ruta_destino)
            if exito:
                self.ruta_foto = ruta_destino
                self._renderizar_miniatura_foto()
                self.callback_recarga()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar la imagen: {e}")

    def _eliminar_foto(self):
        """Desvincula la foto del producto actual en la base de datos sin borrar el archivo físico."""
        if not self.ruta_foto or self.ruta_foto == "None":
            messagebox.showwarning("Atención", "Este producto no tiene ninguna imagen asociada.")
            return

        confirmacion = messagebox.askyesno(
            "Confirmar acción", 
            "¿Deseás quitar la foto asignada a este producto?\n\n(La imagen conservará su archivo en el disco)."
        )
        
        if confirmacion:
            exito, msg = desvincular_foto_producto(self.id_prod)
            if exito:
                self.ruta_foto = None
                self._renderizar_miniatura_foto()
                self.callback_recarga()
                messagebox.showinfo("Éxito", msg)
            else:
                messagebox.showerror("Error", msg)

    def _procesar_guardado(self):
        exito, msg = actualizar_producto_completo(
            self.id_prod, self.txt_marca.get(), self.txt_proveedor.get(),
            self.txt_modelo.get(), self.txt_color.get(), self.txt_forma.get(),
            self.txt_stock.get()
        )
        if exito:
            self.callback_recarga()
            self.destroy()
        else:
            messagebox.showerror("Error de Validación", msg)