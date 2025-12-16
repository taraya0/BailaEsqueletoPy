import numpy as np
from services.skinning_cpu.linear_blend_skinning import LinearBlendSkinningCPU
from services.skinning_cpu.dual_quaternion_skinning import DualQuaternionSkinningCPU
from models.gltf.GltfModel import GltfModel
from models.gltf.GltfSkeleton import GltfSkeleton
from models.gltf.GltfBone import GltfBone

from utils.transformation_matrices import compose_transform
from utils.quaternion_operations import matrix_to_dual_quat

class SkinningService:
    """
    Servicio central de skinning que calcula las transformaciones jerárquicas de huesos
    y coordina la aplicación de skinning tanto en CPU como GPU. Soporta LBS y DQS,
    preparando los datos en el formato apropiado según el método y modo de renderizado.
    """
    def __init__(self):
        self.lbs_cpu = LinearBlendSkinningCPU()
        self.dqs_cpu = DualQuaternionSkinningCPU()

    # SECCION DE CALCULO DE MATRICES DE SKINNING

    def hierarchical_transformations(self, skeleton: GltfSkeleton):
        """
        Calcula las matrices de skinning jerárquicas finales 
        (GlobalTransform × InverseBindMatrix) para todo el esqueleto.
        """
        
        # lista para guardar las matrices globales
        num_bones = len(skeleton.bones)
        global_transforms = [None] * num_bones 

        # Cálculo Recursivo de Transformaciones Globales
        if skeleton.root:
            self.recursive_transforms(bone=skeleton.root, skeleton=skeleton, global_transforms=global_transforms)
        
        #  Cálculo de las Matrices de Skinning Finales 
        skinning_matrices = np.zeros((num_bones, 4, 4), dtype=np.float32)
        
        for i, bone in enumerate(skeleton.bones):
            # Obtener la transformación globala
            global_transform = global_transforms[i] 
            # La Matriz de Skinning es: (Transformación Global) × (Matriz de Binding Inverso)
            ibm = bone.inverse_bind_matrix 
            
            skinning_matrices[i] = global_transform @ ibm
            
        return skinning_matrices

    def recursive_transforms(self, bone: GltfBone, skeleton: GltfSkeleton, global_transforms: list, parent_transform: np.ndarray = None):
            """
            Método recursivo para calcular las transformaciones globales
            de cada hueso, multiplicando por la transformación del padre.
            """
            #  Transformación Local 
            local_transform = compose_transform(bone.position,bone.rotation,bone.scale)
            
            # Transformación Global
            if parent_transform is not None:
                global_transform = parent_transform @ local_transform
            else:
                global_transform = local_transform
                
            # 3. Guardar el resultado
            bone_idx = skeleton.bones.index(bone) 
            global_transforms[bone_idx] = global_transform
            
            # 4. Recursión para los hijos
            for child in bone.children:
                self.recursive_transforms(child, skeleton, global_transforms, global_transform)
    

    # SECCION DE FORMATEO DE DATOS DE SKINNING PARA SER UTILIZADOS EN GPU

    def get_gpu_transformations(self, model : GltfModel, current_skinning):
        """
        Calcula matrices/dual quaternions de skinning del modelo aplicando transformaciones jerarquicas.
        """
        skeleton = model.skeleton
        num_bones = len(skeleton.bones)
        bone_data = self.hierarchical_transformations(skeleton)

        if current_skinning == "lbs":
            bone_data = self.flatten_transformations(bone_data,num_bones, current_skinning)

        elif current_skinning == "dqs":
            dqs = []
            for i in range(num_bones):
                dq = matrix_to_dual_quat(bone_data[i])  
                dqs.append(dq)
            bone_data = self.flatten_transformations(dqs,num_bones, current_skinning)
        return bone_data
        
        
    def flatten_transformations(self, transformations, num_bones, current_skinning):
        """
        Aplana las matrices/dual quaternions para que puedan ser utilizados en el shader de skinning.
        """
        if current_skinning == "lbs":
            # 200 huesos x 16 floats de la matriz 
            num_data = 200 * 16
            transformation_data = 16
        else:
            # 200 huesos x 8 floats de los dual quaternions 
            num_data = 200 * 8
            transformation_data = 8

        bone_data = np.zeros(num_data, dtype=np.float32)
        for i in range(num_bones):
            first_i = i * transformation_data
            last_i = (i+1) * transformation_data
            if current_skinning == "lbs":
                bone_data[first_i : last_i] = transformations[i].flatten(order='F')
            else:
                bone_data[first_i : last_i] = transformations[i]
        return bone_data

    # sECCION DE CALCULO DE SKINNING EN CPU

    def get_cpu_vertices(self, model : GltfModel, current_skinning):
        """
        Procesa todos los submeshes de un modelo.
        """
        skinned_data = {}
        skeleton = model.skeleton
        for idx, submesh in enumerate(model.submeshes):
            skinned_data[idx] = self.cpu_skinned_vertices(submesh,skeleton, current_skinning)
        
        return skinned_data

    def cpu_skinned_vertices(self, submesh, skeleton, current_skinning) -> np.ndarray:
        """
        Calcula vértices skinned para un submesh.
        Usa el algoritmo actualmente seleccionado.
        """
        if current_skinning == "lbs":
            return self.compute_lbs(submesh,skeleton)
        else: 
            return self.compute_dqs(submesh,skeleton)
        
    def compute_lbs(self, submesh, skeleton) -> np.ndarray:
        """Aplica Linear Blend Skinning"""
        skinning_matrices = self.hierarchical_transformations(skeleton)
        return self.lbs_cpu.apply_skinning(
                vertices=submesh.vertices,
                bone_indices=submesh.bone_indices,
                bone_weights=submesh.bone_weights,
                skinning_matrices=skinning_matrices
            )
    
    def compute_dqs(self, submesh, skeleton) -> np.ndarray:
        """Aplica dual quaternion skinning en CPU"""
        skinning_matrices = self.hierarchical_transformations(skeleton)
        # Convertir matrices a dual quaternions
        num_transformations = len(skinning_matrices)
        dual_quats = np.zeros((num_transformations, 8), dtype=np.float32)
        for i in range(num_transformations):
                dual_quats[i] = matrix_to_dual_quat(skinning_matrices[i])
       
        return self.dqs_cpu.apply_skinning(
                vertices= submesh.vertices,
                bone_indices= submesh.bone_indices,
                bone_weights= submesh.bone_weights,
                dual_quaternions= dual_quats
        )