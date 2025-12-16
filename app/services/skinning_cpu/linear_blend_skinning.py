import numpy as np
import numpy.typing as npt

MAX_INFLUENCES = 4 

class LinearBlendSkinningCPU:
    """
    Linear Blend Skinning implementado en CPU.
    Replica exactamente la lógica del shader vertex_lbs
    """
    
    def apply_skinning(self, 
                        vertices: npt.NDArray[np.float32], 
                        bone_indices: npt.NDArray[np.intc], 
                        bone_weights: npt.NDArray[np.float32], 
                        skinning_matrices: npt.NDArray[np.float32]) -> npt.NDArray[np.float32]:
            """
            Aplica Linear Blend Skinning (LBS) iterando sobre cada vértice 
            para calcular su nueva posición.
            """
                        
            # Convertir el arreglo plano de (x, y, z) en una matriz de (N_vertices, 3)
            positions_3d = vertices.reshape(-1, 3)
            num_vertices = positions_3d.shape[0]
            # Agregar la componente 'w' = 1.0 (Coordenadas Homogéneas) 
            ones_w = np.ones((num_vertices, 1), dtype=np.float32)
            vertices_homo = np.hstack([positions_3d, ones_w])
            skinned_positions_3d = np.zeros((num_vertices, 3), dtype=np.float32)
            
            for i in range(num_vertices):       

                blended_skin_matrix = np.zeros((4, 4), dtype=np.float32)
                start_idx = i * MAX_INFLUENCES 
                for j in range(MAX_INFLUENCES): 
                    
                    # Obtener la posición del índice y peso actual en los arreglos 
                    bone_influence_idx = start_idx + j
                    # Obtener el índice del hueso y el peso de su influencia
                    bone_idx = int(bone_indices[bone_influence_idx])
                    weight = bone_weights[bone_influence_idx]
                    # Solo procesar influencias con peso > 0.0
                    if weight > 0.0:
                        blended_skin_matrix += weight * skinning_matrices[bone_idx]
                
                current_vertex_homo = vertices_homo[i]                 
                # Aplicar la matriz de skinning combinada al vértice
                skinned_vertex_homo = blended_skin_matrix @ current_vertex_homo # Vector (4,)
                
                # Guardar el Resultado
                skinned_positions_3d[i] = skinned_vertex_homo[:3]
                
            return skinned_positions_3d