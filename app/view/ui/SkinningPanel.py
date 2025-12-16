import imgui
from controllers.UiController import UiController

class SkinningPanel:
    """Panel de control de skinning - ahora con botones UI"""
    
    def __init__(self, ui_controller : UiController):
        self.ui_controller : UiController = ui_controller
        self.algo_options = ["LBS", "DQS"]
        self.mode_options = ["CPU", "GPU"]
    
    def render(self):
        """Renderiza la información de estado y los controles"""
        if imgui.collapsing_header("Skinning control panel", imgui.TREE_NODE_DEFAULT_OPEN)[0]:
            state = self.ui_controller.get_state()
            mode = state.get('mode', 'cpu')
            algo = state.get('algorithm', 'lbs')
            
            # --- Controles de Modo (CPU/GPU) ---
            imgui.text("Mode:")
            imgui.same_line()
            
            # Indicador de estado actual
            if mode == "cpu":
                imgui.push_style_color(imgui.COLOR_TEXT, 0.0, 1.0, 0.0)
                imgui.text("CPU")
                imgui.pop_style_color()
                
                imgui.same_line(spacing=50) 
                if imgui.button("Switch to GPU"):
                    self.ui_controller.toggle_rendering_mode() 
            else:
                imgui.push_style_color(imgui.COLOR_TEXT, 0.0, 1.0, 1.0)
                imgui.text("GPU")
                imgui.pop_style_color()
                
                imgui.same_line(spacing=50)
                if imgui.button("Switch to CPU"):
                    self.ui_controller.toggle_rendering_mode()
                    
            # Controles de Algoritmo (LBS/DQS)
            imgui.text("Algorithm:")
            imgui.same_line()
            
            # Indicador de estado actual
            if algo == "lbs":
                imgui.push_style_color(imgui.COLOR_TEXT, 1.0, 0.8, 0.0)
                imgui.text("LBS")
                imgui.pop_style_color()
                
                imgui.same_line(spacing=50)
                if imgui.button("Switch to DQS"):
                    self.ui_controller.toggle_skinning_algorithm()
            else:
                imgui.push_style_color(imgui.COLOR_TEXT, 1.0, 0.5, 1.0)
                imgui.text("DQS")
                imgui.pop_style_color()
                
                imgui.same_line(spacing=50)
                if imgui.button("Switch to LBS"):
                    self.ui_controller.toggle_skinning_algorithm()

            imgui.spacing()
            imgui.separator()
            imgui.spacing()