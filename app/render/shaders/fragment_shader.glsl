#version 330 core

in vec3 v_position; 
in vec3 s_color;
out vec4 frag_color;

// Posicion de la camara. Para implementar movimiento de camara debe entregar mediante un Uniform
const vec3 CAMERA_POS_WORLD = vec3(0.0, 1.0, 3.0); 

// Implementacion de Iluminacion de Phong (cálculo de normales en gpu)
void main() {

    // Luz direccional
    vec3 light_dir = normalize(vec3(0.5, 1.0, 0.3));

    // Normal (calculada a partir de derivadas de la posición)
    vec3 normal = normalize(cross(dFdx(v_position), dFdy(v_position)));

    // Vector hacia el observador
    vec3 view_dir = normalize(CAMERA_POS_WORLD - v_position); 

    // Difuso (Lambertiano)
    float diff = max(dot(normal, light_dir), 0.0);
    vec3 diffuse = diff * s_color;

    // Reflejo especular Phong
    vec3 reflect_dir = reflect(-light_dir, normal);
    float spec = pow(max(dot(view_dir, reflect_dir), 0.0), 32.0); // 32 = brillo
    vec3 specular = vec3(0.4) * spec;

    // Ambiental
    vec3 ambient = 0.2 * s_color;

    // Color final
    frag_color = vec4(ambient + diffuse + specular, 1.0);
}