import numpy as np
import numpy.typing as npt
import trimesh
from models.gltf.GltfModel import GltfModel
from models.gltf.GltfMesh import GltfMesh

class MetricService:

    def get_mesh_volume(self, vertices: npt.NDArray[np.float32], 
                           indices: npt.NDArray[np.uint32]) -> float:
        """
        Calcula el volumen de una malla triangular cerrada usando trimesh.
        """
        # Formatear correctamente
        vertices = vertices.reshape(-1, 3)
        indices = indices.reshape(-1, 3)        
        # Crear malla trimesh y calcular volumen
        mesh = trimesh.Trimesh(vertices=vertices, faces=indices, process=False)
        
        return abs(mesh.volume)

    def get_model_volume(self, skinned_data: dict, model : GltfModel) -> dict:
        """
        Calcula el volumen para cada submesh skinned.
        """
        total_volume = 0.0
        for idx, skinned_vertices in skinned_data.items():
            submesh : GltfMesh = model.submeshes[idx]
            volume = self.get_mesh_volume(
                vertices=skinned_vertices,
                indices=submesh.indices
            )
            total_volume += volume
        
        return total_volume

    def get_volume_preservation(self,volume_original: float, 
                                   volume_deformed: float) -> dict:
        """
        Calcula porcentaje de preservacion de volumen
        """
        if volume_original == 0:
            return {
                'original': volume_original,
                'deformed': volume_deformed,
                'percentage_change': 100,
            }
        difference = volume_deformed - volume_original
        percentage_change = (difference / volume_original) * 100
        return {
            'deformed': volume_deformed,
            'percentage_change': percentage_change,
        }

