import os
from PIL import Image, ImageDraw

def generar_monograma_optica(ruta_salida, color_hex, tamano=(200, 200), grosor=14):
    """
    Dibuja geométricamente el logo de Óptica Knudsen:
    K espejada + E normal compartiendo el mismo eje vertical central.
    """
    # 1. Crear lienzo totalmente transparente (RGBA)
    imagen = Image.new("RGBA", tamano, (0, 0, 0, 0))
    draw = ImageDraw.Draw(imagen)
    
    ancho, alto = tamano
    
    # 2. Definir puntos clave basados en proporciones del lienzo
    centro_x = ancho // 2
    centro_y = alto // 2
    
    margen_superior = int(alto * 0.18)
    margen_inferior = alto - margen_superior
    
    extremo_izquierdo = int(ancho * 0.18)
    extremo_derecho = ancho - extremo_izquierdo
    extremo_medio_derecho = int(ancho * 0.72) # El palito del medio de la E es más corto
    
    # Configuración de color
    # Convertimos el Hexadecimal (#RRGGBB) a una tupla RGB para PIL
    color_rgb = tuple(int(color_hex.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))
    
    # 3. DIBUJAR EJE VERTICAL COMPARTIDO (El "lateral" común)
    draw.line([(centro_x, margen_superior), (centro_x, margen_inferior)], fill=color_rgb, width=grosor, joint="round")
    
    # 4. DIBUJAR "K" ESPEJADA (Lado Izquierdo)
    draw.line([(centro_x, centro_y), (extremo_izquierdo, margen_superior)], fill=color_rgb, width=grosor, joint="round")
    draw.line([(centro_x, centro_y), (extremo_izquierdo, margen_inferior)], fill=color_rgb, width=grosor, joint="round")
    
    # 5. DIBUJAR "E" NORMAL (Lado Derecho)
    draw.line([(centro_x, margen_superior), (extremo_derecho, margen_superior)], fill=color_rgb, width=grosor, joint="round") # Barra superior
    draw.line([(centro_x, centro_y), (extremo_medio_derecho, centro_y)], fill=color_rgb, width=grosor, joint="round")       # Barra del medio
    draw.line([(centro_x, margen_inferior), (extremo_derecho, margen_inferior)], fill=color_rgb, width=grosor, joint="round") # Barra inferior

    # 6. Guardar el archivo asegurando que la carpeta exista
    os.makedirs(os.path.dirname(ruta_salida), exist_ok=True)
    imagen.save(ruta_salida, "PNG")
    print(f"[ÉXITO] Logo generado en: {ruta_salida}")

if __name__ == "__main__":
    # Definimos las rutas apuntando a tu carpeta de assets
    # Subimos un nivel para salir de 'utils' y entrar a 'assets'
    ruta_assets = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "assets"))
    
    # PALETA DE COLORES (Alineada a tu Theme)
    # Modo Oscuro: Usamos el verde/lima neón que resalta sobre el gris oscuro
    COLOR_DARK_MODE = "#DEFF9A" 
    # Modo Claro: Usamos un azul/gris pizarra profundo de alta categoría
    COLOR_LIGHT_MODE = "#0F172A" 
    
    # Ejecutamos la generación (Hacemos un lienzo cuadrado de 200x200 de alta resolución)
    generar_monograma_optica(os.path.join(ruta_assets, "logo_dark.png"), COLOR_DARK_MODE)
    generar_monograma_optica(os.path.join(ruta_assets, "logo_light.png"), COLOR_LIGHT_MODE)