# Bot de Imagen para rplace.live - TODO

## Objetivo
Crear un bot que permita subir un link de imagen, analice la imagen según la plantilla de colores proporcionada, y use las teclas correspondientes para dibujar la imagen en rplace.live.

## Funcionalidades Requeridas

### 1. Carga de Imagen desde URL
- [ ] Permitir al usuario introducir un link de imagen
- [ ] Descargar la imagen desde el link
- [ ] Validar que la imagen es accesible
- [ ] Mostrar información de la imagen (dimensiones, formato)

### 2. Análisis de Imagen
- [ ] Redimensionar imagen si es muy grande (límite máximo)
- [ ] Extraer colores únicos de la imagen
- [ ] Calcular colores dominantes
- [ ] Preparar paleta de colores para mapeo

### 3. Mapeo de Colores a Teclas
- [ ] Implementar sistema de distancia de color (RGB)
- [ ] Mapear colores de imagen a teclas disponibles
- [ ] Crear tabla de correspondencias color->tecla
- [ ] Optimizar selección de color más cercano

### 4. Navegación y Dibujo
- [ ] Sistema de navegación pixel por pixel
- [ ] Detección automática de color para cada pixel
- [ ] Selección de tecla correspondiente al color
- [ ] Colocación de pixel con cooldown
- [ ] Manejo de errores y reintentos

### 5. Interfaz de Usuario
- [ ] Menú principal con opciones
- [ ] Entrada de URL de imagen
- [ ] Configuración de posición inicial
- [ ] Configuración de velocidad/cooldown
- [ ] Mostrar progreso en tiempo real

### 6. Configuración y Optimización
- [ ] Configurar teclas de colores disponibles
- [ ] Ajustar cooldown óptimo
- [ ] Sistema de暂停/reanudar
- [ ] Manejo de excepciones

## Información Pendiente

### Paleta de Colores
- [ ] **PENDIENTE**: Obtener mapeo exacto de teclas y colores
- Imagen proporcionada: blob:https://imgur.com/531a022f-cef0-4c68-8bc5-1ea24a760b41
- Necesito saber qué tecla corresponde a cada color

### Configuraciones
- [ ] Tamaño máximo de imagen
- [ ] Posición inicial por defecto
- [ ] Cooldown entre píxeles
- [ ] Patrón de navegación (fila por fila, espiral, etc.)

## Dependencias a Instalar
```bash
pip install Pillow requests numpy
```

## Pasos de Implementación

1. **Instalar dependencias**
2. **Implementar carga de imagen**
3. **Crear sistema de análisis de colores**
4. **Desarrollar mapeo de colores a teclas**
5. **Integrar con el bot existente**
6. **Agregar interfaz de usuario**
7. **Probar y optimizar**

## Estado Actual
- [x] Bot básico funcionando (línea horizontal)
- [ ] Análisis de imagen desde URL
- [ ] Mapeo de colores a teclas
- [ ] Navegación inteligente
- [ ] Interfaz completa

## Próximos Pasos
1. Confirmar paleta de colores y teclas
2. Instalar dependencias
3. Comenzar implementación

