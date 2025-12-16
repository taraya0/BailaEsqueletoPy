import threading
from typing import List

class UiState:
    """
    Estado compartido entre la ventana principal y la UI de ImGui. Maneja de forma
    segura los cambios entre diferentes threads de la aplicación.
    """
    def __init__(self):
        self.lock = threading.Lock()

        # Estados (coordinados con Appstate)
        self.skinning = "lbs"
        self.mode = "gpu"
        self.test_state = False
        self.reference_volume = 0.0
        
        # Transformación global
        self.global_scale: float = 1.0
        self.global_translation: List[float] = [0.0, 0.0, 0.0]
        self.global_rotation: List[float] = [0.0, 0.0, 0.0]
        
        # Transformación de hueso
        self.bone_names: List[str] = []
        self.selected_bone_index: int = 0
        self.bone_translation: List[float] = [0.0, 0.0, 0.0]
        self.bone_rotation: List[float] = [0.0, 0.0, 0.0]
        
        # Flags de cambio transformaciones
        self.global_transform_changed: bool = False
        self.bone_transform_changed: bool = False
        self.bone_reset_requested: bool = False

        # Flags de cambio skinning panel
        self.change_skinning_requested: bool = False
        self.change_mode_requested: bool = False

        # Flags de cambio skinning panel
        self.start_test_requested: bool = False
        self.stop_test_requested: bool = False
        self.reference_volume_requested: bool = False
        self.analyze_volume_requested : bool = False

    
    def set_bone_names(self, names: List[str]) -> None:
        """
        Establece la lista de nombres de huesos disponibles y reinicia la selección
        """
        with self.lock:
            self.bone_names = names
            self.selected_bone_index = 0
    
    def get_global_transform(self) -> tuple:
        """
        Lee la transformación global de forma thread-safe
        """
        with self.lock:
            return (
                self.global_scale,
                self.global_translation.copy(),
                self.global_rotation.copy()
            )
    
    def get_bone_transform(self) -> tuple:
        """
        Lee la transformación del hueso seleccionado de forma thread-safe
        """
        with self.lock:
            return (
                self.selected_bone_index,
                self.bone_translation.copy(),
                self.bone_rotation.copy()
            )
    
    def check_and_clear_global_changed(self) -> bool:
        """
        Verifica si la transformación global ha cambiado y limpia el flag
        """
        with self.lock:
            changed = self.global_transform_changed
            self.global_transform_changed = False
            return changed
    
    def check_and_clear_bone_changed(self) -> bool:
        """
        Verifica si la transformación del hueso ha cambiado y limpia el flag
        """
        with self.lock:
            changed = self.bone_transform_changed
            self.bone_transform_changed = False
            return changed
    
    def check_and_clear_bone_reset(self) -> bool:
        """
        Verifica si se solicitó un reset del hueso y limpia el flag
        """
        with self.lock:
            reset = self.bone_reset_requested
            self.bone_reset_requested = False
            return reset
    
    def reset_bone_ui_values(self) -> None:
        """
        Reinicia los valores de transformación del hueso en la interfaz a sus
        valores por defecto
        """
        with self.lock:
            self.bone_translation = [0.0, 0.0, 0.0]
            self.bone_rotation = [0.0, 0.0, 0.0]

#
    def check_and_clear_mode_change(self) -> bool:
        """
        Verifica si se solicitó cambio de modo y limpia el flag
        """
        with self.lock:
            requested = self.change_mode_requested
            self.change_mode_requested = False
            return requested

    def check_and_clear_skinning_change(self) -> bool:
        """
        Verifica si se solicitó cambio de skinning y limpia el flag
        """
        with self.lock:
            requested = self.change_skinning_requested
            self.change_skinning_requested = False
            return requested

    def check_and_clear_start_test(self) -> bool:
        """
        Verifica si se solicitó iniciar tests y limpia el flag
        """
        with self.lock:
            requested = self.start_test_requested
            self.start_test_requested = False
            return requested

    def check_and_clear_stop_test(self) -> bool:
        """
        Verifica si se solicitó detener tests y limpia el flag
        """
        with self.lock:
            requested = self.stop_test_requested
            self.stop_test_requested = False
            return requested

    def check_and_clear_reference_volume(self) -> bool:
        """
        Verifica si se solicitó capturar volumen de referencia y limpia el flag
        """
        with self.lock:
            requested = self.reference_volume_requested
            self.reference_volume_requested = False
            return requested

    def check_and_clear_analyze_volume(self) -> bool:
        """
        Verifica si se solicitó analizar volumen y limpia el flag
        """
        with self.lock:
            requested = self.analyze_volume_requested
            self.analyze_volume_requested = False
            return requested

    def get_mode(self) -> str:
        """
        Obtiene el modo actual de forma thread-safe
        """
        with self.lock:
            return self.mode

    def get_skinning(self) -> str:
        """
        Obtiene el algoritmo de skinning actual de forma thread-safe
        """
        with self.lock:
            return self.skinning
