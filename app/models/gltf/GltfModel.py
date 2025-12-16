from typing import List
from models.gltf.GltfMesh import GltfMesh
from models.gltf.GltfSkeleton import GltfSkeleton
from models.gltf.GltfBone import GltfBone

class GltfModel:
    """
    Representa un modelo GLTF con esqueleto completo. Contiene una o más mallas (submeshes) y un
    esqueleto con su jerarquía de huesos para animación.
    """
    def __init__(self, name: str, submeshes: List[GltfMesh], skeleton: GltfSkeleton):
        self.name: str = name
        self.submeshes: List[GltfMesh] = submeshes
        self.skeleton: GltfSkeleton = skeleton
    
    def get_skeleton(self) -> GltfSkeleton:
        """
        Retorna el esqueleto del modelo
        """
        return self.skeleton
    
    def get_submeshes(self) -> List[GltfMesh]:
        """
        Retorna la lista de todas las mallas que componen el modelo
        """
        return self.submeshes
    
    def get_bones_names(self) -> List[str]:
        """
        Retorna los nombres de todos los huesos del esqueleto
        """
        return self.skeleton.get_bone_names()
    
    def set_bone_transform_by_idx(self, index: int) -> GltfBone:
        """
        Obtiene un hueso del esqueleto mediante su índice
        """
        return self.skeleton.get_bone_by_idx(index)