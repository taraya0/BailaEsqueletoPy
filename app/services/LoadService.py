from pathlib import Path
from pygltflib import GLTF2
import numpy as np
from utils.gltf_accesor import read_accessor
from models.gltf.GltfMesh import GltfMesh
from models.gltf.GltfBone import GltfBone
from models.gltf.GltfSkeleton import GltfSkeleton
from models.gltf.GltfModel import GltfModel

class LoadService:
    """
    Servicio encargado de cargar y parsear archivos GLTF. Extrae la geometría de las
    mallas, el esqueleto con sus huesos y las relaciones jerárquicas, construyendo
    un modelo completo listo para animación.
    """
    def load_model(self, filepath: str) -> GltfModel:
        """
        Carga un modelo GLTF desde un archivo, extrayendo su geometría y esqueleto
        """
        try:
            # Cargar archivo GLTF
            model_loaded = GLTF2().load(str(filepath))
            buffer_data = self.load_buffer_data(model_loaded, str(filepath))
            
            # Extraccion de elementos para skinning
            skeleton = self.extract_skeleton(model_loaded, buffer_data)
            submeshes = self.extract_meshes(model_loaded, buffer_data)

            model = GltfModel(str(filepath),submeshes,skeleton)
            return model 
            
        except Exception as e:
            print(f"Error loading {filepath}: {e}")
            raise

    def load_buffer_data(self, model: GLTF2, filepath: str) -> bytes:
        """
        Carga los datos binarios del buffer que contiene la información de geometría
        y skinning del modelo
        """
        buffer = model.buffers[0]
        if buffer.uri and not buffer.uri.startswith('data:'):
            buffer_path = Path(filepath).parent / buffer.uri
            with open(buffer_path, 'rb') as f:
                return f.read()
        else:
            return model.get_data_from_buffer_uri(buffer.uri)
    
    def extract_skeleton(self, model_loaded: GLTF2, buffer_data: bytes) -> GltfSkeleton:
        """
        Extrae el esqueleto del modelo, creando los huesos con sus transformaciones
        locales, matrices inverse bind y estableciendo la jerarquía padre-hijo
        """
        skin_data = model_loaded.skins[0]
        skeleton = GltfSkeleton()

        # Extraer inverse bind matrices
        matrices_data = read_accessor(model_loaded, buffer_data, skin_data.inverseBindMatrices)
        
        # A veces vienen las matrices aplanadas, asi que se les hace reshape
        if len(matrices_data.shape) == 2 and matrices_data.shape[1] == 16:
            matrices_data = matrices_data.reshape((-1, 4, 4))
        
        # Se le hace un transpose porque en GLTF se guardan column major 
        inverse_bind_matrices = [matrix.T.astype(np.float32) for matrix in matrices_data]

        # Se hace un mapeo de node_index a bone_id usando este diccionario.
        # Necesario para construir la jerarquía correctamente
        node_to_bone_id = {}
        
        # Crear huesos
        bones = []
        total_bones = len(skin_data.joints)
        
        print("total bones" + str(total_bones))
        
        for bone_id in range(total_bones):
            node_index = skin_data.joints[bone_id]  # Índice del nodo en gltf.nodes
            joint_node = model_loaded.nodes[node_index]
            
            # Se crea un hueso
            bone = GltfBone()
            bone.id = bone_id 
            bone.children = []
            bone.parent = None
            if hasattr(joint_node, 'name') and joint_node.name:
                bone.name = joint_node.name    
            else:
                bone.name = f"Joint_{bone_id}"
            
            # Guardar mapeo
            node_to_bone_id[node_index] = bone_id
            
            # Se guardan las transformaciones locales de la rest pose (cuando no están definidas son identidad)
            if hasattr(joint_node, 'translation') and joint_node.translation:
                bone.position = np.array(joint_node.translation, dtype=np.float32)
            else:
                bone.position = np.array([0.0, 0.0, 0.0], dtype=np.float32)
            
            if hasattr(joint_node, 'rotation') and joint_node.rotation:
                bone.rotation = np.array(joint_node.rotation, dtype=np.float32)
            else:
                bone.rotation = np.array([0.0, 0.0, 0.0, 1.0], dtype=np.float32)
            
            if hasattr(joint_node, 'scale') and joint_node.scale:
                bone.scale = np.array([1.0, 1.0, 1.0], dtype=np.float32)
                #bone.scale = np.array(joint_node.scale, dtype=np.float32)
            else:
                bone.scale = np.array([1.0, 1.0, 1.0], dtype=np.float32)
            
            # GUARDAR BIND POSE
            bone.bind_position = bone.position.copy()
            bone.bind_rotation = bone.rotation.copy()
            bone.bind_scale = bone.scale.copy()

            # Inverse bind matrix
            bone.inverse_bind_matrix = inverse_bind_matrices[bone_id]

            bones.append(bone)
        
        # Se establece jerarquía padre-hijo
        for bone_id in range(total_bones):
            node_index = skin_data.joints[bone_id]
            joint_node = model_loaded.nodes[node_index]
            current_bone = bones[bone_id]
            
            if hasattr(joint_node, 'children') and joint_node.children:
                for child_node_index in joint_node.children:
                    # Verificar si el hijo es un joint en esta skin
                    if child_node_index in node_to_bone_id:
                        child_bone_id = node_to_bone_id[child_node_index]
                        child_bone = bones[child_bone_id]
                        
                        # Establecer relación padre-hijo
                        child_bone.parent = current_bone
                        current_bone.children.append(child_bone)
        
        # Encontrar huesos raices (el esqueleto podría ser no conexo, así que se puede tener más de una raiz)
        root_bones = [bone for bone in bones if bone.parent is None]

        if hasattr(skin_data, 'skeleton') and skin_data.skeleton is not None:
            skeleton_root_index = skin_data.skeleton
            if skeleton_root_index in node_to_bone_id:
                skeleton.root = bones[node_to_bone_id[skeleton_root_index]]
            else:
                # fallback si el nodo skeleton no es parte de joints[]
                skeleton.root = root_bones[0]
        else:
            skeleton.root = root_bones[0]
        
        skeleton.bones = bones
            
        return skeleton
    
    def extract_meshes(self, model_loaded: GLTF2, buffer_data: bytes) -> list:
        """
        Extrae todas las mallas del modelo con sus vértices, índices y datos de
        skinning (índices de huesos y pesos por vértice)
        """
        # Puede haber varias mallas en un modelo
        meshes = []
        total_meshes = len(model_loaded.meshes)
        total_vertices = 0
        
        for mesh_id in range(total_meshes):

            gltf_mesh = model_loaded.meshes[mesh_id]
            
            #Cada malla puede tener 1 o más primitivas
            total_primitives = len(gltf_mesh.primitives)
            for prim_id in range(total_primitives):

                primitive = gltf_mesh.primitives[prim_id]
                attrs = primitive.attributes
                
                # POSICIONES
                positions = read_accessor(model_loaded, buffer_data, attrs.POSITION)
                vertices = positions.astype(np.float32).flatten()
                
                # INDICES
                if hasattr(primitive, 'indices') and primitive.indices is not None:
                    indices_data = read_accessor(model_loaded, buffer_data, primitive.indices)
                    indices = indices_data.astype(np.uint32).flatten()
                else:
                    # Sin índices: secuencia
                    num_vertices = len(positions)
                    indices = np.arange(num_vertices, dtype=np.uint32)
                

                # Se extraen datos de skinning asociados a cada vertice (relacionado a los pesos)
                bone_indices = None
                bone_weights = None
                
                has_joints = hasattr(attrs, 'JOINTS_0')
                has_weights = hasattr(attrs, 'WEIGHTS_0')

                if has_joints and has_weights:
                    # Bone indices
                    joints_data = read_accessor(model_loaded, buffer_data, attrs.JOINTS_0)
                    bone_indices = joints_data.astype(np.uint32).flatten()
                    
                    
                    # Bone weights
                    weights_data = read_accessor(model_loaded, buffer_data, attrs.WEIGHTS_0)
                    bone_weights = weights_data.astype(np.float32).flatten()
                
                total_vertices += len(positions)
                # CREAR MESH
                mesh = GltfMesh(
                    vertices=vertices,
                    indices=indices,
                    bone_indices=bone_indices,
                    bone_weights=bone_weights
                )
                meshes.append(mesh)
        print("total vertices: " + str(total_vertices)) 
        return meshes 