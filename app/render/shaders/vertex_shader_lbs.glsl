#version 330 core

in vec3 position;
in uvec4 bone_indices;
in vec4 bone_weights;

uniform mat4 u_model;
uniform mat4 u_view;
uniform mat4 u_proj;

// Array de floats en lugar de array de matrices
uniform float u_bone_data[3200];  // 200 huesos max (16 bytes x 200)
out vec3 v_position;
out vec3 s_color;

mat4 get_bone_matrix(int bone_id) {
    int offset = bone_id * 16;
    return mat4(
        u_bone_data[offset + 0],  u_bone_data[offset + 1],  u_bone_data[offset + 2],  u_bone_data[offset + 3],
        u_bone_data[offset + 4],  u_bone_data[offset + 5],  u_bone_data[offset + 6],  u_bone_data[offset + 7],
        u_bone_data[offset + 8],  u_bone_data[offset + 9],  u_bone_data[offset + 10], u_bone_data[offset + 11],
        u_bone_data[offset + 12], u_bone_data[offset + 13], u_bone_data[offset + 14], u_bone_data[offset + 15]
    );
}

void main() {
    s_color = vec3(0.0,0.0,1.0);
    // Reconstruir matriz de skinning
    mat4 skin_matrix = 
        bone_weights.x * get_bone_matrix(int(bone_indices.x)) +
        bone_weights.y * get_bone_matrix(int(bone_indices.y)) +
        bone_weights.z * get_bone_matrix(int(bone_indices.z)) +
        bone_weights.w * get_bone_matrix(int(bone_indices.w));
    
    // Aplicar skinning
    vec4 skinned_position = skin_matrix * vec4(position, 1.0);
    
    // Transformaciones MVP
    vec4 world_pos = u_model * skinned_position;
    v_position = world_pos.xyz;
    gl_Position = u_proj * u_view * world_pos;
    
}