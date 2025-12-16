from typing import List

class GltfMesh:
    """Representa una malla perteneciente a un modelo GLTF"""
    def __init__(self, vertices, indices, bone_indices, bone_weights):
        self.vertices : List[float] = vertices
        self.indices : List[int] = indices  
        self.bone_indices : List[int] = bone_indices
        self.bone_weights : List[float] = bone_weights