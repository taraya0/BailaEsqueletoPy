from models.state.UiState import UiState
from models.state.AppState import AppState

from services.TransformService import TransformService
from services.CameraService import CameraService
from services.SkinningService import SkinningService
from services.PerformanceService import PerformanceService

from controllers.TestController import TestController
from controllers.MetricController import MetricController


class ViewController:
    """
    Orquesta el flujo principal de la ventana principal. Inicializa servicios y controladores,
    coordinando actualización y renderizado.
    """ 
    def __init__(self, app_state, ui_state):
        # States
        self.app_state : AppState = app_state
        self.ui_state: UiState = ui_state
        
        # Services
        self.camera_service: CameraService = CameraService()
        self.performance_service: PerformanceService = PerformanceService()
        self.skinning_service: SkinningService = SkinningService()
        self.transform_service: TransformService = TransformService()

        # Controllers
        self.test_controller: TestController = TestController(self.performance_service)  
        self.metric_controller: MetricController = MetricController(self.skinning_service) 

    
    # INTERACCIÓN EXTERNA (con UiController)
    
    def analyze_volume_preservation(self) -> dict:
        """Compara LBS vs DQS en pose actual"""
        return self.metric_controller.compare_algorithms()
    
    def process_ui_requests(self) -> None:
        """
        Procesa todas las solicitudes pendientes del UiState
        """
        # Inicio de tests
        if self.ui_state.check_and_clear_start_test():
            self.app_state.set_test_state(True)
            self.test_controller.start_tests()
        
        # Detención de tests
        if self.ui_state.check_and_clear_stop_test():
            self.app_state.set_test_state(False)
            self.test_controller.stop(self.app_state.model)

        # Cambio de modo de renderizado
        if self.ui_state.check_and_clear_mode_change():
            self.app_state.change_mode()
        
        # Cambio de algoritmo de skinning
        if self.ui_state.check_and_clear_skinning_change():
            self.app_state.change_skinning()

        # Cambio en la transformacion de un hueso
        if self.ui_state.check_and_clear_bone_changed():
            bone_idx, translation, rotation = self.ui_state.get_bone_transform()
            self.transform_service.apply_bone_transform(self.app_state.model, bone_idx, translation, rotation)

        # Reset de hueso
        if self.ui_state.check_and_clear_bone_reset():
            bone_idx, _, _ = self.ui_state.get_bone_transform()
            self.transform_service.reset_bone(self.app_state.model, bone_idx)
            self.ui_state.reset_bone_ui_values()
        
        # Captura de volumen de referencia
        if self.ui_state.check_and_clear_reference_volume():
            volume = self.metric_controller.capture_reference_volume(self.app_state.model)
            self.ui_state.reference_volume = volume
        
        # Análisis de volumen
        if self.ui_state.check_and_clear_analyze_volume():
            self.metric_controller.compare_algorithms(self.app_state.model)

    # CICLO DE LA APLICACION
    def update(self, dt: float) -> None:
        """
        Actualiza lógica del viewer
        """
        # Primero se revisan cambios en la interfaz
        self.process_ui_requests()
        
        # Si los test estan activados, se ejecuta animacion en el modo correspondiente
        if self.test_controller.test_running:
            test_mode = self.test_controller.current_mode
            test_skinning = self.test_controller.current_skinning

            if  test_mode != self.app_state.current_mode():
                self.app_state.set_mode(test_mode)
            
            if test_skinning != self.app_state.current_skinning():
                self.app_state.set_skinning(test_skinning)

            self.test_controller.update(self.app_state.model)

        else:
            self.app_state.set_test_state(False)
    
    def draw_scene(self, gpu_renderer, cpu_renderer, window_width, window_height) -> None:
        """
        Renderiza la escena con el modo y algoritmo actual
        """
        # Inicio de métricas
        if self.app_state.metrics_enabled():
            self.performance_service.start_frame()
            self.performance_service.set_mode(
                self.app_state.current_mode(),
                self.app_state.current_skinning()
            )
        
        # Calcular matrices de uniforms
        view_matrix = self.camera_service.get_view_matrix()
        proj_matrix = self.camera_service.perspective_matrix(60.0, window_width/window_height, 0.1, 100.0)
        scale, translation, rotation = self.ui_state.get_global_transform()
        model_matrix = self.transform_service.get_model_matrix(scale, translation, rotation)

        # Renderizar según modo
        if self.app_state.current_mode() == "cpu":
            self.render_cpu(cpu_renderer, model_matrix, view_matrix, proj_matrix)
        else:
            self.render_gpu(gpu_renderer, model_matrix, view_matrix, proj_matrix)
    
    def render_gpu(self, render, model_matrix, view_matrix, proj_matrix) -> None:
        """Renderizado GPU (skinning en shader)"""
        self.performance_service.start_skinning()
        bone_data = self.skinning_service.get_gpu_transformations(self.app_state.model, self.app_state.current_skinning())  
        skinning = self.app_state.current_skinning()

        render.draw_scene(
            model_matrix,
            bone_data,
            view_matrix,
            proj_matrix,
            skinning
        )
        self.performance_service.end_skinning()
    
    def render_cpu(self,render, model_matrix, view_matrix, proj_matrix) -> None:
        """Renderizado CPU"""
        self.performance_service.start_skinning()
        skinned_data = self.skinning_service.get_cpu_vertices(self.app_state.model, self.app_state.current_skinning())
        self.performance_service.end_skinning()        
        skinning = self.app_state.current_skinning()
        render.draw_scene(
            skinned_data,
            model_matrix,
            view_matrix,
            proj_matrix,
            skinning
        )
