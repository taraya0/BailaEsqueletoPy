import math
import numpy as np
from scipy.spatial.transform import Rotation

def rotation_matrix_y(angle_rad):
    c, s = math.cos(angle_rad), math.sin(angle_rad)
    return np.array([
        [ c, 0, s, 0],
        [ 0, 1, 0, 0],
        [-s, 0, c, 0],
        [ 0, 0, 0, 1]
    ], dtype=np.float32)

def rotation_matrix_x(angle_rad):
    c, s = np.cos(angle_rad), np.sin(angle_rad)
    return np.array([
        [1,  0,  0, 0],
        [0,  c, -s, 0],
        [0,  s,  c, 0],
        [0,  0,  0, 1]
    ], dtype=np.float32)

def rotation_matrix_z(angle_rad):
    c, s = np.cos(angle_rad), np.sin(angle_rad)
    return np.array([
        [ c, -s, 0, 0],
        [ s,  c, 0, 0],
        [ 0,  0, 1, 0],
        [ 0,  0, 0, 1]
    ], dtype=np.float32)

def scale_matrix(sx, sy=None, sz=None):
    if sy is None and sz is None:
        sy = sz = sx  # Escala uniforme si solo se pasa un valor
    return np.array([
        [sx,  0,  0, 0],
        [ 0, sy,  0, 0],
        [ 0,  0, sz, 0],
        [ 0,  0,  0, 1]
    ], dtype=np.float32)

def translation_matrix(translation):
    mat = np.eye(4, dtype=np.float32)
    mat[0, 3] = translation[0]
    mat[1, 3] = translation[1]
    mat[2, 3] = translation[2]
    return mat

def compute_model_matrix(scale,rotation,translation):
    scale_mat = scale_matrix(scale)
    rot_x = rotation_matrix_x(np.radians(rotation[0]))
    rot_y = rotation_matrix_y(np.radians(rotation[1]))
    rot_z = rotation_matrix_z(np.radians(rotation[2]))
    trans_mat = translation_matrix(translation)
    return trans_mat @ rot_x @ rot_y @ rot_z @ scale_mat

def compose_transform(position, rotation, scale):
    # Posición: [x, y, z]
    trans_mat = np.eye(4, dtype=np.float32)
    trans_mat[:3, 3] = position if position is not None else [0, 0, 0]
    
    # Rotación: quaternion [x, y, z, w]
    rot = rotation if rotation is not None else [0, 0, 0, 1]
    # Normalizar quaternion para evitar errores numéricos
    norm = np.linalg.norm(rot)
    rot = rot / norm if norm != 0 else rot
    rot_mat_3x3 = Rotation.from_quat(rot).as_matrix().astype(np.float32)
    # Extender a 4x4
    rot_mat = np.eye(4, dtype=np.float32)
    rot_mat[:3, :3] = rot_mat_3x3
    
    # Escala: [sx, sy, sz]
    scale_vec = scale if scale is not None else [1, 1, 1]
    scale_mat = np.diag([scale_vec[0], scale_vec[1], scale_vec[2], 1.0]).astype(np.float32)
    
    # Orden: T * R * S (glTF aplica scale, luego rotación, luego traslación)
    return trans_mat @ rot_mat @ scale_mat