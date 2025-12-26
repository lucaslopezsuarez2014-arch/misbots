# -*- coding: utf-8 -*-
import webbrowser
import pyautogui
import time
import sys
import os
import requests
import numpy as np
from PIL import Image, ImageTk
from io import BytesIO
import colorsys
import math
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading

class ImageBotGUI:
    def __init__(self, root):
        # Configurar pyautogui para evitar fail-safe
        pyautogui.FAILSAFE = False
        
        self.root = root
        self.root.title("🤖 Bot de Imagen para rplace.live")
        self.root.geometry("800x700")
        self.root.configure(bg='#2b2b2b')
        
        # Paleta de colores disponible en rplace.live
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
        
        self.browser_process = None
        self.image_data = None
        self.color_mapping = {}
        self.is_running = False
        self.current_config = {}
        
        self.setup_ui()
        
    def setup_ui(self):
        """Configura la interfaz de usuario"""
        # Título
        title_label = tk.Label(
            self.root, 
            text="🤖 Bot de Imagen para rplace.live",
            font=('Arial', 20, 'bold'),
            bg='#2b2b2b',
            fg='#ffffff'
        )
        title_label.pack(pady=10)
        
        # Frame principal
        main_frame = tk.Frame(self.root, bg='#2b2b2b')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Sección de imagen
        self.create_image_section(main_frame)
        
        # Sección de configuración
        self.create_config_section(main_frame)
        
        # Sección de progreso
        self.create_progress_section(main_frame)
        
        # Botones
        self.create_buttons_section(main_frame)
        
        # Sección de paleta de colores
        self.create_color_palette_section(main_frame)
        
    def create_image_section(self, parent):
        """Crea la sección de configuración de imagen"""
        image_frame = tk.LabelFrame(parent, text="🖼️ Configuración de Imagen", 
                                   font=('Arial', 12, 'bold'),
                                   bg='#2b2b2b', fg='#ffffff')
        image_frame.pack(fill=tk.X, pady=5)
        
        # URL de imagen
        url_frame = tk.Frame(image_frame, bg='#2b2b2b')
        url_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(url_frame, text="URL de Imagen:", font=('Arial', 10),
                bg='#2b2b2b', fg='#ffffff').pack(side=tk.LEFT)
        
        self.url_entry = tk.Entry(url_frame, font=('Arial', 10), width=50)
        self.url_entry.pack(side=tk.LEFT, padx=10, fill=tk.X, expand=True)
        
        tk.Button(url_frame, text="📁", command=self.load_image_from_file,
                 bg='#4a4a4a', fg='white', width=3).pack(side=tk.RIGHT)
        
        # Preview de imagen
        self.preview_frame = tk.Frame(image_frame, bg='#2b2b2b')
        self.preview_frame.pack(pady=10)
        
        self.preview_label = tk.Label(self.preview_frame, text="No hay imagen cargada",
                                     bg='#2b2b2b', fg='#888888')
        self.preview_label.pack()
        
        # Botón de análisis
        tk.Button(image_frame, text="🔍 Analizar Imagen", command=self.analyze_image,
                 bg='#4a90e2', fg='white', font=('Arial', 10, 'bold')).pack(pady=10)
        
    def create_config_section(self, parent):
        """Crea la sección de configuración"""
        config_frame = tk.LabelFrame(parent, text="⚙️ Configuración",
                                    font=('Arial', 12, 'bold'),
                                    bg='#2b2b2b', fg='#ffffff')
        config_frame.pack(fill=tk.X, pady=5)
        
        # Posición inicial
        pos_frame = tk.Frame(config_frame, bg='#2b2b2b')
        pos_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(pos_frame, text="Posición Inicial:", font=('Arial', 10),
                bg='#2b2b2b', fg='#ffffff').pack(side=tk.LEFT)
        
        tk.Label(pos_frame, text="X:", font=('Arial', 10),
                bg='#2b2b2b', fg='#ffffff').pack(side=tk.LEFT, padx=(10,2))
        
        self.x_entry = tk.Entry(pos_frame, font=('Arial', 10), width=8)
        self.x_entry.pack(side=tk.LEFT)
        self.x_entry.insert(0, "0")
        
        tk.Label(pos_frame, text="Y:", font=('Arial', 10),
                bg='#2b2b2b', fg='#ffffff').pack(side=tk.LEFT, padx=(10,2))
        
        self.y_entry = tk.Entry(pos_frame, font=('Arial', 10), width=8)
        self.y_entry.pack(side=tk.LEFT)
        self.y_entry.insert(0, "0")
        
        # Cooldown
        cooldown_frame = tk.Frame(config_frame, bg='#2b2b2b')
        cooldown_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(cooldown_frame, text="Cooldown (segundos):", font=('Arial', 10),
                bg='#2b2b2b', fg='#ffffff').pack(side=tk.LEFT)
        
        self.cooldown_var = tk.StringVar(value="1.3")
        cooldown_scale = tk.Scale(cooldown_frame, from_=0.5, to=5.0, resolution=0.1,
                                 orient=tk.HORIZONTAL, variable=self.cooldown_var,
                                 bg='#2b2b2b', fg='white', highlightthickness=0)
        cooldown_scale.pack(side=tk.RIGHT, padx=10, fill=tk.X, expand=True)
        
        # Patrón de navegación
        pattern_frame = tk.Frame(config_frame, bg='#2b2b2b')
        pattern_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(pattern_frame, text="Patrón de Navegación:", font=('Arial', 10),
                bg='#2b2b2b', fg='#ffffff').pack(side=tk.LEFT)
        
        self.pattern_var = tk.StringVar(value="1")
        patterns = [
            ("Fila por fila (←→)", "1"),
            ("Fila por fila (→←)", "2"),
            ("Espiral", "3")
        ]
        
        for text, value in patterns:
            tk.Radiobutton(pattern_frame, text=text, variable=self.pattern_var,
                          value=value, bg='#2b2b2b', fg='white', 
                          selectcolor='#4a4a4a').pack(side=tk.LEFT, padx=5)
        
    def create_progress_section(self, parent):
        """Crea la sección de progreso"""
        progress_frame = tk.LabelFrame(parent, text="📊 Progreso",
                                      font=('Arial', 12, 'bold'),
                                      bg='#2b2b2b', fg='#ffffff')
        progress_frame.pack(fill=tk.X, pady=5)
        
        # Barra de progreso
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var,
                                          maximum=100, length=400)
        self.progress_bar.pack(pady=5)
        
        # Labels de información
        self.status_label = tk.Label(progress_frame, text="Listo para comenzar",
                                    font=('Arial', 10),
                                    bg='#2b2b2b', fg='#888888')
        self.status_label.pack()
        
        # Log de actividad
        log_frame = tk.Frame(progress_frame, bg='#2b2b2b')
        log_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.log_text = tk.Text(log_frame, height=6, font=('Courier', 9),
                               bg='#1e1e1e', fg='#ffffff', wrap=tk.WORD)
        scrollbar = tk.Scrollbar(log_frame)
        
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.log_text.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.log_text.yview)
        
    def create_buttons_section(self, parent):
        """Crea los botones principales"""
        button_frame = tk.Frame(parent, bg='#2b2b2b')
        button_frame.pack(fill=tk.X, pady=10)
        
        self.start_button = tk.Button(button_frame, text="🚀 Iniciar Bot",
                                     command=self.start_bot,
                                     bg='#28a745', fg='white',
                                     font=('Arial', 12, 'bold'),
                                     height=2, width=15)
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        self.stop_button = tk.Button(button_frame, text="🛑 Detener Bot",
                                    command=self.stop_bot,
                                    bg='#dc3545', fg='white',
                                    font=('Arial', 12, 'bold'),
                                    height=2, width=15,
                                    state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        self.clear_log_button = tk.Button(button_frame, text="🧹 Limpiar Log",
                                         command=self.clear_log,
                                         bg='#6c757d', fg='white',
                                         font=('Arial', 10),
                                         height=2, width=12)
        self.clear_log_button.pack(side=tk.RIGHT, padx=5)
        
    def create_color_palette_section(self, parent):
        """Crea la sección de paleta de colores"""
        palette_frame = tk.LabelFrame(parent, text="🎨 Paleta de Colores Disponibles",
                                     font=('Arial', 12, 'bold'),
                                     bg='#2b2b2b', fg='#ffffff')
        palette_frame.pack(fill=tk.X, pady=5)
        
        colors_frame = tk.Frame(palette_frame, bg='#2b2b2b')
        colors_frame.pack(fill=tk.X, pady=5)
        
        # Crear grid de colores
        keys = list(self.color_palette.keys())
        for i, key in enumerate(keys):
            row = i // 10
            col = i % 10
            
            color = self.color_palette[key]
            hex_color = f'#{color[0]:02x}{color[1]:02x}{color[2]:02x}'
            
            color_button = tk.Button(
                colors_frame, text=f'{key}',
                bg=hex_color, fg='white' if sum(color) < 384 else 'black',
                font=('Arial', 8, 'bold'),
                width=3, height=1,
                command=lambda k=key: self.log_message(f"Tecla {k} seleccionada")
            )
            color_button.grid(row=row, column=col, padx=2, pady=2)
    
    def load_image_from_file(self):
        """Carga imagen desde archivo local"""
        file_path = filedialog.askopenfilename(
            title="Seleccionar imagen",
            filetypes=[
                ("Imágenes", "*.jpg *.jpeg *.png *.gif *.bmp"),
                ("Todos los archivos", "*.*")
            ]
        )
        
        if file_path:
            try:
                # Convertir archivo local a URL de datos
                import base64
                with open(file_path, 'rb') as f:
                    image_data = f.read()
                    encoded = base64.b64encode(image_data).decode()
                    
                # Detectar tipo de imagen
                if file_path.lower().endswith(('.png',)):
                    mime_type = 'image/png'
                elif file_path.lower().endswith(('.gif',)):
                    mime_type = 'image/gif'
                else:
                    mime_type = 'image/jpeg'
                
                data_url = f'data:{mime_type};base64,{encoded}'
                self.url_entry.delete(0, tk.END)
                self.url_entry.insert(0, data_url)
                
                self.log_message(f"Imagen cargada: {os.path.basename(file_path)}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Error cargando imagen: {e}")
    
    def analyze_image(self):
        """Analiza la imagen desde la URL"""
        image_url = self.url_entry.get().strip()
        
        if not image_url:
            messagebox.showerror("Error", "Por favor ingresa una URL de imagen")
            return
        
        self.log_message("🔍 Analizando imagen...")
        
        try:
            # Descargar imagen
            response = requests.get(image_url, timeout=10)
            response.raise_for_status()
            
            # Cargar con PIL
            image = Image.open(BytesIO(response.content))
            
            # Redimensionar para preview
            preview_size = (200, 200)
            if image.size[0] > preview_size[0] or image.size[1] > preview_size[1]:
                ratio = min(preview_size[0]/image.size[0], preview_size[1]/image.size[1])
                new_size = (int(image.size[0]*ratio), int(image.size[1]*ratio))
                image = image.resize(new_size, Image.Resampling.LANCZOS)
            
            # Convertir para tkinter
            photo = ImageTk.PhotoImage(image)
            
            # Mostrar preview
            self.preview_label.configure(image=photo, text="")
            self.preview_label.image = photo  # Mantener referencia
            
            # Analizar colores
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            pixels = np.array(image)
            flat_pixels = pixels.reshape(-1, 3)
            unique_colors = np.unique(flat_pixels, axis=0)
            
            self.log_message(f"✅ Imagen cargada: {image.size[0]}x{image.size[1]} píxeles")
            self.log_message(f"🎨 Colores únicos encontrados: {len(unique_colors)}")
            
            # Guardar imagen para el bot
            self.current_image = Image.open(BytesIO(response.content))
            
        except Exception as e:
            messagebox.showerror("Error", f"Error analizando imagen: {e}")
            self.log_message(f"❌ Error: {e}")
    
    def download_image(self, image_url):
        """Descarga imagen desde URL"""
        try:
            self.log_message(f"📥 Descargando imagen...")
            response = requests.get(image_url, timeout=10)
            response.raise_for_status()
            
            image = Image.open(BytesIO(response.content))
            self.log_message(f"✅ Imagen cargada: {image.size[0]}x{image.size[1]} píxeles")
            return image
        except Exception as e:
            self.log_message(f"❌ Error descargando imagen: {e}")
            return None
    
    def resize_image(self, image, max_width=100, max_height=100):
        """Redimensiona imagen"""
        width, height = image.size
        
        if width <= max_width and height <= max_height:
            return image
            
        ratio = min(max_width/width, max_height/height)
        new_width = int(width * ratio)
        new_height = int(height * ratio)
        
        self.log_message(f"📏 Redimensionando: {width}x{height} → {new_width}x{new_height}")
        return image.resize((new_width, new_height), Image.Resampling.LANCZOS)
    
    def analyze_colors(self, image):
        """Analiza colores de la imagen"""
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        pixels = np.array(image)
        height, width, _ = pixels.shape
        flat_pixels = pixels.reshape(-1, 3)
        unique_colors = np.unique(flat_pixels, axis=0)
        
        self.log_message(f"🎨 Analizando {width*height} píxeles...")
        self.log_message(f"🎨 Colores únicos: {len(unique_colors)}")
        
        return pixels, unique_colors
    
    def find_closest_color(self, target_color, available_colors):
        """Encuentra color más cercano"""
        min_distance = float('inf')
        closest_color = None
        
        for color in available_colors:
            distance = math.sqrt(sum((a - b) ** 2 for a, b in zip(target_color, color)))
            
            if distance < min_distance:
                min_distance = distance
                closest_color = color
                
        return closest_color
    
    def create_color_mapping(self, image_colors):
        """Crea mapeo de colores"""
        self.log_message("🔗 Creando mapeo de colores...")
        
        for img_color in image_colors:
            img_color_tuple = tuple(img_color)
            closest_color = self.find_closest_color(img_color_tuple, list(self.color_palette.values()))
            
            for key, color in self.color_palette.items():
                if color == closest_color:
                    self.color_mapping[img_color_tuple] = key
                    break
        
        self.log_message(f"✅ Mapeo creado para {len(self.color_mapping)} colores")
    
    def get_pixel_color_key(self, pixel):
        """Obtiene tecla para color de píxel"""
        pixel_tuple = tuple(pixel)
        
        if pixel_tuple in self.color_mapping:
            return self.color_mapping[pixel_tuple]
        
        closest_color = self.find_closest_color(pixel_tuple, list(self.color_palette.values()))
        
        for key, color in self.color_palette.items():
            if color == closest_color:
                return key
        
        return '1'
    
    def init_browser(self, start_x, start_y):
        """Inicializa navegador visible y espera interacción manual"""
        try:
            self.log_message("🚀 Iniciando navegador visible...")
            
            # Abrir rplace.live en el navegador por defecto
            webbrowser.open("https://rplace.live")
            self.log_message("🌐 rplace.live abierto en tu navegador")
            
            # Instrucciones claras para el usuario
            self.log_message("📋 INSTRUCCIONES IMPORTANTES:")
            self.log_message("1. NO cierres la ventana del navegador")
            self.log_message("2. NO cambies de pestaña durante el bot")
            self.log_message("3. Mantén la ventana del navegador visible")
            self.log_message("4. El bot enviará keystrokes automáticamente")
            self.log_message("5. Presiona 'Detener Bot' si necesitas parar")
            
            # Configurar coordenadas iniciales para click tracking
            self.start_x = start_x
            self.start_y = start_y
            
            # Dar tiempo para que el usuario prepare todo
            self.log_message("⏳ Preparando bot en 5 segundos...")
            for i in range(5, 0, -1):
                self.log_message(f"⏰ {i}...")
                time.sleep(1)
            
            return True
            
        except Exception as e:
            self.log_message(f"❌ Error navegador: {e}")
            return False
    
    def place_pixel(self, key, cooldown):
        """Coloca un píxel automáticamente usando keystrokes"""
        try:
            # Asegurar que el browser esté enfocado
            self.log_message("🔍 Verificando foco del navegador...")
            pyautogui.click()  # Hacer clic para enfocar
            
            # Dar un momento para que la ventana esté lista
            time.sleep(0.1)
            
            # Usar pyautogui para enviar keystrokes automáticamente
            pyautogui.write(key, interval=0.01)  # Enviar la tecla del color
            time.sleep(0.05)
            pyautogui.press('enter')  # Confirmar la colocación
            time.sleep(0.05)
            
            # Log el progreso
            self.log_message(f"✅ Píxel '{key}' colocado automáticamente")
            
            # Esperar el cooldown
            for i in range(int(cooldown * 10)):
                if not self.is_running:
                    break
                time.sleep(0.1)
            
        except pyautogui.FailSafeException:
            self.log_message("⚠️ Fail-safe activado - mueve el mouse del centro de la pantalla")
            time.sleep(2)
        except Exception as e:
            self.log_message(f"⚠️ Error colocando píxel: {e}")
            # Fallback a instrucciones manuales si la automatización falla
            self.log_message(f"🎯 Presiona manualmente: '{key}' y luego Enter")
            time.sleep(cooldown)
    
    def draw_image_thread(self):
        """Hilo principal para dibujar imagen"""
        try:
            # Obtener configuración
            config = {
                'image_url': self.url_entry.get().strip(),
                'start_x': int(self.x_entry.get() or "0"),
                'start_y': int(self.y_entry.get() or "0"),
                'cooldown': float(self.cooldown_var.get()),
                'pattern': self.pattern_var.get()
            }
            
            if not config['image_url']:
                self.log_message("❌ URL de imagen requerida")
                return
            
            # Descargar y analizar imagen
            image = self.download_image(config['image_url'])
            if not image:
                return
            
            image = self.resize_image(image)
            pixels, unique_colors = self.analyze_colors(image)
            self.create_color_mapping(unique_colors)
            
            # Inicializar navegador
            if not self.init_browser(config['start_x'], config['start_y']):
                return
            
            # Comenzar dibujo
            height, width, _ = pixels.shape
            total_pixels = width * height
            pixels_placed = 0
            
            self.log_message(f"🎯 Iniciando dibujo: {width}x{height} píxeles")
            self.log_message(f"📍 Desde ({config['start_x']}, {config['start_y']})")
            self.log_message(f"⏱️ Cooldown: {config['cooldown']}s")
            
            current_x = config['start_x']
            current_y = config['start_y']
            
            for y in range(height):
                if not self.is_running:
                    break
                    
                for x in range(width):
                    if not self.is_running:
                        break
                    
                    # Obtener color del píxel
                    pixel_color = pixels[y, x]
                    color_key = self.get_pixel_color_key(pixel_color)
                    
                    # Colocar píxel
                    self.place_pixel(color_key, config['cooldown'])
                    pixels_placed += 1
                    
                    # Actualizar progreso
                    progress = (pixels_placed / total_pixels) * 100
                    self.progress_var.set(progress)
                    self.status_label.config(text=f"Colocando píxel {pixels_placed}/{total_pixels} ({progress:.1f}%)")
                    
                    # Navegar al siguiente píxel
                    current_x += 1
                    if current_x >= config['start_x'] + width:
                        current_x = config['start_x']
                        current_y += 1
                    
                    # Log cada 50 píxeles
                    if pixels_placed % 50 == 0:
                        self.log_message(f"📊 Progreso: {pixels_placed}/{total_pixels} ({progress:.1f}%)")
                
                self.log_message(f"📏 Fila {y+1}/{height} completada")
            
            if self.is_running:
                self.log_message("✅ ¡Dibujo completado!")
                self.status_label.config(text="✅ Dibujo completado")
            
        except Exception as e:
            self.log_message(f"❌ Error durante dibujo: {e}")
            
        finally:
            self.is_running = False
            if self.page:
                self.page.quit()
                self.log_message("🌐 Navegador cerrado")
            
            # Reactivar botón de inicio
            self.start_button.config(state=tk.NORMAL)
            self.stop_button.config(state=tk.DISABLED)
    
    def start_bot(self):
        """Inicia el bot"""
        if self.is_running:
            return
        
        self.is_running = True
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.progress_var.set(0)
        
        self.log_message("🚀 Iniciando bot...")
        
        # Iniciar hilo de dibujo
        self.bot_thread = threading.Thread(target=self.draw_image_thread, daemon=True)
        self.bot_thread.start()
    
    def stop_bot(self):
        """Detiene el bot"""
        self.is_running = False
        self.log_message("🛑 Deteniendo bot...")
        
        if self.browser_process:
            try:
                # No necesitamos cerrar el navegador manualmente ya que es controlado por el usuario
                self.log_message("💡 Recuerda cerrar la ventana del navegador manualmente si es necesario")
            except:
                pass
        
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.status_label.config(text="Bot detenido")
    
    def log_message(self, message):
        """Añade mensaje al log"""
        timestamp = time.strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {message}\n"
        
        self.log_text.insert(tk.END, formatted_message)
        self.log_text.see(tk.END)
        
        # Actualizar UI
        self.root.update_idletasks()
    
    def clear_log(self):
        """Limpia el log"""
        self.log_text.delete(1.0, tk.END)
        self.status_label.config(text="Log limpiado")

def main():
    """Función principal"""
    root = tk.Tk()
    app = ImageBotGUI(root)
    
    # Centrar ventana
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    root.mainloop()

if __name__ == "__main__":
    main()

