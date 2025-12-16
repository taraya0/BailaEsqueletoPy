from typing import List
from models.gltf.GltfBone import GltfBone

class GltfSkeleton:
    """
    Representa el esqueleto de un modelo GLTF. Contiene la colección de huesos y
    mantiene una referencia al hueso raíz de la jerarquía.
    """
    def __init__(self):
        self.bones: List[GltfBone] = []
        self.root: GltfBone = None

    def get_bones(self) -> List[GltfBone]:
        """
        Retorna la lista completa de huesos del esqueleto
        """
        return self.bones
    
    def get_bone_by_idx(self, index: int) -> GltfBone:
        """
        Obtiene un hueso específico usando su índice en la lista de huesos
        """
        return self.bones[index]
    
    def get_bone_by_id(self, bone_id: int) -> GltfBone:
        """
        Busca y retorna un hueso mediante su identificador único
        """
        for bone in self.bones:
            if bone.id == bone_id:
                return bone
        return None
    
    def get_bone_names(self) -> List[str]:
        """
        Retorna una lista con los nombres de todos los huesos del esqueleto
        """
        return [bone.name for bone in self.bones]

    def reset_to_bind_pose(self) -> None:
        """
        Restaura todos los huesos del esqueleto a su bind pose original
        """
        for bone in self.bones:
            bone.position = bone.bind_position.copy()
            bone.rotation = bone.bind_rotation.copy()
            bone.scale = bone.bind_scale.copy()


    