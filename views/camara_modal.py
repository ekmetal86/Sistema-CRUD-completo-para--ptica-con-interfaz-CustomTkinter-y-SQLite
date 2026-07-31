import os
import tempfile
import cv2
from PIL import Image
import customtkinter as ctk
from views.theme import Theme

class CamaraModal(ctk.CTkToplevel):
    def __init__(self, parent, al_capturar_callback):
        super().__init__(parent)
        self.al_capturar_callback = al_capturar_callback
        self.cap = None
        self.frame_actual = None
        self.ejecutando = False

        self.title("📷 Capturar Foto de Producto")
        self.geometry("660x560")
        self.resizable(False, False)
        
        # Mantiene la ventana siempre al frente (modal)
        self.grab_set()

        # Al cerrar la ventana desde la 'X', liberamos la cámara
        self.protocol("WM_DELETE_WINDOW", self._cerrar_camara)

        self._construir_ui()
        self._iniciar_camara()

    def _construir_ui(self):
        # Etiqueta para el video
        self.lbl_video = ctk.CTkLabel(self, text="Iniciando cámara...", font=Theme.fuente_subtitulo)
        self.lbl_video.pack(pady=15, padx=15, fill="both", expand=True)

        # Frame de botones
        frame_btn = ctk.CTkFrame(self, fg_color="transparent")
        frame_btn.pack(fill="x", pady=15, padx=20)

        btn_capturar = ctk.CTkButton(
            frame_btn, text="📸 Tomar Foto", 
            font=Theme.fuente_subtitulo, fg_color=Theme.ACCENT, 
            hover_color=Theme.ACCENT_HOVER, height=40,
            command=self._tomar_foto
        )
        btn_capturar.pack(side="left", expand=True, fill="x", padx=(0, 10))

        btn_cancelar = ctk.CTkButton(
            frame_btn, text="Cancelar", 
            font=Theme.fuente_normal, fg_color=Theme.DANGER, 
            hover_color="#C0392B", height=40,
            command=self._cerrar_camara
        )
        btn_cancelar.pack(side="right", padx=(10, 0))

    def _iniciar_camara(self):
        # 0 es el índice predeterminado para la webcam integrada/USB
        self.cap = cv2.VideoCapture(0)

        if not self.cap.isOpened():
            self.lbl_video.configure(text="❌ No se detectó ninguna cámara disponible.", text_color=Theme.DANGER)
            return

        self.ejecutando = True
        self._actualizar_frame()

    def _actualizar_frame(self):
        if not self.ejecutando or not self.cap.isOpened():
            return

        ret, frame = self.cap.read()
        if ret:
            # OpenCV usa BGR, Tkinter necesita RGB
            self.frame_actual = frame.copy()
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Convertimos el array de numpy a imagen PIL y luego a CTkImage
            img_pil = Image.fromarray(frame_rgb)
            img_ctk = ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=(620, 420))

            self.lbl_video.configure(image=img_ctk, text="")

        # Programamos la siguiente actualización en 15ms (~60 fps)
        self.after(15, self._actualizar_frame)

    def _tomar_foto(self):
        if self.frame_actual is None:
            return

        # Guardamos la captura en la carpeta temporal del sistema operativo
        temp_dir = tempfile.gettempdir()
        ruta_temp = os.path.join(temp_dir, "captura_optica_temp.jpg")

        # Guardamos la imagen
        cv2.imwrite(ruta_temp, self.frame_actual)

        # Pasamos la ruta temporal a la vista principal
        self.al_capturar_callback(ruta_temp)
        self._cerrar_camara()

    def _cerrar_camara(self):
        self.ejecutando = False
        if self.cap and self.cap.isOpened():
            self.cap.release()
        self.destroy()