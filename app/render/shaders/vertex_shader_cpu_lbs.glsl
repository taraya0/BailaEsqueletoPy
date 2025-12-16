#version 330 core

in vec3 position;

uniform mat4 u_model;
uniform mat4 u_view;
uniform mat4 u_proj;

out vec3 v_position;
out vec3 s_color;

// Shader simple mvp. Envia color caracteristico del lbs al fragment shader
void main() {
    vec4 world_pos = u_model * vec4(position, 1.0);
    v_position = world_pos.xyz;
    gl_Position = u_proj * u_view * world_pos;
    s_color = vec3(0.0,1.0,1.0);
}