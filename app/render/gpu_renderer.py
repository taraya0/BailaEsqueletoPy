import pyglet
import ctypes
from OpenGL import GL
import numpy as np

class GpuRenderer:
    """
    Renderizador GPU con soporte para LBS y DQS. Mantiene pipelines y geometría
    separados para cada método de skinning, permitiendo cambiar entre ambos
    instantáneamente sin recompilar shaders.
    """
    def __init__(self):
        # Pipelines
        self.pipeline_lbs = None
        self.pipeline_dqs = None
        
        # Geometría GPU
        self.submeshes_lbs = []
        self.submeshes_dqs = []


    def initializer(self, lbs_vertex: str, dqs_vertex: str, fragment: str, model) -> None:
        """
        Inicializa el renderizador configurando los shaders y la geometría GPU
        para ambos métodos de skinning
        """
        # Setup LBS
        self.setup_lbs_shaders(lbs_vertex, fragment)
        self.setup_lbs_geometry(model)
        
        # Setup DQS
        self.setup_dqs_shaders(dqs_vertex, fragment)
        self.setup_dqs_geometry(model)
        
    def setup_lbs_shaders(self, v_shader: str, f_shader: str) -> None:
        """
        Crea y compila el pipeline de shaders para LBS
        """
        vert_shader = pyglet.graphics.shader.Shader(v_shader, "vertex")
        frag_shader = pyglet.graphics.shader.Shader(f_shader, "fragment")
        self.pipeline_lbs = pyglet.graphics.shader.ShaderProgram(vert_shader, frag_shader)
    
    def setup_dqs_shaders(self, v_shader: str, f_shader: str) -> None:
        """
        Crea y compila el pipeline de shaders para DQS
        """
        vert_shader = pyglet.graphics.shader.Shader(v_shader, "vertex")
        frag_shader = pyglet.graphics.shader.Shader(f_shader, "fragment")
        self.pipeline_dqs = pyglet.graphics.shader.ShaderProgram(vert_shader, frag_shader)
    
    def setup_lbs_geometry(self, model) -> None:
        """
        Crea los VAOs y buffers GPU para todas las mallas usando el pipeline LBS
        """
        self.submeshes_lbs = []
        for submesh in model.submeshes:
            vao = self.create_vao(submesh, self.pipeline_lbs)
            self.submeshes_lbs.append(vao)
    
    def setup_dqs_geometry(self, model) -> None:
        """
        Crea los VAOs y buffers GPU para todas las mallas usando el pipeline DQS
        """
        self.submeshes_dqs = []
        for submesh in model.submeshes:
            vao = self.create_vao(submesh, self.pipeline_dqs)
            self.submeshes_dqs.append(vao)
    
    def create_vao(self, submesh, pipeline) -> dict:
        """
        Crea un VAO con todos sus VBOs asociados para una malla específica,
        configurando los atributos de vértices, índices de huesos y pesos
        """
        bone_indices = submesh.bone_indices
        bone_weights = submesh.bone_weights
        # Crear VAO
        vao = GL.GLuint()
        GL.glGenVertexArrays(1, vao)
        GL.glBindVertexArray(vao)
        
        # VBO para posiciones
        vbo_position = GL.GLuint()
        GL.glGenBuffers(1, vbo_position)
        GL.glBindBuffer(GL.GL_ARRAY_BUFFER, vbo_position)
        GL.glBufferData(
            GL.GL_ARRAY_BUFFER,
            submesh.vertices.nbytes,
            submesh.vertices,
            GL.GL_STATIC_DRAW
        )
        
        position_loc = GL.glGetAttribLocation(pipeline.id, b'position')
        GL.glEnableVertexAttribArray(position_loc)
        GL.glVertexAttribPointer(
            position_loc,
            3,
            GL.GL_FLOAT,
            GL.GL_FALSE,
            0,
            ctypes.c_void_p(0)
        )
        
        # VBO para bone_indices
        vbo_bone_indices = GL.GLuint()
        GL.glGenBuffers(1, vbo_bone_indices)
        GL.glBindBuffer(GL.GL_ARRAY_BUFFER, vbo_bone_indices)
        GL.glBufferData(
            GL.GL_ARRAY_BUFFER,
            bone_indices.nbytes,
            bone_indices,
            GL.GL_STATIC_DRAW
        )

        bone_indices_loc = GL.glGetAttribLocation(pipeline.id, b'bone_indices')
        if bone_indices_loc != -1:
            GL.glEnableVertexAttribArray(bone_indices_loc)
            GL.glVertexAttribIPointer(
                bone_indices_loc,
                4,
                GL.GL_UNSIGNED_INT,
                0,
                ctypes.c_void_p(0)
            )
        
        # VBO para bone_weights
        vbo_bone_weights = GL.GLuint()
        GL.glGenBuffers(1, vbo_bone_weights)
        GL.glBindBuffer(GL.GL_ARRAY_BUFFER, vbo_bone_weights)
        GL.glBufferData(
            GL.GL_ARRAY_BUFFER,
            bone_weights.nbytes,
            bone_weights,
            GL.GL_STATIC_DRAW
        )
         
        bone_weights_loc = GL.glGetAttribLocation(pipeline.id, b'bone_weights')
        if bone_weights_loc != -1:
            GL.glEnableVertexAttribArray(bone_weights_loc)
            GL.glVertexAttribPointer(
                bone_weights_loc,
                4,
                GL.GL_FLOAT,
                GL.GL_FALSE,
                0,
                ctypes.c_void_p(0)
            )
        
        # EBO (Element Buffer Object) para índices
        ebo = GL.GLuint()
        GL.glGenBuffers(1, ebo)
        GL.glBindBuffer(GL.GL_ELEMENT_ARRAY_BUFFER, ebo)
        GL.glBufferData(
            GL.GL_ELEMENT_ARRAY_BUFFER,
            submesh.indices.nbytes,
            submesh.indices,
            GL.GL_STATIC_DRAW
        )

        GL.glBindVertexArray(0)
        
        # Retornar referencias
        return {
            'vao': vao,
            'num_indices': len(submesh.indices),
            'vbo_position': vbo_position,
            'vbo_bone_indices': vbo_bone_indices,
            'vbo_bone_weights': vbo_bone_weights,
            'ebo': ebo
        }
    
            
    def draw_scene(self, model_matrix: np.ndarray, bone_data: np.ndarray, view_matrix: np.ndarray, proj_matrix: np.ndarray, skinning) -> None:
        """
        Renderiza la escena completa usando el método de skinning activo,
        enviando las matrices de transformación y datos de huesos a la GPU
        """
        GL.glClear(GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT)

        # Seleccionar pipeline y geometría según método activo
        if skinning == "dqs":
            current_pipeline = self.pipeline_dqs
            current_meshes = self.submeshes_dqs
        else:
            current_pipeline = self.pipeline_lbs
            current_meshes = self.submeshes_lbs
        
        current_pipeline.use()
        current_pipeline['u_model'] = model_matrix.T.flatten()
        current_pipeline['u_view'] = view_matrix.T.flatten()
        current_pipeline['u_proj'] = proj_matrix.T.flatten()
        current_pipeline['u_bone_data'] = bone_data

        for gpu_submesh in current_meshes:
            GL.glBindVertexArray(gpu_submesh['vao'])
            GL.glDrawElements(
                GL.GL_TRIANGLES,
                gpu_submesh['num_indices'],
                GL.GL_UNSIGNED_INT,
                None
            )
            GL.glBindVertexArray(0)
    
    def cleanup(self) -> None:
        """
        Libera todos los recursos de GPU (VAOs, VBOs y EBOs) de ambos métodos
        de skinning
        """
        for mesh in self.submeshes_lbs + self.submeshes_dqs:
            GL.glDeleteVertexArrays(1, [mesh['vao']])
            GL.glDeleteBuffers(1, [mesh['vbo_position']])
            GL.glDeleteBuffers(1, [mesh['vbo_bone_indices']])
            GL.glDeleteBuffers(1, [mesh['vbo_bone_weights']])
            GL.glDeleteBuffers(1, [mesh['ebo']])  
        self.submeshes_lbs.clear()
        self.submeshes_dqs.clear()