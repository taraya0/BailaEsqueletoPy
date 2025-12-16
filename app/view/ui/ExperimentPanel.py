import imgui
from controllers.UiController import UiController

class ExperimentPanel:
    """Panel para la ejecución de experimentos"""
    
    def __init__(self, ui_controller : UiController):
        self.ui_controller : UiController = ui_controller
    
    def render(self) -> None:
        """Renderiza los botones de control de tests."""
        if imgui.collapsing_header("Experiments panel", imgui.TREE_NODE_DEFAULT_OPEN)[0]:
            imgui.text("Performance Tests")
            imgui.spacing()

            # Boton para el test de performancce
            is_running = self.ui_controller.get_test_state()            
            if is_running:
                imgui.push_style_var(imgui.STYLE_ALPHA, 0.5) 
                imgui.button("Running")
                imgui.pop_style_var()
            else:
                if imgui.button("Start Performance Test", width=200):
                    self.ui_controller.start_performance_tests()
            imgui.spacing()
            
            # Botón para Detener Tests
            if is_running:

                if imgui.button("Stop Tests", width=200):
                    self.ui_controller.stop_test()
            else:
                imgui.push_style_var(imgui.STYLE_ALPHA, 0.5) 
                imgui.button("Stop Tests (Idle)")
                imgui.pop_style_var()

            imgui.spacing()
            imgui.separator()
            imgui.spacing()

            # Calculo de metricas
            imgui.text("Metrics")
            #imgui.spacing()
            imgui.text(f'Reference volume:{self.ui_controller.get_reference_volume()}')
            imgui.spacing()
            
            if imgui.button("Capture reference volume"):
                self.ui_controller.capture_volume()
    
            imgui.spacing() 
            if imgui.button("Compare current volume"):
                self.ui_controller.analyze_volume()