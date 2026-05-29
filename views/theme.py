import customtkinter as ctk

class Theme:
    # --- PALETA DE COLORES (Tuplas: Modo Claro, Modo Oscuro) ---
    BG_MAIN = ("#F8FAFC", "#0F172A")       # Fondo de la app (Slate 50 / Slate 900)
    BG_SIDEBAR = ("#F1F5F9", "#1E293B")    # Fondo barra lateral (Slate 100 / Slate 800)
    BG_CARD = ("#FFFFFF", "#334155")       # Fondo de tarjetas/módulos
    
    # Acentos de identidad (Verde Esmeralda para Claro / Verde Lima para Oscuro)
    ACCENT = ("#059669", "#DEFF9A")        
    ACCENT_HOVER = ("#047857", "#C5E67A")
    
    # Texto
    TEXT_MAIN = ("#0F172A", "#F8FAFC")
    TEXT_MUTED = ("#64748B", "#94A3B8")

    # --- FACTORIES DE FUENTES ---
    # Usamos métodos de clase para que CustomTkinter inicialice la fuente 
    # correctamente según la resolución de pantalla activa (High DPI).
    @classmethod
    def fuente_titulo(cls):
        return ctk.CTkFont(family="Helvetica", size=22, weight="bold")
        
    @classmethod
    def fuente_subtitulo(cls):
        return ctk.CTkFont(family="Helvetica", size=16, weight="bold")
        
    @classmethod
    def fuente_normal(cls):
        return ctk.CTkFont(family="Arial", size=14, weight="normal")