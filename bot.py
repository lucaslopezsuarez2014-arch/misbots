from DrissionPage import ChromiumPage, ChromiumOptions
import time
import sys
import os
import requests
import numpy as np
from PIL import Image
from io import BytesIO
import colorsys
import math

class ImageBot:
    def __init__(self):
        # Paleta de colores disponible en rplace.live (mapeo genérico)
        self.color_palette = {
            '1': (255, 255, 255),  # Blanco
            '2': (0, 0, 0),        # Negro
            '3': (255, 0, 0),      # Rojo
            '4': (0, 255, 0),      # Verde
            '5': (0, 0, 255),      # Azul
            '6': (255, 255, 0),    # Amarillo
            '7': (255, 0, 255),    # Magenta
            '8': (0, 255, 255),    # Cian
            '9': (128, 128, 128),  # Gris
            '0': (255, 165, 0),    # Naranja
            'q': (128, 0, 128),    # Púrpura
            'w': (165, 42, 42),    # Marrón
            'e': (192, 192, 192),  # Plata
            'r': (255, 215, 0),    # Dorado
            't': (255, 20, 147),   # Rosa
            'y': (70, 130, 180),   # Azul acero
            'u': (34, 139, 34),    # Verde bosque
            'i': (255, 69, 0),     # Rojo-naranja
            'o': (199, 21, 133),   # Violeta medio
            'p': (46, 139, 87),    # Verde mar
        }
        
        self.page = None
        self.image_data = None
        self.color_mapping = {}
        
    def download_image(self, image_url):
        """Descarga imagen desde URL"""
        try:
            print(f"📥 Descargando imagen desde: {image_url}")
            response = requests.get(image_url, timeout=10)
            response.raise_for_status()
            
            # Cargar imagen con PIL
            image = Image.open(BytesIO(response.content))
            print(f"✅ Imagen cargada: {image.size[0]}x{image.size[1]} píxeles")
            return image
        except Exception as e:
            print(f"❌ Error descargando imagen: {e}")
            return None
    
    def resize_image(self, image, max_width=100, max_height=100):
        """Redimensiona imagen si es muy grande"""
        width, height = image.size
        
        if width <= max_width and height <= max_height:
            return image
            
        # Calcular nuevo tamaño manteniendo proporción
        ratio = min(max_width/width, max_height/height)
        new_width = int(width * ratio)
        new_height = int(height * ratio)
        
        print(f"📏 Redimensionando imagen de {width}x{height} a {new_width}x{new_height}")
        return image.resize((new_width, new_height), Image.Resampling.LANCZOS)
    
    def analyze_colors(self, image):
        """Analiza colores únicos de la imagen"""
        # Convertir a RGB si es necesario
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Obtener datos de píxeles
        pixels = np.array(image)
        height, width, _ = pixels.shape
        
        print(f"🎨 Analizando {width*height} píxeles...")
        
        # Aplanar array para obtener todos los píxeles
        flat_pixels = pixels.reshape(-1, 3)
        
        # Obtener colores únicos
        unique_colors = np.unique(flat_pixels, axis=0)
        print(f"🎨 Encontrados {len(unique_colors)} colores únicos")
        
        return pixels, unique_colors
    
    def find_closest_color(self, target_color, available_colors):
        """Encuentra el color más cercano de una lista de colores disponibles"""
        min_distance = float('inf')
        closest_color = None
        
        for color in available_colors:
            # Calcular distancia euclidiana en RGB
            distance = math.sqrt(sum((a - b) ** 2 for a, b in zip(target_color, color)))
            
            if distance < min_distance:
                min_distance = distance
                closest_color = color
                
        return closest_color
    
    def create_color_mapping(self, image_colors):
        """Crea mapeo de colores de imagen a teclas disponibles"""
        print("🔗 Creando mapeo de colores a teclas...")
        
        for img_color in image_colors:
            # Convertir numpy array a tupla
            img_color_tuple = tuple(img_color)
            
            # Encontrar color más cercano en paleta disponible
            closest_color = self.find_closest_color(img_color_tuple, list(self.color_palette.values()))
            
            # Encontrar tecla correspondiente
            for key, color in self.color_palette.items():
                if color == closest_color:
                    self.color_mapping[img_color_tuple] = key
                    break
        
        print(f"✅ Mapeo creado para {len(self.color_mapping)} colores")
        
        # Mostrar algunos ejemplos del mapeo
        print("\n📋 Ejemplos de mapeo:")
        for i, (img_color, key) in enumerate(list(self.color_mapping.items())[:5]):
            print(f"   RGB{img_color} → '{key}' (RGB{self.color_palette[key]})")
        if len(self.color_mapping) > 5:
            print(f"   ... y {len(self.color_mapping)-5} colores más")
    
    def get_pixel_color_key(self, pixel):
        """Obtiene la tecla correspondiente al color de un píxel"""
        pixel_tuple = tuple(pixel)
        
        # Buscar mapeo exacto
        if pixel_tuple in self.color_mapping:
            return self.color_mapping[pixel_tuple]
        
        # Si no hay mapeo exacto, encontrar el más cercano
        closest_color = self.find_closest_color(pixel_tuple, list(self.color_palette.values()))
        
        for key, color in self.color_palette.items():
            if color == closest_color:
                return key
        
        # Fallback: usar blanco
        return '1'
    
    def get_user_input(self):
        """Obtiene configuración del usuario"""
        print("\n=== CONFIGURACIÓN DEL BOT ===")
        
        # URL de imagen
        image_url = input("🔗 Ingresa la URL de la imagen: ").strip()
        if not image_url:
            print("❌ URL requerida")
            return None
        
        # Posición inicial
        try:
            start_x = int(input("📍 Posición X inicial (default 0): ").strip() or "0")
            start_y = int(input("📍 Posición Y inicial (default 0): ").strip() or "0")
        except ValueError:
            print("❌ Posiciones inválidas, usando 0,0")
            start_x = start_y = 0
        
        # Cooldown
        try:
            cooldown = float(input("⏱️ Cooldown en segundos (default 1.3): ").strip() or "1.3")
        except ValueError:
            print("❌ Cooldown inválido, usando 1.3 segundos")
            cooldown = 1.3
        
        # Patrón de navegación
        print("\n🗺️ Patrones de navegación:")
        print("1. Fila por fila (izquierda a derecha)")
        print("2. Fila por fila (derecha a izquierda)")
        print("3. Espiral (desde centro)")
        
        pattern_choice = input("Selecciona patrón (1-3, default 1): ").strip() or "1"
        
        return {
            'image_url': image_url,
            'start_x': start_x,
            'start_y': start_y,
            'cooldown': cooldown,
            'pattern': pattern_choice
        }
    
    def init_browser(self, start_x, start_y):
        """Inicializa navegador"""
        try:
            url = f"https://rplace.live/?x={start_x}&y={start_y}"
            print(f"🌐 Abriendo rplace.live en posición ({start_x}, {start_y})")
            print(f"URL: {url}")
            
            # Configurar opciones de Chrome
            options = ChromiumOptions()
            options.set_argument("--no-sandbox")
            options.set_argument("--disable-dev-shm-usage")
            options.set_argument("--disable-background-timer-throttling")
            options.set_argument("--disable-backgrounding-occluded-windows")
            options.set_argument("--disable-renderer-backgrounding")
            
            # Buscar Chrome
            chrome_paths = [
                "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                "/usr/bin/google-chrome",
                "/usr/bin/chromium-browser"
            ]
            
            chrome_path = None
            for path in chrome_paths:
                if os.path.exists(path):
                    chrome_path = path
                    break
            
            if chrome_path:
                options.set_browser_path(chrome_path)
                print(f"💻 Usando Chrome desde: {chrome_path}")
            
            # Inicializar navegador
            print("🚀 Inicializando navegador...")
            self.page = ChromiumPage(addr_or_opts=options)
            
            # Navegar al sitio
            print("📡 Cargando rplace.live...")
            self.page.get(url, retry=3)
            
            # Esperar a que cargue la página
            print("⏳ Esperando a que cargue la página...")
            time.sleep(5)
            
            print("✅ ¡Página cargada exitosamente!")
            return True
            
        except Exception as e:
            print(f"❌ Error inicializando navegador: {e}")
            return False
    
    def place_pixel(self, key, cooldown):
        """Coloca un píxel con la tecla especificada"""
        try:
            # Presionar tecla para seleccionar color
            self.page.actions.key_down(key)
            self.page.actions.key_up(key)
            time.sleep(0.1)
            
            # Presionar Enter para colocar píxel
            self.page.actions.key_down('Enter')
            self.page.actions.key_up('Enter')
            time.sleep(0.1)
            
            # Esperar cooldown
            time.sleep(cooldown)
            
        except Exception as e:
            print(f"⚠️ Error colocando píxel: {e}")
    
    def navigate_to_next_pixel(self, current_x, current_y, pattern, width, height, start_x, start_y):
        """Navega al siguiente píxel según el patrón"""
        if pattern == "1":  # Fila por fila (izquierda a derecha)
            current_x += 1
            if current_x >= start_x + width:
                current_x = start_x
                current_y += 1
        
        elif pattern == "2":  # Fila por fila (derecha a izquierda)
            current_x -= 1
            if current_x < start_x:
                current_x = start_x + width - 1
                current_y += 1
        
        elif pattern == "3":  # Espiral (desde centro)
            # Implementación simplificada de espiral
            # Para una implementación completa se necesitaría más lógica
            current_x += 1
            if current_x >= start_x + width:
                current_x = start_x
                current_y += 1
        
        return current_x, current_y
    
    def draw_image(self, config):
        """Función principal para dibujar la imagen"""
        # Descargar y analizar imagen
        image = self.download_image(config['image_url'])
        if not image:
            return False
        
        # Redimensionar imagen
        image = self.resize_image(image)
        
        # Analizar colores
        pixels, unique_colors = self.analyze_colors(image)
        
        # Crear mapeo de colores
        self.create_color_mapping(unique_colors)
        
        # Inicializar navegador
        if not self.init_browser(config['start_x'], config['start_y']):
            return False
        
        # Mostrar información de la imagen
        height, width, _ = pixels.shape
        print(f"\n🎯 Preparado para dibujar imagen de {width}x{height} píxeles")
        print(f"📍 Desde posición ({config['start_x']}, {config['start_y']})")
        print(f"⏱️ Cooldown: {config['cooldown']} segundos")
        print(f"🗺️ Patrón: {config['pattern']}")
        
        input("\n▶️ Presiona Enter cuando estés listo para comenzar...")
        
        # Iniciar dibujo
        current_x = config['start_x']
        current_y = config['start_y']
        pixels_placed = 0
        total_pixels = width * height
        
        print(f"\n🚀 ¡Iniciando dibujo de {total_pixels} píxeles!")
        print("Presiona Ctrl+C para detener el bot\n")
        
        try:
            for y in range(height):
                for x in range(width):
                    # Obtener color del píxel
                    pixel_color = pixels[y, x]
                    color_key = self.get_pixel_color_key(pixel_color)
                    
                    # Colocar píxel
                    self.place_pixel(color_key, config['cooldown'])
                    pixels_placed += 1
                    
                    # Mostrar progreso cada 10 píxeles
                    if pixels_placed % 10 == 0:
                        progress = (pixels_placed / total_pixels) * 100
                        print(f"📊 Progreso: {pixels_placed}/{total_pixels} píxeles ({progress:.1f}%)")
                    
                    # Navegar al siguiente píxel
                    current_x, current_y = self.navigate_to_next_pixel(
                        current_x, current_y, config['pattern'], width, height,
                        config['start_x'], config['start_y']
                    )
                    
                    # Verificar límites
                    if y >= height - 1 and x >= width - 1:
                        break
                
                # Pausa entre filas
                if y < height - 1:
                    print(f"📏 Fila {y+1}/{height} completada")
                    
        except KeyboardInterrupt:
            print(f"\n🛑 Bot detenido por usuario")
            
        except Exception as e:
            print(f"\n❌ Error durante el dibujo: {e}")
            
        finally:
            if self.page:
                self.page.quit()
                print("🌐 Navegador cerrado")
            
            print(f"\n📈 Estadísticas finales:")
            print(f"   Píxeles colocados: {pixels_placed}")
            print(f"   Progreso: {(pixels_placed/total_pixels)*100:.1f}%")
            
        return True

def main():
    """Función principal"""
    print("=== 🤖 BOT DE IMAGEN PARA RPLACE.LIVE ===")
    print("Este bot puede descargar una imagen desde URL y dibujarla en rplace.live")
    print()
    
    try:
        # Crear instancia del bot
        bot = ImageBot()
        
        # Obtener configuración del usuario
        config = bot.get_user_input()
        if not config:
            print("❌ Configuración requerida")
            return
        
        # Ejecutar dibujo
        success = bot.draw_image(config)
        
        if success:
            print("\n✅ ¡Proceso completado!")
        else:
            print("\n❌ El proceso falló")
            
    except KeyboardInterrupt:
        print("\n👋 ¡Hasta luego!")
        
    except Exception as e:
        print(f"\n❌ Error general: {e}")

if __name__ == "__main__":
    main()
