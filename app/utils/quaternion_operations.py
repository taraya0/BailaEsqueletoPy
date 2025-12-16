import numpy as np
import math

def quat_multiply_xyzw(a, b):
    """
    Multiplica quaternions en formato [x, y, z, w] y devuelve [x, y, z, w].
    a, b: array-like 4
    """
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    x = aw*bx + ax*bw + ay*bz - az*by
    y = aw*by - ax*bz + ay*bw + az*bx
    z = aw*bz + ax*by - ay*bx + az*bw
    w = aw*bw - ax*bx - ay*by - az*bz
    return np.array([x, y, z, w], dtype=np.float32)


def rotation_matrix_to_quat_xyzw(R):
    """
    Convierte matriz de rotación 3x3 a quaternion en formato [x, y, z, w],
    consistente con tu shader GLSL.
    """
    trace = np.trace(R)
    if trace > 0:
        s = 0.5 / np.sqrt(trace + 1.0)
        w = 0.25 / s
        x = (R[2,1] - R[1,2]) * s
        y = (R[0,2] - R[2,0]) * s
        z = (R[1,0] - R[0,1]) * s
    elif R[0,0] > R[1,1] and R[0,0] > R[2,2]:
        s = 2.0 * np.sqrt(1.0 + R[0,0] - R[1,1] - R[2,2])
        w = (R[2,1] - R[1,2]) / s
        x = 0.25 * s
        y = (R[0,1] + R[1,0]) / s
        z = (R[0,2] + R[2,0]) / s
    elif R[1,1] > R[2,2]:
        s = 2.0 * np.sqrt(1.0 + R[1,1] - R[0,0] - R[2,2])
        w = (R[0,2] - R[2,0]) / s
        x = (R[0,1] + R[1,0]) / s
        y = 0.25 * s
        z = (R[1,2] + R[2,1]) / s
    else:
        s = 2.0 * np.sqrt(1.0 + R[2,2] - R[0,0] - R[1,1])
        w = (R[1,0] - R[0,1]) / s
        x = (R[0,2] + R[2,0]) / s
        y = (R[1,2] + R[2,1]) / s
        z = 0.25 * s

    return np.array([x, y, z, w], dtype=np.float32)


def matrix_to_dual_quat(M):
    """
    M: matriz 4x4 en column-major (como devuelve compose_transform())
    Devuelve arreglo [xr, yr, zr, wr, xd, yd, zd, wd] (orden [x,y,z,w] para cada quat).
    """
    M = np.array(M, dtype=np.float32)
    R = M[:3, :3].copy()
    t = M[:3, 3].copy()

    # rotation quaternion
    qr = rotation_matrix_to_quat_xyzw(R) 

    # translation quaternion (tx,ty,tz,0)
    t_quat = np.array([t[0], t[1], t[2], 0.0], dtype=np.float32)

    # qd = 0.5 * (t_quat * qr)
    qd = 0.5 * quat_multiply_xyzw(t_quat, qr)

    return np.concatenate([qr, qd])


def euler_to_quaternion(roll, pitch, yaw):
    """Convierte ángulos de Euler a quaternion (tu implementación)"""
    cy = math.cos(yaw * 0.5)
    sy = math.sin(yaw * 0.5)
    cp = math.cos(pitch * 0.5)
    sp = math.sin(pitch * 0.5)
    cr = math.cos(roll * 0.5)
    sr = math.sin(roll * 0.5)
    
    qx = sr * cp * cy - cr * sp * sy
    qy = cr * sp * cy + sr * cp * sy
    qz = cr * cp * sy - sr * sp * cy
    qw = cr * cp * cy + sr * sp * sy
    
    return np.array([qx, qy, qz, qw], dtype=np.float32)




