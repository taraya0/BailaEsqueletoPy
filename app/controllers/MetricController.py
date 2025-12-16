import csv
from datetime import datetime
from pathlib import Path

from models.state.AppState import AppState
from models.gltf.GltfModel import GltfModel

from services.MetricService import MetricService
from services.SkinningService import SkinningService


class MetricController:
    """
    Controlador que permite calcular métricas sobre el modelo cargado.
    Se implementa el cálculo y comparación de volumen para ambos algoritmos de Skinning.
    """
    def __init__(self, skinning_service : SkinningService):

        self.metric_service = MetricService()
        self.skinning_service : SkinningService = skinning_service
    
        self.reference_volume = None
        self.current_volumes = {}
        
    def capture_reference_volume(self, model) -> float:
        """
        Captura el volumen del modelo como referencia.
        """     
        # Calcular volumen
        vertices = self.skinning_service.get_cpu_vertices(model, "lbs")
        result = self.metric_service.get_model_volume(vertices,model)
        self.reference_volume = result
  
        return self.reference_volume
    
    def analyze_current_pose(self, model, skinning) -> dict:
        """
        Analiza el volumen en la pose actual.
        """
        
        # Calcular volumen
        vertices = self.skinning_service.get_cpu_vertices(model, skinning)
        volume_result = self.metric_service.get_model_volume(vertices,model)
        
        # Analizar preservación
        preservation = self.metric_service.get_volume_preservation(self.reference_volume, volume_result)
        
        self.current_volumes[skinning] = preservation
        return {
            'algorithm': skinning,
            'volumes': volume_result,
            'preservation': preservation
        }
    
    def compare_algorithms(self,model : GltfModel) -> dict:
        """
        Compara LBS vs DQS en la pose actual.
        """
        
        # Analizar ambos algoritmos
        lbs_result = self.analyze_current_pose(model,'lbs')
        dqs_result = self.analyze_current_pose(model,'dqs')
                
        result = {
            'reference_volume': self.reference_volume,
            'lbs': lbs_result,
            'dqs': dqs_result
        }
        
        # Exportar automáticamente
        self.export_comparison_csv(result)
        
        return result

    def export_comparison_csv(self, result: dict, ):
        """
        Exporta comparación a CSV, agregando filas al archivo existente
        """
        
        ref_vol = result['reference_volume']
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        header = ['algorithm', 'reference_volume', 'final_volume', 'percentage_change', 'timestamp']
        rows = [
            [
                'LBS',
                ref_vol,
                result['lbs']['preservation']['deformed'],
                result['lbs']['preservation']['percentage_change'],
                timestamp
            ],
            [
                'DQS',
                ref_vol,
                result['dqs']['preservation']['deformed'],
                result['dqs']['preservation']['percentage_change'],
                timestamp
            ]
        ]
        # Se guardan los resultados en un archivo csv
        filename = "volume_experiments.csv"
        file_exists = Path(filename).exists()
        with open(filename, 'a', newline='') as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(header)
            writer.writerows(rows)
