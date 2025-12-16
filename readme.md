# BailaEsqueletoPy

BailaEsqueletoPy es una aplicación interactiva para la visualización y comparación de algoritmos de skinning en modelos 3D con animación esquelética.

![Panel Inicial](images/demo/pikachu_waving.png)

# Descripción

Se implementa un visualizador de modelos GLTF con soporte para dos métodos de skinning: Linear Blend Skinning (LBS) y Dual Quaternion Skinning (DQS). La aplicación permite comparar el rendimiento y calidad visual de ambos métodos tanto en CPU como en GPU.

# Características

- Carga de modelos GLTF con esqueletos
- Soporte para Linear Blend Skinning (LBS)
- Soporte para Dual Quaternion Skinning (DQS)
- Renderizado en GPU y CPU
- Interfaz de usuario para manipulación de huesos Y transformaciones globales del modelo
- Métricas de rendimiento para cada algoritmo de skinning
- Análisis de preservación de volumen

# Tecnologías

- Python 3.11
- OpenGL
- Pyglet
- ImGui
- GLFW
- pygltflib
- Trimesh
- NumPy

#  Instalación

```bash
# Clonar el repositorio
git clone https://github.com/taraya0/BailaEsqueletoPy
# Instalar dependencias
pip install -r requirements.txt
```

#  Uso

## Iniciar la aplicación

Dentro del directorio app/

```bash
python main.py
```

1. Selecciona un modelo GLTF desde el diálogo de archivos (partirá en el directorio app/assets por defecto)
2. Se abren dos ventanas: Una donde se visualiza tu modelos 3d y otra con un panel interactivo.
3. Manipula tu modelo con el panel de control.

## Añadir modelos personalizados a la aplicación

Para agregar tus propios modelos al viewer:

1. **Formato requerido**: El modelo debe estar en formato `.gltf` (no `.glb`)
2. **Estructura necesaria**: El modelo debe incluir:
   - Geometría (vértices e índices)
   - Esqueleto con jerarquía de huesos
   - Datos de skinning (JOINTS_0 y WEIGHTS_0)
   - Matrices inverse bind
3. **Organización**:
   ```
   app/assets/
   └─ tu_modelo/
      ├─ modelo.gltf
      └─ modelo.bin
   ```
4. **Carga**: Al ejecutar la aplicación, navega a la carpeta de tu modelo y selecciona el archivo `.gltf`

# Funciones del panel de control

La aplicación cuenta con dos ventanas principales:
- **Ventana de Renderizado**: Muestra el modelo 3D con las transformaciones aplicadas
- **Ventana de Control**: Panel con ImGui que permite manipular el modelo

![Panel Inicial](images/tutorial/Initial_window.png)

## Panel de Skinning

Este panel permite controlar el método de skinning y el modo de renderizado:

- **Método de Skinning**: Alterna entre Linear Blend Skinning (LBS) y Dual Quaternion Skinning (DQS)
- **Modo de Renderizado**: Cambia entre renderizado en GPU y CPU

![Panel de Skinning](images/tutorial/Skinning_Panel.png)


## Panel de Experimentos

Panel dedicado a pruebas de rendimiento y análisis de calidad:

- **Iniciar/Detener Tests**

 Ejecuta pruebas automáticas de rendimiento.



- **Capturar Volumen de Referencia**
Guarda el volumen actual del modelo como baseline
- **Analizar Preservación de Volumen**
 Compara el volumen actual con el de referencia

![Panel de Experimentos](images/tutorial/Experiment_Panel.png)


## Panel de Transformaciones Globales

Controla las transformaciones que afectan al modelo completo:

- **Escala Global**: Agranda o reduce el modelo uniformemente
- **Traslación Global**: Mueve el modelo en el espacio (X, Y, Z)
- **Rotación Global**: Rota el modelo alrededor de los ejes principales

![Panel de Transformaciones Globales](images/tutorial/Transform_Panel.png)

## Panel de Transformaciones de Huesos

Permite manipular huesos individuales del esqueleto:

- **Selector de Hueso**: Lista desplegable con todos los huesos disponibles
- **Traslación Local**: Mueve el hueso en su espacio local
- **Rotación Local**: Rota el hueso (los hijos heredan la transformación)
- **Botón Reset**: Restaura el hueso seleccionado a su bind pose

![Panel de Transformaciones de Huesos](images/tutorial/Bone_Panel.png)


# Estructura del Proyecto

Este proyecto implementa una arquitectura **MVC (Model-View-Controller)** con capa de servicios, separando claramente las responsabilidades:

- **Models**: Representación de datos (modelos GLTF, estado de la aplicación).
- **Views**: Interfaces de usuario (ventanas y paneles ImGui).
- **Controllers**: Lógica de coordinación entre vistas y modelos.
- **Services**: Operaciones específicas (carga, transformaciones, skinning).

## Estructura de directorios y archivos


