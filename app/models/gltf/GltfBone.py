from typing import List
import numpy as np
import numpy.typing as npt

class GltfBone:
    """
    Representa un hueso del esqueleto de un modelo GLTF. Almacena las transformaciones
    locales actuales y de bind pose, la jerarquía padre-hijo y la matriz inverse bind
    para el cálculo de skinning.
    """
    def __init__(self):
        self.name: str = None
        self.id: int = None
        self.node_index: int = None
        self.parent: GltfBone = None
        self.children: List[GltfBone] = None
        self.position: npt.NDArray[np.float32] = None 
        self.rotation: npt.NDArray[np.float32] = None 
        self.scale: npt.NDArray[np.float32] = None 
        self.bind_position: npt.NDArray[np.float32] = None
        self.bind_rotation: npt.NDArray[np.float32] = None
        self.bind_scale: npt.NDArray[np.float32] = None
        self.inverse_bind_matrix: npt.NDArray[np.float32] = None

    def set_transformations(self, rotation=None, position=None, scale=None) -> None:
        """
        Actualiza las transformaciones locales del hueso con los valores proporcionados
        """
        if rotation is not None:
            self.rotation = np.array(rotation, dtype=np.float32)
        if position is not None:
            self.position = np.array(position, dtype=np.float32)
        if scale is not None:
            self.scale = np.array(scale, dtype=np.float32)

    def reset(self) -> None:
        """
        Restaura las transformaciones del hueso a su bind pose original
        """
        self.rotation = self.bind_rotation.copy()
        self.position = self.bind_position.copy()
        self.scale = self.bind_scale.copy()