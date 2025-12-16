import numpy as np
import numpy.typing as npt
from utils.transformation_matrices import compute_model_matrix
from models.state.UiState import UiState
import utils.quaternion_operations as qo
import math

class TransformService:
    """
    Servicio para aplicar transformaciones al modelo (globales y huesos).
    """
    
    def get_model_matrix(self, scale, translation, rotation) -> npt.NDArray[np.float32]:
        """Calcula y retorna la matriz modelo desde UiState"""
        return compute_model_matrix(scale,np.asarray(rotation, dtype=np.float32),np.asarray(translation, dtype=np.float32))
    

    def apply_bone_transform(self, model, bone_index: int,
                            translation: npt.NDArray[np.float32] | list, 
                            rotation: npt.NDArray[np.float32] | list) -> None:
        """Aplica transformación a un hueso específico"""
        translation = np.asarray(translation, dtype=np.float32)
        rotation = np.asarray(rotation, dtype=np.float32)
        
        skeleton = model.skeleton
        current_bone = skeleton.bones[bone_index]
                
        # Convertir euler a quaternion
        quat = qo.euler_to_quaternion(
            math.radians(rotation[0]),
            math.radians(rotation[1]),
            math.radians(rotation[2])
        )
        
        # Multiplicar con la rotación bind
        final_quat = qo.quat_multiply_xyzw(current_bone.bind_rotation, quat)
        # Calcular posición con offset
        new_position = current_bone.bind_position.copy()
        new_position[0] += translation[0]
        new_position[1] += translation[1]
        new_position[2] += translation[2]
        # Aplicar transformaciones
        current_bone.set_transformations(rotation=final_quat, position=new_position)
    
    def reset_bone(self, model, bone_index: int) -> None:
        """Resetea un hueso a su estado bind"""
        skeleton = model.skeleton
        current_bone = skeleton.get_bone_by_idx(bone_index)
        current_bone.reset()
