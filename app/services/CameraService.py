import numpy as np

class CameraService:
    """
    Servicio que gestiona la cámara de la escena. Mantiene la posición, objetivo y
    vector up de la cámara, y calcula las matrices de vista y proyección necesarias
    para el renderizado.
    """
    def __init__(self):
        self.position = np.array([0.0, 1.0, 3.0], dtype=np.float32)
        self.target = np.array([0.0, 0.0, 0.0], dtype=np.float32)
        self.up = np.array([0.0, 1.0, 0.0], dtype=np.float32)

    def get_view_matrix(self) -> np.ndarray:
        """
        Calcula y retorna la matriz de vista basada en la posición actual de la
        cámara, su objetivo y el vector up
        """
        return self.look_at(self.position, self.target, self.up)
    
    def perspective_matrix(self, fov_deg: float, aspect: float, near: float, far: float) -> np.ndarray:
        """
        Calcula y retorna una matriz de proyección en perspectiva usando el campo
        de visión, aspect ratio y planos de recorte cercano y lejano
        """
        f = 1 / np.tan(np.radians(fov_deg) / 2)
        nf = 1 / (near - far)
        return np.array([
            [f / aspect, 0, 0,                         0],
            [0,          f, 0,                         0],
            [0,          0, (far + near) * nf, 2 * far * near * nf],
            [0,          0, -1,                        0]
        ], dtype=np.float32)

    def look_at(self, eye: np.ndarray, target: np.ndarray, up: np.ndarray) -> np.ndarray:
        """
        Construye una matriz de vista look-at que orienta la cámara desde una
        posición hacia un objetivo con un vector up especificado
        """
        f = (target - eye)
        f = f / np.linalg.norm(f)
        u = up / np.linalg.norm(up)
        s = np.cross(f, u)
        s = s / np.linalg.norm(s)
        u = np.cross(s, f)
        M = np.identity(4, dtype=np.float32)
        M[0, :3] = s
        M[1, :3] = u
        M[2, :3] = -f
        T = np.identity(4, dtype=np.float32)
        T[:3, 3] = -eye
        return M @ T
