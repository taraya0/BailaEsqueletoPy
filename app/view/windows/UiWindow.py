import glfw
import imgui
from imgui.integrations.glfw import GlfwRenderer
from OpenGL import GL

from view.ui.TransformPanel import TransformPanel
from view.ui.BonePanel import BonePanel
from view.ui.SkinningPanel import SkinningPanel 
from view.ui.ExperimentPanel import ExperimentPanel


class UiWindow:
    """Ventana de control con ImGui usando GLFW"""
    
    def __init__(self, ui_controller):
        self.running = True
        self.window = None
        self.impl = None
        
        # Crear paneles
        self.global_panel = TransformPanel(ui_controller)
        self.bone_panel = BonePanel(ui_controller)
        self.skinning_panel = SkinningPanel(ui_controller)
        self.test_panel = ExperimentPanel(ui_controller)
        
        # Configuración de ventana
        self.window_width = 420
        self.window_height = 620
        self.window_title = "Model Controls"
    
    def run(self):
        """Loop principal de la ventana ImGui"""
        if not self._initialize_glfw():
            return
        
        if not self._create_window():
            glfw.terminate()
            return
        
        self._initialize_imgui()
        self._main_loop()
        self._cleanup()
    
    def _initialize_glfw(self):
        """Inicializa GLFW"""
        if not glfw.init():
            print("No se pudo inicializar GLFW")
            return False
        
        # Configurar hints de ventana
        glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
        glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
        glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
        
        return True
    
    def _create_window(self):
        """Crea la ventana GLFW"""
        self.window = glfw.create_window(
            self.window_width, 
            self.window_height, 
            self.window_title, 
            None, 
            None
        )
        
        if not self.window:
            print("No se pudo crear la ventana GLFW")
            return False
        
        glfw.make_context_current(self.window)
        glfw.swap_interval(1)  # V-Sync
        
        return True
    
    def _initialize_imgui(self):
        """Inicializa ImGui"""
        imgui.create_context()
        self.impl = GlfwRenderer(self.window)
        
        # Configurar estilo
        self._setup_style()
    
    def _setup_style(self):
        """Configura el estilo de ImGui"""
        style = imgui.get_style()
        style.window_rounding = 5.0
        style.frame_rounding = 3.0
        style.window_padding = (10, 10)
    
    def _main_loop(self):
        """Loop principal de rendering"""
        while not glfw.window_should_close(self.window) and self.running:
            glfw.poll_events()
            self.impl.process_inputs()
            
            imgui.new_frame()
            self._render_ui()
            imgui.render()
            
            self._render_frame()
            glfw.swap_buffers(self.window)
    
    def _render_ui(self):
        """Renderiza toda la interfaz"""
        # Ventana principal que ocupa todo el espacio
        imgui.set_next_window_position(0, 0)
        imgui.set_next_window_size(self.window_width, self.window_height)
        
        flags = (imgui.WINDOW_NO_MOVE | 
                imgui.WINDOW_NO_RESIZE | 
                imgui.WINDOW_NO_COLLAPSE | 
                imgui.WINDOW_NO_TITLE_BAR)
        
        imgui.begin("Controls", flags=flags)

        self.skinning_panel.render()
        
        imgui.spacing()
        imgui.separator()
        imgui.spacing()

        self.test_panel.render() #

        imgui.spacing()
        imgui.separator()
        imgui.spacing()
        
        # Renderizar paneles
        self.global_panel.render()
        
        
        imgui.spacing()
        imgui.separator()
        imgui.spacing()
        
        self.bone_panel.render()
        
        imgui.end()
    
    def _render_frame(self):
        """Renderiza el frame de OpenGL"""
        display_w, display_h = glfw.get_framebuffer_size(self.window)
        GL.glViewport(0, 0, display_w, display_h)
        GL.glClearColor(0.15, 0.15, 0.17, 1.0)
        GL.glClear(GL.GL_COLOR_BUFFER_BIT)
        
        self.impl.render(imgui.get_draw_data())
    
    def _cleanup(self):
        """Limpia recursos"""
        if self.impl:
            self.impl.shutdown()
        glfw.terminate()