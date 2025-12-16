from models.state.AppState import AppState
from models.state.UiState import UiState
from controllers.ViewController import ViewController

class UiController:
    """
    Controlador que gestiona la comunicación entre la interfaz de usuario y el estado
    de la aplicación. Maneja los cambios de modo de renderizado, algoritmos de skinning
    y las pruebas de rendimiento.
    """
    
    def __init__(self,ui_state : UiState):
        self.ui_state: UiState = ui_state


    def toggle_rendering_mode(self) -> None:
        """
        Solicita alternar entre los modos de renderizado disponibles (GPU/CPU)
        """
        with self.ui_state.lock:
            self.ui_state.change_mode_requested = True
            # Toggle local para mantener UI sincronizada
            self.ui_state.mode = "cpu" if self.ui_state.mode == "gpu" else "gpu"

    def toggle_skinning_algorithm(self) -> None:
        """
        Solicita alternar entre los algoritmos de skinning disponibles (LBS/DQS)
        """
        with self.ui_state.lock:
            self.ui_state.change_skinning_requested = True
            # Toggle local para mantener UI sincronizada
            self.ui_state.skinning = "dqs" if self.ui_state.skinning == "lbs" else "lbs"

    def get_state(self) -> dict:
        """
        Retorna el estado actual del modo de renderizado y algoritmo de skinning desde UiState
        """
        with self.ui_state.lock:
            return {
                "mode": self.ui_state.mode,
                "algorithm": self.ui_state.skinning
            }

    def get_test_state(self) -> bool:
        """
        Retorna si las pruebas de rendimiento están actualmente en ejecución
        """
        with self.ui_state.lock:
            return self.ui_state.test_state

    def start_performance_tests(self) -> None:
        """
        Solicita iniciar la ejecución de las pruebas de rendimiento
        """
        with self.ui_state.lock:
            self.ui_state.start_test_requested = True
            self.ui_state.test_state = True

    def stop_test(self) -> None:
        """
        Solicita detener la ejecución de las pruebas de rendimiento
        """
        with self.ui_state.lock:
            self.ui_state.stop_test_requested = True
            self.ui_state.test_state = False

    def capture_volume(self) -> None:
        """
        Solicita capturar el volumen actual de la malla como referencia
        """
        with self.ui_state.lock:
            self.ui_state.reference_volume_requested = True

    def analyze_volume(self) -> None:
        """
        Solicita analizar y comparar el volumen actual con el de referencia
        """
        with self.ui_state.lock:
            self.ui_state.analyze_volume_requested = True

    def get_reference_volume(self) :
        """
        Solicita el volumen actual con el de referencia actual
        """
        return self.ui_state.reference_volume