```
app/
├─ assets/
│  ├─ Model1/                        -> Modelos GLTF de ejemplo
│  ├─ Model2/   
│  └─ ...
│
├─ controllers/
│  ├─ MainController.py              -> Controlador principal, coordina inicialización de la app
│  ├─ MetricController.py            -> Gestiona la captura y análisis de métricas
│  ├─ TestController.py              -> Controla la ejecución de pruebas de rendimiento
│  ├─ UiController.py                -> Maneja comunicación entre UI y estado de la app
│  └─ ViewController.py              -> Coordina actualización de vistas y renderizado
│
├─ models/                 
│  ├─ gltf/
│  │  ├─ GltfBone.py                 -> Representa un hueso del esqueleto
│  │  ├─ GltfMesh.py                 -> Representa una malla con geometría y skinning
│  │  ├─ GltfModel.py                -> Representa un modelo 3D completo
│  │  └─ GltfSkeleton.py             -> Representa el esqueleto con jerarquía de huesos
│  │
│  └─ state/
│     ├─ AppState.py                 -> Estado central de la aplicación
│     └─ UiState.py                  -> Estado compartido thread-safe para la UI
│
├─ render/
│  ├─ gpu_renderer.py                -> Renderizador de pyglet GPU con shaders de skinning
│  ├─ cpu_renderer.py                -> Renderizador de pyglet que delega skinning a CPU
│  └─ shaders/                        
│     ├─ fragment_shader.glsl        -> Fragment shader de la aplicación
│     ├─ vertex_shader_cpu_dqs.glsl  -> Vertex shader MVC para DQS en CPU
│     ├─ vertex_shader_cpu_lbs.glsl  -> Vertex shader MVC para LBS en CPU
│     ├─ vertex_shader_lbs.glsl      -> Vertex shader con skinning LBS en GPU
│     └─ vertex_shader_dqs.glsl      -> Vertex shader con skinning DQS en GPU
│
├─ services/              
│  ├─ skinning_cpu/
│  │  ├─ dual_quaternion_skinning.py -> Implementación de DQS en CPU 
│  │  └─ linear_blend_skinning.py    -> Implementación de LBS en CPU
│  │
│  ├─ AnimationService.py            -> Servicio para reproducción de animaciones
│  ├─ CameraService.py               -> Gestiona cámara y matrices de vista/proyección
│  ├─ LoadService.py                 -> Carga y parseo de archivos GLTF
│  ├─ MetricService.py               -> Cálculo de métricas (volumen)
│  ├─ PerformanceService.py          -> Medición y análisis de rendimiento
│  ├─ SkinningService.py             -> Transformaciones jerárquicas de huesos
│  │                                    y aplicación de skinning para CPU y GPU
│  └─ TransformService.py            -> Construcción de matrices de transformación
│
├─ utils/                          
│  ├─ gltf_parsing.py                -> Funciones auxiliares para leer accessors de GLTF
│  ├─ quaternion_operations.py       -> Operaciones matemáticas para quaternions
│  └─ transformation_matrices.py     -> Construcción y composición de matrices 4x4 de transformación
│ 
├─ view/
│  ├─ ui/
│  │  ├─ BonePanel.py                -> Panel para selección y control de huesos
│  │  ├─ TransformPanel.py           -> Panel para transformaciones globales
│  │  ├─ SkinningPanel.py            -> Panel para cambio de algoritmo y modo de renderizado
│  │  └─ ExperimentPanel.py          -> Panel para pruebas de rendimiento y métricas
│  │
│  └─ windows/
│     ├─ MainWindow.py               -> Ventana principal de renderizado (Pyglet)
│     └─ UiWindow.py                 -> Ventana de controles (ImGui)
│
└─ main.py                           -> Punto de entrada de la aplicación
```

## Diagrama de clases 

![Panel Inicial](images/diagrams/Diagrama_clases.png)

## Flujo de Datos

1. **MainController** inicializa todos los componentes de la aplicación
2. **LoadService** carga el modelo GLTF y construye las estructuras de datos (mallas, esqueleto, huesos)
3. **ViewController** coordina el loop de renderizado principal
4. **SkinningService** calcula las transformaciones jerárquicas de huesos y prepara los datos
5. **Renderer (GPU/CPU)** aplica el método de skinning seleccionado y dibuja la geometría
6. **UiController** sincroniza los cambios realizados en la UI con el estado de la aplicación

# Algoritmos Implementados

## Linear Blend Skinning (LBS)

**Linear Blend Skinning** (también conocido como Skeletal Animation o Vertex Blending) es el método más utilizado en gráficos 3D en tiempo real debido a su simplicidad y eficiencia.

# Dual Quaternion Skinning (DQS)

**Dual Quaternion Skinning** es una alternativa a LBS que resuelve sus principales errores visuales mediante el uso de dual quaternions para representar transformaciones rígidas.
