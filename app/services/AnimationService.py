import math
from models.gltf.GltfModel import GltfModel
from models.gltf.GltfSkeleton import GltfSkeleton
from models.gltf.GltfBone import GltfBone
from utils.quaternion_operations import euler_to_quaternion, quat_multiply_xyzw


class AnimationService:
    """
    Controlador para generar animaciones procedurales en el esqueleto.
    Permite animar huesos individuales o múltiples para testing.
    """   
    def __init__(self):
        # Estado de animación
        self.current_frame = 0
        self.animation_active = False
        self.animation_type = None 
        
        # Parámetros de animación
        self.duration_frames = 0
        self.axis = 'y'
        self.angle_degrees = 0.0
        self.target_bone_index = None
    
    def start_single_bone_rotation(self, bone_index: int, axis: str, 
                                   angle_degrees: float, duration_frames: int):
        """
        Inicia animación de rotación para un solo hueso.
        """
        self.animation_type = 'single_bone'
        self.target_bone_index = bone_index
        self.axis = axis
        self.angle_degrees = angle_degrees
        self.duration_frames = duration_frames
        self.current_frame = 0
        self.animation_active = True
    
    def start_all_bones_rotation(self, axis: str = 'y', angle_degrees: float = 45.0,
                                duration_frames: int = 180):
        """
        Inicia animación de rotación para TODOS los huesos.
        """
        self.animation_type = 'all_bones'
        self.axis = axis
        self.angle_degrees = angle_degrees
        self.duration_frames = duration_frames
        self.current_frame = 0
        self.animation_active = True
    
    def update(self, model : GltfModel) -> bool:
        """
        Actualiza la animación al siguiente frame.
        """
        if not self.animation_active:
            return False
        
        # Ejecutar tipo de animación correspondiente
        if self.animation_type == 'single_bone':
            self.animate_single_bone(model)
        elif self.animation_type == 'all_bones':
            self.animate_all_bones(model)
        
        # Avanzar frame
        self.current_frame += 1
        
        # Verificar si terminó
        if self.current_frame >= self.duration_frames:
            self.stop(model)
            return False
        
        return True
    
    def animate_single_bone(self, model : GltfModel):
        """Anima un solo hueso (método interno)."""
        t = self.current_frame / self.duration_frames
        angle = self.angle_degrees * math.sin(2 * math.pi * t)
        
        # Crear rotación según eje
        rotation = self._get_rotation_vector(angle)
        
        # Aplicar transformación
        bone : GltfBone = model.skeleton.bones[self.target_bone_index]
        quat = euler_to_quaternion(
            math.radians(rotation[0]),
            math.radians(rotation[1]),
            math.radians(rotation[2])
        )
        
        final_quat = quat_multiply_xyzw(bone.bind_rotation, quat)
        bone.set_transformations(rotation=final_quat, position=bone.bind_position.copy())
    
    def animate_all_bones(self,model : GltfModel):
        """Anima todos los huesos"""
        t = self.current_frame / self.duration_frames
        skeleton = model.skeleton
        num_bones = len(skeleton.bones)
        
        for i, bone in enumerate(skeleton.bones):
            # Desfase de fase para cada hueso
            phase = (2 * math.pi * i / num_bones)
            angle = self.angle_degrees * math.sin(2 * math.pi * t + phase)
            
            # Crear rotación según eje
            rotation = self._get_rotation_vector(angle)
            
            quat = euler_to_quaternion(
                math.radians(rotation[0]),
                math.radians(rotation[1]),
                math.radians(rotation[2])
            )
            
            final_quat = quat_multiply_xyzw(bone.bind_rotation, quat)
            bone.set_transformations(rotation=final_quat, position=bone.bind_position.copy())
    
    def _get_rotation_vector(self, angle: float) -> list:
        """
        Convierte ángulo y eje en vector de rotación [x, y, z].
        """
        if self.axis == 'x':
            return [angle, 0, 0]
        elif self.axis == 'y':
            return [0, angle, 0]
        else:  # 'z'
            return [0, 0, angle]
    
    def stop(self, model : GltfModel):
        """Detiene la animación y resetea al bind pose."""
        self.animation_active = False
        model.skeleton.reset_to_bind_pose()
        self.current_frame = 0
        self.animation_type = None
    
    def is_active(self) -> bool:
        """Retorna si hay una animación activa."""
        return self.animation_active
    
    def get_progress(self) -> float:
        """Retorna progreso de la animación (0.0 a 1.0)."""
        if self.duration_frames == 0:
            return 1.0
        return self.current_frame / self.duration_frames
    
    def get_current_animation_type(self) -> str:
        """Retorna el tipo de animación activa o None."""
        return self.animation_type