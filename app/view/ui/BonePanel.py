import imgui
from typing import List

class BonePanel:
    """Panel para controlar transformaciones de huesos individuales"""
    
    def __init__(self, ui_controller):
        self.ui_controller = ui_controller
        
        # Estado local del panel
        self.selected_bone : int = 0
        self.translation : List[float] = [0.0, 0.0, 0.0]
        self.rotation : List[float] = [0.0, 0.0, 0.0]
        
        # Configuración de inputs
        self.translation_step : int = 0.1
        self.translation_step_fast : int = 1.0
        self.rotation_min : float = -180.0
        self.rotation_max : float = 180.0
    
    def render(self) -> None:
        """Renderiza el panel de transformación de huesos"""
        if imgui.collapsing_header("Bone Transform", imgui.TREE_NODE_DEFAULT_OPEN)[0]:
            imgui.push_item_width(280)
            
            # Obtener lista de huesos
            with self.ui_controller.ui_state.lock:
                bone_names = self.ui_controller.ui_state.bone_names
            
            if bone_names:
                self._render_bone_selector(bone_names)
                imgui.spacing()
                self._render_translation()
                imgui.spacing()
                self._render_rotation()
                
                imgui.pop_item_width()
                imgui.spacing()
                
                self._render_reset_button()
            else:
                imgui.text("No bones")
                imgui.pop_item_width()
    
    def _render_bone_selector(self, bone_names) -> None:
        """Renderiza el selector de huesos"""
        changed, new_index = imgui.combo(
            "Bone##selector",
            self.selected_bone,
            bone_names
        )
        
        if changed:
            self.selected_bone = new_index
            # Al cambiar de hueso, resetear valores locales
            self.translation = [0.0, 0.0, 0.0]
            self.rotation = [0.0, 0.0, 0.0]
            self._notify_change()
    
    def _render_translation(self) -> None:
        """Renderiza los controles de traslación"""
        imgui.text("Translation")
        imgui.indent(10)
        
        changed_x, new_tx = imgui.input_float(
            "X##bt", 
            self.translation[0], 
            self.translation_step, 
            self.translation_step_fast, 
            "%.2f"
        )
        changed_y, new_ty = imgui.input_float(
            "Y##bt", 
            self.translation[1], 
            self.translation_step, 
            self.translation_step_fast, 
            "%.2f"
        )
        changed_z, new_tz = imgui.input_float(
            "Z##bt", 
            self.translation[2], 
            self.translation_step, 
            self.translation_step_fast, 
            "%.2f"
        )
        
        if changed_x or changed_y or changed_z:
            self.translation = [
                new_tx if changed_x else self.translation[0],
                new_ty if changed_y else self.translation[1],
                new_tz if changed_z else self.translation[2]
            ]
            self._notify_change()
        
        imgui.unindent(10)
    
    def _render_rotation(self) -> None:
        """Renderiza los controles de rotación"""
        imgui.text("Rotation (degrees)")
        imgui.indent(10)
        
        changed_rx, new_rx = imgui.slider_float(
            "X##br", 
            self.rotation[0], 
            self.rotation_min, 
            self.rotation_max, 
            "%.1f"
        )
        changed_ry, new_ry = imgui.slider_float(
            "Y##br", 
            self.rotation[1], 
            self.rotation_min, 
            self.rotation_max, 
            "%.1f"
        )
        changed_rz, new_rz = imgui.slider_float(
            "Z##br", 
            self.rotation[2], 
            self.rotation_min, 
            self.rotation_max, 
            "%.1f"
        )
        
        if changed_rx or changed_ry or changed_rz:
            self.rotation = [
                new_rx if changed_rx else self.rotation[0],
                new_ry if changed_ry else self.rotation[1],
                new_rz if changed_rz else self.rotation[2]
            ]
            self._notify_change()
        
        imgui.unindent(10)
    
    def _render_reset_button(self) -> None:
        """Renderiza el botón de reset"""
        if imgui.button("Reset Bone", width=400):
            self.translation = [0.0, 0.0, 0.0]
            self.rotation = [0.0, 0.0, 0.0]
            with self.ui_controller.ui_state.lock:
                self.ui_controller.ui_state.bone_reset_requested = True
    
    def _notify_change(self) -> None:
        """Notifica cambios al estado compartido"""
        with self.ui_controller.ui_state.lock:
            self.ui_controller.ui_state.selected_bone_index = self.selected_bone
            self.ui_controller.ui_state.bone_translation = self.translation.copy()
            self.ui_controller.ui_state.bone_rotation = self.rotation.copy()
            self.ui_controller.ui_state.bone_transform_changed = True