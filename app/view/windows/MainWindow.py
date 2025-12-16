import pyglet
from render.gpu_renderer import GpuRenderer
from render.cpu_renderer import CpuRenderer
from OpenGL import GL

class MainWindow:
    """Ventana principal de Pyglet adaptada para usar ImGui"""
    
    def __init__(self, model_path, view_controller):
        self.model_path = model_path
        self.view_controller = view_controller
        self.cpu_renderer = CpuRenderer()
        self.gpu_renderer = GpuRenderer()
        
        # Crear ventana y contexto OpenGL
        config = pyglet.gl.Config(depth_size=24, sample_buffers=1, samples=4)
        self.window = pyglet.window.Window(
            config=config,
            width=1280, height=720,
            caption=f'glTF Viewer - {model_path}',
            resizable=True
        )
        
        GL.glEnable(GL.GL_DEPTH_TEST)
        GL.glEnable(GL.GL_CULL_FACE)
        GL.glClearColor(0.2, 0.2, 0.25, 1.0)
        
                 
        # Registrar eventos
        self.window.event(self.on_draw)
        self.window.event(self.on_resize)
        
        pyglet.clock.schedule_interval(self.update, 1/60.0)

    def setup_renderers(self, model, v_gpu_lbs: str, v_gpu_dqs: str, v_cpu_lbs: str, v_cpu_dqs: str, f_shader: str) -> None:
        """
        Inicializa los renderizadores GPU y CPU con sus respectivos shaders para
        ambos métodos de skinning
        """
        self.gpu_renderer.initializer(v_gpu_lbs, v_gpu_dqs, f_shader, model)
        self.cpu_renderer.initializer(v_cpu_lbs, v_cpu_dqs, f_shader, model)
    
    def on_draw(self):
        """Renderiza la escena"""
        self.view_controller.draw_scene(self.gpu_renderer, self.cpu_renderer, self.window.width, self.window.height)
    
    def on_resize(self, width, height):
        """Maneja redimensionamiento de ventana"""
        GL.glViewport(0, 0, width, height)
    
    def update(self, dt):
        """Actualiza la escena y maneja cambios de UI"""
        self.view_controller.update(dt)
           
    def run(self):
        """Inicia el loop de pyglet"""
        pyglet.app.run()
