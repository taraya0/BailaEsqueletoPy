# views/ui/panels/global_transform_panel.py
import imgui

class TransformPanel:
    """Panel para controlar transformaciones globales del modelo"""
    
    def __init__(self, ui_controller):
        self.ui_controller = ui_controller
        
        # Estado local del panel
        self.scale = 1.0
        self.translation = [0.0, 0.0, 0.0]
        self.rotation = [0.0, 0.0, 0.0]
        
        # Configuración de inputs
        self.scale_step = 0.01
        self.scale_step_fast = 0.1
        self.translation_step = 0.1
        self.translation_step_fast = 1.0
        self.rotation_min = -360.0
        self.rotation_max = 360.0
    
    def render(self):
        """Renderiza el panel de transformación global"""
        if imgui.collapsing_header("Global Transform", imgui.TREE_NODE_DEFAULT_OPEN)[0]:
            imgui.push_item_width(280)
            
            self._render_scale()
            imgui.spacing()
            self._render_translation()
            imgui.spacing()
            self._render_rotation()
            
            imgui.pop_item_width()
            imgui.spacing()
            
            self._render_reset_button()
    
    def _render_scale(self):
        """Renderiza el control de escala"""
        changed, new_scale = imgui.input_float(
            "Scale##global",
            self.scale,
            self.scale_step,
            self.scale_step_fast,
            "%.4f"
        )
        if changed:
            self.scale = max(0.0001, new_scale)
            self._notify_change()
    
    def _render_translation(self):
        """Renderiza los controles de traslación"""
        imgui.text("Translation")
        imgui.indent(10)
        
        changed_x, new_tx = imgui.input_float(
            "X##gt", 
            self.translation[0], 
            self.translation_step, 
            self.translation_step_fast, 
            "%.2f"
        )
        changed_y, new_ty = imgui.input_float(
            "Y##gt", 
            self.translation[1], 
            self.translation_step, 
            self.translation_step_fast, 
            "%.2f"
        )
        changed_z, new_tz = imgui.input_float(
            "Z##gt", 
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
    
    def _render_rotation(self):
        """Renderiza los controles de rotación"""
        imgui.text("Rotation (degrees)")
        imgui.indent(10)
        
        changed_rx, new_rx = imgui.slider_float(
            "X##gr", 
            self.rotation[0], 
            self.rotation_min, 
            self.rotation_max, 
            "%.1f"
        )
        changed_ry, new_ry = imgui.slider_float(
            "Y##gr", 
            self.rotation[1], 
            self.rotation_min, 
            self.rotation_max, 
            "%.1f"
        )
        changed_rz, new_rz = imgui.slider_float(
            "Z##gr", 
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
    
    def _render_reset_button(self):
        """Renderiza el botón de reset"""
        if imgui.button("Reset Global Transform", width=400):
            self.scale = 1.0
            self.translation = [0.0, 0.0, 0.0]
            self.rotation = [0.0, 0.0, 0.0]
            self._notify_change()
    
    def _notify_change(self):
        """Notifica cambios al estado compartido"""
        with self.ui_controller.ui_state.lock:
            self.ui_controller.ui_state.global_scale = self.scale
            self.ui_controller.ui_state.global_translation = self.translation.copy()
            self.ui_controller.ui_state.global_rotation = self.rotation.copy()
            self.ui_controller.ui_state.global_transform_changed = True