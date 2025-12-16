
class AppState:
    """
    Estado central de la aplicación. Mantiene el modelo cargado, los renderizadores,
    las configuraciones de skinning y modo de cómputo, y el estado de las pruebas
    de rendimiento.
    """
    def __init__(self):
        # Modelo del viewer
        self.model = None
        self.model_name = None

        # Estados
        self.skinning_method = "lbs"
        self.computation_method = "gpu"
        self.test_running = False
        self.current_test = 0
        self.reference_volume = 0
        self.metrics = True
        self.global_transform = None



    def current_mode(self) -> str:
        """
        Retorna el modo de cómputo actual (gpu o cpu)
        """
        return self.computation_method
    
    def current_skinning(self) -> str:
        """
        Retorna el método de skinning actual (lbs o dqs)
        """
        return self.skinning_method
    
    def get_test_state(self) -> bool:
        """
        Retorna si las pruebas de rendimiento están actualmente ejecutándose
        """
        return self.test_running
    
    def set_test_state(self, new_state: bool) -> None:
        """
        Establece el estado de ejecución de las pruebas de rendimiento
        """
        if new_state:
            self.test_running = True
        else:
            self.test_running = False

    def reset_current_test(self) -> None:
        """
        Reinicia el índice de la prueba actual a cero
        """
        self.current_test = 0

    def get_current_test(self) -> int:
        """
        Retorna el índice de la prueba actual en ejecución
        """
        return self.current_test

    def next_test(self) -> None:
        """
        Avanza al siguiente índice de prueba
        """
        self.current_test += 1

    def set_current_test(self, test_index: int) -> None:
        """
        Establece manualmente el índice de la prueba actual
        """
        self.current_test = test_index
    
    def metrics_enabled(self) -> bool:
        """
        Retorna si la visualización de métricas está habilitada
        """
        return self.metrics
    
    def set_skinning(self, skinning: str) -> None:
        """
        Establece el método de skinning y actualiza ambos renderizadores con la
        nueva configuración
        """
        if skinning == "dqs":
            self.skinning_method = skinning
        else:
            self.skinning_method = "lbs"


    def set_mode(self, mode: str) -> None:
        """
        Establece el modo de cómputo (gpu o cpu)
        """
        self.computation_method = mode  
    
    def change_skinning(self) -> None:
        """
        Alterna entre los métodos de skinning disponibles y actualiza ambos
        renderizadores
        """
        if self.skinning_method == "lbs":
            self.skinning_method = "dqs"

        else:
            self.skinning_method = "lbs"
  
    def change_mode(self) -> None:
        """
        Alterna entre los modos de cómputo disponibles (GPU y CPU)
        """
        if self.computation_method == "gpu":
            self.computation_method = "cpu"
        else:
            self.computation_method = "gpu"
        