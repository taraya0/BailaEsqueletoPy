import pyglet
from pyglet import gl as GL
import numpy as np

class CpuRenderer:
    """
    Renderer que recibe vértices ya transformados por CPU y los dibuja
    con un shader simple (solo MVP, sin skinning).
    Soporta LBS y DQS mediante pipelines separados.
    """
    def __init__(self):
        # Pipelines
        self.pipeline_lbs = None
        self.pipeline_dqs = None
        
        # Geometría GPU
        self.submeshes_lbs = []
        self.submeshes_dqs = []
        
    
    def initializer(self, lbs_vertex, dqs_vertex, fragment, model):
        """
        Inicializa ambos pipelines y geometría.
        """
        # Setup LBS
        self.setup_lbs_shaders(lbs_vertex, fragment)
        self.setup_lbs_geometry(model)
        
        # Setup DQS
        self.setup_dqs_shaders(dqs_vertex, fragment)
        self.setup_dqs_geometry(model)
    
    def setup_lbs_shaders(self, v_shader, f_shader):
        """Crea y compila pipeline LBS"""
        vert_shader = pyglet.graphics.shader.Shader(v_shader, "vertex")
        frag_shader = pyglet.graphics.shader.Shader(f_shader, "fragment")
        self.pipeline_lbs = pyglet.graphics.shader.ShaderProgram(vert_shader, frag_shader)
    
    def setup_dqs_shaders(self, v_shader, f_shader):
        """Crea y compila pipeline DQS"""
        vert_shader = pyglet.graphics.shader.Shader(v_shader, "vertex")
        frag_shader = pyglet.graphics.shader.Shader(f_shader, "fragment")
        self.pipeline_dqs = pyglet.graphics.shader.ShaderProgram(vert_shader, frag_shader)
    
    def setup_lbs_geometry(self, model):
        """Crea vertex_list_indexed para LBS"""
        self.submeshes_lbs = []
        
        for submesh in model.submeshes:
            gpu_data = self.create_vertex_list(submesh, self.pipeline_lbs)
            self.submeshes_lbs.append(gpu_data)
    
    def setup_dqs_geometry(self, model):
        """Crea vertex_list_indexed para DQS"""
        self.submeshes_dqs = []
        
        for submesh in model.submeshes:
            gpu_data = self.create_vertex_list(submesh, self.pipeline_dqs)
            self.submeshes_dqs.append(gpu_data)
    
    def create_vertex_list(self, submesh, pipeline):
        """
        Crea un vertex_list_indexed para un submesh.
        Los vértices se actualizarán dinámicamente.
        """
        num_vertices = len(submesh.vertices) // 3  
        vertices_flat = submesh.vertices.flatten().astype(np.float32)
        indices_list = submesh.indices.flatten().astype(np.uint32).tolist()
        
        gpu_data = pipeline.vertex_list_indexed(
            num_vertices,
            GL.GL_TRIANGLES,
            indices_list,
            position=('f', vertices_flat.tolist()) 
        )
        
        return {
            'gpu_data': gpu_data,
            'num_vertices': num_vertices,
            'num_indices': len(indices_list)
        }
    
    def update_vertices(self, submesh_idx: int, skinned_vertices: np.ndarray, skinning):
        """
        Actualiza los vértices de un submesh con datos con skinning aplicado
        """
        # Seleccionar geometría según método activo
        if skinning == "dqs":
            current_meshes = self.submeshes_dqs
        else:
            current_meshes = self.submeshes_lbs
        
        gpu_submesh = current_meshes[submesh_idx]
        vertices_flat = skinned_vertices.flatten().astype(np.float32)
        gpu_submesh['gpu_data'].position[:] = vertices_flat
    
    def draw_scene(self, skinned_data: dict, model_matrix, view_matrix, proj_matrix, skinning):
        """
        Dibuja la escena con vértices ya transformados.
        Usa el pipeline correspondiente al método activo.
        """
        GL.glClear(GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT)
        
        # Seleccionar pipeline y geometría según método activo
        if skinning == "dqs":
            current_pipeline = self.pipeline_dqs
            current_meshes = self.submeshes_dqs
        else:
            current_pipeline = self.pipeline_lbs
            current_meshes = self.submeshes_lbs
        
        # Activar shader y configurar uniforms
        current_pipeline.use()
        current_pipeline['u_model'] = model_matrix.T.flatten()
        current_pipeline['u_view'] = view_matrix.T.flatten()
        current_pipeline['u_proj'] = proj_matrix.T.flatten()
        
        # Dibujar cada submesh
        for submesh_idx, skinned_vertices in skinned_data.items():
            # Actualizar vértices con datos skinned
            self.update_vertices(submesh_idx, skinned_vertices, skinning)
            
            # Dibujar usando el vertex_list_indexed
            gpu_submesh = current_meshes[submesh_idx]
            gpu_submesh['gpu_data'].draw(GL.GL_TRIANGLES)
    
    def cleanup(self):
        """Limpia recursos cuando se cierra la aplicación"""
        for submesh in self.submeshes_lbs + self.submeshes_dqs:
            if 'gpu_data' in submesh:
                submesh['gpu_data'].delete()
        
        self.submeshes_lbs.clear()
        self.submeshes_dqs.clear()