import customtkinter as ctk

class Theme:
    """Configuración centralizada de colores y tipografías (Modo Oscuro)."""
    # Paleta de Colores Principal
    BG_MAIN = "#121214"
    BG_SIDEBAR = "#18181B"
    BG_CARD = "#1E1E22"
    BG_INPUT = "#27272A"
    
    # Colores de Acento y Estado
    ACCENT = "#F97316"          # Naranja corporativo
    ACCENT_HOVER = "#EA580C"    # Naranja oscuro para hover
    
    TEXT_MAIN = "#F4F4F5"
    TEXT_MUTED = "#A1A1AA"
    
    SUCCESS = "#22C55E"         # Verde para stock ok / ingresos
    DANGER = "#EF4444"          # Rojo para bajas / errores
    WARNING = "#F59E0B"

    # Tipografías Consistentes
    fuente_titulo = ("Segoe UI", 20, "bold")
    fuente_subtitulo = ("Segoe UI", 13, "bold")
    fuente_normal = ("Segoe UI", 12)
    fuente_small = ("Segoe UI", 10)