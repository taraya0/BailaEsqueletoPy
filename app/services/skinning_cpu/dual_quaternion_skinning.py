import numpy as np
import numpy.typing as npt
from typing import Tuple

# Máximo de huesos que pueden afectar a un solo vértice.
MAX_INFLUENCES = 4 

class DualQuaternionSkinningCPU:
    """
    Implementación de Dual Quaternion Skinning (DQS) en CPU.
    Convención de cuaterniones: [x, y, z, w]
    """

    def _apply_antipodal_correction(self, dq_real: npt.NDArray[np.float32], dq_dual: npt.NDArray[np.float32], reference_real: npt.NDArray[np.float32]) -> Tuple[npt.NDArray[np.float32], npt.NDArray[np.float32]]:
        """
        Asegura que todos los cuaterniones reales (rotaciones) apunten en la misma
        dirección que la referencia para evitar el "gimbal lock" durante la mezcla.
        """
        if np.dot(dq_real, reference_real) < 0.0:
            return -dq_real, -dq_dual
        return dq_real, dq_dual

    def _normalize_dual_quat(self, real: npt.NDArray[np.float32], dual: npt.NDArray[np.float32]) -> Tuple[npt.NDArray[np.float32], npt.NDArray[np.float32]]:
        """
        Normaliza el cuaternión dual blended q = q_real + epsilon * q_dual.
        Solo se normaliza la parte real (q_real).
        """
        length_real = np.linalg.norm(real)
        if length_real > 1e-6: # Evitar división por cero
            return real / length_real, dual / length_real
        return real, dual

    def _transform_position(self, q_real: npt.NDArray[np.float32], q_dual: npt.NDArray[np.float32], pos: npt.NDArray[np.float32]) -> npt.NDArray[np.float32]:
        """
        Aplica la transformación (Rotación + Traslación) del cuaternión dual 'q'
        a la posición 'pos' usando la fórmula de transformación de DQS.
        """

        q_rot_vec = q_real[:3] # Vector de rotación (x, y, z)
        q_rot_w = q_real[3]    # Escalado de rotación (w)

        t_half_rot_vec = q_dual[:3] # Vector de traslación/dual (x, y, z)
        t_half_rot_w = q_dual[3]    # Escalado de traslación/dual (w)
        
        # Termino 1: Rotación sobre la posición (parte del cuaternión real)
        p_rotational_cross_1 = np.cross(q_rot_vec, pos)
        p_rotational_inner = p_rotational_cross_1 + q_rot_w * pos
        p_rotational_term = 2.0 * np.cross(q_rot_vec, p_rotational_inner)

        # Termino 2: Vector de Traslación 't' 
        t_term_a = q_rot_w * t_half_rot_vec
        t_term_b = t_half_rot_w * q_rot_vec
        t_term_c = np.cross(q_rot_vec, t_half_rot_vec)
        
        translation_vec = 2.0 * (t_term_a - t_term_b + t_term_c)
        
        # El punto final transformado es la rotación de 'pos' + la traslación.        
        displacement_vector = p_rotational_term + translation_vec
        return pos + displacement_vector


    
    def apply_skinning(self, 
                       vertices: npt.NDArray[np.float32], 
                       bone_indices: npt.NDArray[np.intc], 
                       bone_weights: npt.NDArray[np.float32], 
                       dual_quaternions: npt.NDArray[np.float32]) -> npt.NDArray[np.float32]:
        """
        Calcula las nuevas posiciones de los vértices usando Dual Quaternion Skinning.
        'dual_quaternions' debe ser un arreglo (N_bones, 8), donde [:, 0:4] es Real y [:, 4:8] es Dual.
        """
        positions = vertices.reshape(-1, 3)
        num_vertices = positions.shape[0]
        skinned_vertices = np.zeros((num_vertices, 3), dtype=np.float32)

        # Usamos el índice de inicio para la claridad, como en el ejemplo LBS.
        for i in range(num_vertices):
            start_idx = i * MAX_INFLUENCES
            
            # Inicializamos los cuaterniones real y dual que serán mezclados (blended)
            blended_real = np.zeros(4, dtype=np.float32)
            blended_dual = np.zeros(4, dtype=np.float32)
            
            # El primer cuaternión real actúa como referencia para la corrección antipodal.
            reference_real = None 


            for j in range(MAX_INFLUENCES):
                bone_influence_idx = start_idx + j
                bone_idx = int(bone_indices[bone_influence_idx])
                weight = bone_weights[bone_influence_idx]

                if weight > 0.0:
                    # Extraer partes Real y Dual del cuaternión del hueso
                    dq_real = dual_quaternions[bone_idx, :4]  
                    dq_dual = dual_quaternions[bone_idx, 4:] 

                    # 1. Corrección Antipodal 
                    if reference_real is None:
                        reference_real = dq_real.copy() 
                    else:
                        dq_real, dq_dual = self._apply_antipodal_correction(dq_real, dq_dual, reference_real)

                    # 2. Suma Ponderada (Mezcla)
                    blended_real += weight * dq_real
                    blended_dual += weight * dq_dual

            # 3. Normalización
            blended_real, blended_dual = self._normalize_dual_quat(blended_real, blended_dual)

            # 4. Transformación del Vértice
            skinned_vertices[i] = self._transform_position(
                blended_real, blended_dual, positions[i]
            )

        return skinned_vertices