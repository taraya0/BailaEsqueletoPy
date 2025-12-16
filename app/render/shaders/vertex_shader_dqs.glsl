#version 330 core

in vec3 position;
in uvec4 bone_indices;
in vec4 bone_weights;

uniform mat4 u_model;
uniform mat4 u_view;
uniform mat4 u_proj;

// Cada hueso: 8 floats (quat real + quat dual)
uniform float u_bone_data[1600];
out vec3 v_position;
out vec3 s_color;

// Struct para separar las partes del dual quaternion
struct DualQuat {
    vec4 real;
    vec4 dual;
};

DualQuat get_dual_quat(int bone_id) {
    int offset = bone_id * 8;
    DualQuat dq;
    dq.real = vec4(
        u_bone_data[offset + 0],
        u_bone_data[offset + 1],
        u_bone_data[offset + 2],
        u_bone_data[offset + 3]
    );
    dq.dual = vec4(
        u_bone_data[offset + 4],
        u_bone_data[offset + 5],
        u_bone_data[offset + 6],
        u_bone_data[offset + 7]
    );
    return dq;
}

DualQuat normalize_dual_quat(DualQuat dq) {
    float len = length(dq.real);
    dq.real /= len;
    dq.dual /= len;
    return dq;
}

vec3 transform_position(DualQuat dq, vec3 pos) {
    // Convierte pos a dual quaternion: p = (0, pos)
    vec3 t = 2.0 * cross(dq.real.xyz, cross(dq.real.xyz, pos) + dq.real.w * pos)
            + 2.0 * (dq.real.w * dq.dual.xyz - dq.dual.w * dq.real.xyz + cross(dq.real.xyz, dq.dual.xyz));
    return pos + t;
}

void main() {

    // Combinar huesos usando blending dual quaternion
    DualQuat blended;
    blended.real = vec4(0.0);
    blended.dual = vec4(0.0);

    for (int i = 0; i < 4; ++i) {
        int bone_id = int(bone_indices[i]);
        float weight = bone_weights[i];
        if (weight > 0.0) {
            DualQuat dq = get_dual_quat(bone_id);
            // Asegurar misma orientación (evitar flipping)
            if (dot(dq.real, blended.real) < 0.0) {
                dq.real *= -1.0;
                dq.dual *= -1.0;
            }
            blended.real += dq.real * weight;
            blended.dual += dq.dual * weight;
        }
    }

    blended = normalize_dual_quat(blended);
    vec3 skinned_pos = transform_position(blended, position);

    // Transformaciones MVP 
    vec4 world_pos = u_model * vec4(skinned_pos, 1.0);
    v_position = world_pos.xyz;
    gl_Position = u_proj * u_view * world_pos;
    s_color = vec3(1.0, 0.0, 0.0);
}