from tkinter import messagebox
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

from models.state.UiState import UiState
from models.state.AppState import AppState

from controllers.ViewController import ViewController
from controllers.UiController import UiController

from view.windows.MainWindow import MainWindow
from view.windows.UiWindow import UiWindow

from services.LoadService import LoadService
import threading

class MainController:
    """
    Controlador principal de la aplicación. Coordina la inicialización de todos los
    componentes, gestiona la carga del modelo y sincroniza las ventanas de renderizado
    y UI en threads separados.
    """
    def __init__(self):

        self.name = None

        self.ui_state = None
        self.app_state = None

        self.ui_controller = None
        self.view_controller = None

        self.main_window = None
        self.ui_window = None

    def start_app(self) -> None:
        """
        Inicia la aplicación completa: crea los estados, carga el modelo, inicializa
        los controladores y ventanas, configura los renderizadores y ejecuta el loop
        principal
        """

        # 1.- Se crea el estado de la aplicacion
        self.ui_state = UiState()
        self.app_state = AppState()

        # 2.- Se carga un modelo
        self.load_model()

        # 3.- Se crean los controllers
        self.main_controller = ViewController(self.app_state, self.ui_state)
        self.ui_controller = UiController(self.ui_state)
        
        
        # 4.- Se crean ventanas 
        self.main_window = MainWindow(self.name, self.main_controller)
        self.ui_window = UiWindow(self.ui_controller)

        # 5.- Se carga geometria, se inicializan buffers y shaders en los renderers
        self.setup_renderers(self.app_state.model)

        # 6.- Se inicializa la ventana de ui en un thread distinto 
        imgui_thread = threading.Thread(
            target= self.run_imgui_thread,
            daemon=True
        )
        imgui_thread.start()

        # 7.- Se inicializa la ventana principal
        self.main_window.run()

    def run_imgui_thread(self) -> None:
        """
        Ejecuta la ventana de UI en un thread separado para no bloquear el
        renderizado principal
        """
        self.ui_window.run()

    def select_gltf_file(self) -> str:
        """
        Abre un diálogo de selección de archivo para elegir un modelo GLTF desde
        el sistema de archivos
        """
        root = tk.Tk()
        root.withdraw()
        root.attributes('-topmost', True)
        
        default_dir = Path(__file__).resolve().parent.parent / "assets"
        if not default_dir.exists():
            default_dir = Path.home()
        
        file_path = filedialog.askopenfilename(
            title="Seleccionar modelo GLTF",
            filetypes=[
                ("glTF files", "*.gltf ")
            ],
            initialdir=str(default_dir)
        )
        
        root.destroy()
        return file_path if file_path else None
    
    def load_model(self) -> None:
        """
        Carga el modelo GLTF seleccionado por el usuario y configura los estados
        de la aplicación con la información del modelo y sus huesos
        """

        # Se selecciona un archivo
        model_path = self.select_gltf_file()   
        self.name = model_path 

        if not model_path:
            print("No se seleccionó ningún archivo")
            return
        if not Path(model_path).exists():
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("Error", f"El archivo no existe:\\n{model_path}")
            root.destroy()
            return
        
        try:
            # Se carga el archivo usando el servicio de carga
            load_service = LoadService()
            self.app_state.model = load_service.load_model(model_path)

            # Se agregan los nombres de huesos en la interfaz
            bone_names = self.app_state.model.get_bones_names()
            self.ui_state.set_bone_names(bone_names)
  

        except Exception as e:
            print(f"Error al cargar modelo: {e}")
            raise

    def setup_renderers(self, model) -> None:
        """
        Carga los shaders desde archivos y configura los renderizadores GPU y CPU
        con los programas de vertex y fragment shaders correspondientes
        """
        base_dir = Path(__file__).resolve().parent.parent
        shaders_dir = base_dir / "render" / "shaders"
        
        # Shaders GPU
        v_shader_gpu_lbs = (shaders_dir / "vertex_shader_lbs.glsl").read_text(encoding="utf-8")
        v_shader_gpu_dqs = (shaders_dir / "vertex_shader_dqs.glsl").read_text(encoding="utf-8")
        
        # Shaders CPU
        v_shader_cpu_lbs = (shaders_dir / "vertex_shader_cpu_lbs.glsl").read_text(encoding="utf-8")
        v_shader_cpu_dqs = (shaders_dir / "vertex_shader_cpu_dqs.glsl").read_text(encoding="utf-8")
        
        # Fragment shader
        f_shader = (shaders_dir / "fragment_shader.glsl").read_text(encoding="utf-8")
        
        self.main_window.setup_renderers( model,
            v_shader_gpu_lbs, v_shader_gpu_dqs,
            v_shader_cpu_lbs, v_shader_cpu_dqs,
            f_shader
        )