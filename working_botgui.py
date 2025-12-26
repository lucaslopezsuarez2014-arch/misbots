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

# Configurar pyautogui
pyautogui.FAILSAFE = False

class WorkingBotGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Bot Simple para rplace.live")
        self.root.geometry("800x600")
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
            'q': (128, 0, 128),    # Purpura
            'w': (165, 42, 42),    # Marron
            'e': (192, 192, 192),  # Plata
            'r': (255, 215, 0),    # Dorado
            't': (255, 20, 147),   # Rosa
            'y': (70, 130, 180),   # Azul acero
            'u': (34, 139, 34),    # Verde bosque
            'i': (255, 69, 0),     # Rojo-naranja
            'o': (199, 21, 133),   # Violeta medio
            'p': (46, 139, 87),    # Verde mar
        }
        
        self.image_data = None
        self.color_mapping = {}
        self.is_running = False
        self.current_config = {}
        
        self.setup_ui()
        
    def setup_ui(self):
        """Configura la interfaz de usuario"""
        # Titulo
        title_label = tk.Label(
            self.root, 
            text="Bot Simple para rplace.live",
            font=('Arial', 20, 'bold'),
            bg='#2b2b2b',
            fg='#ffffff'
        )
        title_label.pack(pady=10)
        
        # Frame principal
        main_frame = tk.Frame(self.root, bg='#2b2b2b')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Seccion de imagen
        self.create_image_section(main_frame)
        
        # Seccion de configuracion
        self.create_config_section(main_frame)
        
        # Seccion de progreso
        self.create_progress_section(main_frame)
        
        # Botones
        self.create_buttons_section(main_frame)
        
    def create_image_section(self, parent):
        """Crea la seccion de configuracion de imagen"""
        image_frame = tk.LabelFrame(parent, text="Configuracion de Imagen", 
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
        
        tk.Button(url_frame, text="Abrir", command=self.load_image_from_file,
                 bg='#4a4a4a', fg='white', width=10).pack(side=tk.RIGHT)
        
        # Preview de imagen
        self.preview_frame = tk.Frame(image_frame, bg='#2b2b2b')
        self.preview_frame.pack(pady=10)
        
        self.preview_label = tk.Label(self.preview_frame, text="No hay imagen cargada",
                                     bg='#2b2b2b', fg='#888888')
        self.preview_label.pack()
        
        # Boton de analisis
        tk.Button(image_frame, text="Analizar Imagen", command=self.analyze_image,
                 bg='#4a90e2', fg='white', font=('Arial', 10, 'bold')).pack(pady=10)
        
    def create_config_section(self, parent):
        """Crea la seccion de configuracion"""
        config_frame = tk.LabelFrame(parent, text="Configuracion",
                                    font=('Arial', 12, 'bold'),
                                    bg='#2b2b2b', fg='#ffffff')
        config_frame.pack(fill=tk.X, pady=5)
        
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
        
    def create_progress_section(self, parent):
        """Crea la seccion de progreso"""
        progress_frame = tk.LabelFrame(parent, text="Progreso",
                                      font=('Arial', 12, 'bold'),
                                      bg='#2b2b2b', fg='#ffffff')
        progress_frame.pack(fill=tk.X, pady=5)
        
        # Barra de progreso
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var,
                                          maximum=100, length=400)
        self.progress_bar.pack(pady=5)
        
        # Labels de informacion
        self.status_label = tk.Label(progress_frame, text="Listo para comenzar",
                                    font=('Arial', 10),
                                    bg='#2b2b2b', fg='#888888')
        self.status_label.pack()
        
        # Log de actividad
        log_frame = tk.Frame(progress_frame, bg='#2b2b2b')
        log_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.log_text = tk.Text(log_frame, height=8, font=('Courier', 9),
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
        
        self.start_button = tk.Button(button_frame, text="Iniciar Bot",
                                     command=self.start_bot,
                                     bg='#28a745', fg='white',
                                     font=('Arial', 12, 'bold'),
                                     height=2, width=15)
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        self.stop_button = tk.Button(button_frame, text="Detener Bot",
                                    command=self.stop_bot,
                                    bg='#dc3545', fg='white',
                                    font=('Arial', 12, 'bold'),
                                    height=2, width=15,
                                    state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        self.clear_log_button = tk.Button(button_frame, text="Limpiar Log",
                                         command=self.clear_log,
                                         bg='#6c757d', fg='white',
                                         font=('Arial', 10),
                                         height=2, width=12)
        self.clear_log_button.pack(side=tk.RIGHT, padx=5)
        
    def load_image_from_file(self):
        """Carga imagen desde archivo local"""
        file_path = filedialog.askopenfilename(
            title="Seleccionar imagen",
            filetypes=[
                ("Imagenes", "*.jpg *.jpeg *.png *.gif *.bmp"),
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
                
                data_url = "data:" + mime_type + ";base64," + encoded
                self.url_entry.delete(0, tk.END)
                self.url_entry.insert(0, data_url)
                
                self.log_message("Imagen cargada: " + os.path.basename(file_path))
                
            except Exception as e:
                messagebox.showerror("Error", "Error cargando imagen: " + str(e))
    
    def analyze_image(self):
        """Analiza la imagen desde la URL"""
        image_url = self.url_entry.get().strip()
        
        if not image_url:
            messagebox.showerror("Error", "Por favor ingresa una URL de imagen")
            return
        
        self.log_message("Analizando imagen...")
        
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
            
            self.log_message("Imagen cargada: " + str(image.size[0]) + "x" + str(image.size[1]) + " pixeles")
            self.log_message("Colores unicos encontrados: " + str(len(unique_colors)))
            
            # Guardar imagen para el bot
            self.current_image = Image.open(BytesIO(response.content))
            
        except Exception as e:
            messagebox.showerror("Error", "Error analizando imagen: " + str(e))
            self.log_message("Error: " + str(e))
    
    def download_image(self, image_url):
        """Descarga imagen desde URL"""
        try:
            self.log_message("Descargando imagen...")
            response = requests.get(image_url, timeout=10)
            response.raise_for_status()
            
            image = Image.open(BytesIO(response.content))
            self.log_message("Imagen cargada: " + str(image.size[0]) + "x" + str(image.size[1]) + " pixeles")
            return image
        except Exception as e:
            self.log_message("Error descargando imagen: " + str(e))
            return None
    
    def resize_image(self, image, max_width=50, max_height=50):
        """Redimensiona imagen"""
        width, height = image.size
        
        if width <= max_width and height <= max_height:
            return image
            
        ratio = min(max_width/width, max_height/height)
        new_width = int(width * ratio)
        new_height = int(height * ratio)
        
        self.log_message("Redimensionando: " + str(width) + "x" + str(height) + " -> " + str(new_width) + "x" + str(new_height))
        return image.resize((new_width, new_height), Image.Resampling.LANCZOS)
    
    def analyze_colors(self, image):
        """Analiza colores de la imagen"""
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        pixels = np.array(image)
        height, width, _ = pixels.shape
        flat_pixels = pixels.reshape(-1, 3)
        unique_colors = np.unique(flat_pixels, axis=0)
        
        self.log_message("Analizando " + str(width*height) + " pixeles...")
        self.log_message("Colores unicos: " + str(len(unique_colors)))
        
        return pixels, unique_colors
    
    def find_closest_color(self, target_color, available_colors):
        """Encuentra color mas cercano"""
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
        self.log_message("Creando mapeo de colores...")
        
        for img_color in image_colors:
            img_color_tuple = tuple(img_color)
            closest_color = self.find_closest_color(img_color_tuple, list(self.color_palette.values()))
            
            for key, color in self.color_palette.items():
                if color == closest_color:
                    self.color_mapping[img_color_tuple] = key
                    break
        
        self.log_message("Mapeo creado para " + str(len(self.color_mapping)) + " colores")
    
    def get_pixel_color_key(self, pixel):
        """Obtiene tecla para color de pixel"""
        pixel_tuple = tuple(pixel)
        
        if pixel_tuple in self.color_mapping:
            return self.color_mapping[pixel_tuple]
        
        closest_color = self.find_closest_color(pixel_tuple, list(self.color_palette.values()))
        
        for key, color in self.color_palette.items():
            if color == closest_color:
                return key
        
        return '1'
    
    def open_browser(self):
        """Abre el navegador con instrucciones"""
        self.log_message("Abriendo navegador...")
        webbrowser.open("https://rplace.live")
        self.log_message("rplace.live abierto en tu navegador")
        
        self.log_message("INSTRUCCIONES CRITICAS:")
        self.log_message("1. NO cierres la ventana del navegador")
        self.log_message("2. NO cambies de pestaña durante el bot")
        self.log_message("3. Manten la ventana del navegador visible")
        self.log_message("4. Asegurate de estar en el canvas de rplace.live")
        self.log_message("5. Haz clic en el primer pixel donde quieres empezar")
        
        # Contador de preparacion
        self.log_message("Preparando bot en 10 segundos...")
        for i in range(10, 0, -1):
            self.log_message(str(i) + "...")
            time.sleep(1)
        
        return True
    
    def place_pixel(self, key, cooldown):
        """Coloca un pixel automaticamente"""
        try:
            # Asegurar foco
            pyautogui.click()
            time.sleep(0.1)
            
            # Enviar keystrokes
            pyautogui.write(key, interval=0.01)
            time.sleep(0.05)
            pyautogui.press('enter')
            time.sleep(0.05)
            
            # Log el progreso
            self.log_message("Pixel '" + key + "' colocado automaticamente")
            
            # Esperar cooldown
            for i in range(int(cooldown * 10)):
                if not self.is_running:
                    break
                time.sleep(0.1)
                
        except pyautogui.FailSafeException:
            self.log_message("Fail-safe activado - mueve el mouse del centro")
            time.sleep(2)
        except Exception as e:
            self.log_message("Error: " + str(e))
            time.sleep(1)
    
    def draw_image_thread(self):
        """Hilo principal para dibujar imagen"""
        try:
            # Obtener configuracion
            config = {
                'image_url': self.url_entry.get().strip(),
                'cooldown': float(self.cooldown_var.get())
            }
            
            if not config['image_url']:
                self.log_message("URL de imagen requerida")
                return
            
            # Abrir navegador
            if not self.open_browser():
                return
            
            # Descargar y analizar imagen
            image = self.download_image(config['image_url'])
            if not image:
                return
            
            image = self.resize_image(image)
            pixels, unique_colors = self.analyze_colors(image)
            self.create_color_mapping(unique_colors)
            
            # Comenzar dibujo
            height, width, _ = pixels.shape
            total_pixels = width * height
            pixels_placed = 0
            
            self.log_message("Iniciando dibujo: " + str(width) + "x" + str(height) + " pixeles")
            self.log_message("Cooldown: " + str(config['cooldown']) + "s")
            self.log_message("COMENZANDO AUTOMATIZACION!")
            
            for y in range(height):
                if not self.is_running:
                    break
                    
                for x in range(width):
                    if not self.is_running:
                        break
                    
                    # Obtener color del pixel
                    pixel_color = pixels[y, x]
                    color_key = self.get_pixel_color_key(pixel_color)
                    
                    # Colocar pixel
                    self.place_pixel(color_key, config['cooldown'])
                    pixels_placed += 1
                    
                    # Actualizar progreso
                    progress = (pixels_placed / total_pixels) * 100
                    self.progress_var.set(progress)
                    self.status_label.config(text="Colocando pixel " + str(pixels_placed) + "/" + str(total_pixels) + " (" + str(progress) + "%)")
                    
                    # Log cada 25 pixels
                    if pixels_placed % 25 == 0:
                        self.log_message("Progreso: " + str(pixels_placed) + "/" + str(total_pixels) + " (" + str(progress) + "%) - Ultimo color: " + color_key)
                
                self.log_message("Fila " + str(y+1) + "/" + str(height) + " completada")
            
            if self.is_running:
                self.log_message("Dibujo completado!")
                self.status_label.config(text="Dibujo completado")
            
        except Exception as e:
            self.log_message("Error durante dibujo: " + str(e))
            
        finally:
            self.is_running = False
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
        
        self.log_message("Iniciando bot...")
        
        # Iniciar hilo de dibujo
        self.bot_thread = threading.Thread(target=self.draw_image_thread, daemon=True)
        self.bot_thread.start()
    
    def stop_bot(self):
        """Detiene el bot"""
        self.is_running = False
        self.log_message("Deteniendo bot...")
        
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.status_label.config(text="Bot detenido")
    
    def log_message(self, message):
        """Anade mensaje al log"""
        timestamp = time.strftime("%H:%M:%S")
        formatted_message = "[" + timestamp + "] " + message + "\n"
        
        self.log_text.insert(tk.END, formatted_message)
        self.log_text.see(tk.END)
        
        # Actualizar UI
        self.root.update_idletasks()
    
    def clear_log(self):
        """Limpia el log"""
        self.log_text.delete(1.0, tk.END)
        self.status_label.config(text="Log limpiado")

def main():
    """Funcion principal"""
    root = tk.Tk()
    app = WorkingBotGUI(root)
    
    # Centrar ventana
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(str(width) + "x" + str(height) + "+" + str(x) + "+" + str(y))
    
    root.mainloop()

if __name__ == "__main__":
    main()
