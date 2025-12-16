import time
import csv
from pathlib import Path
from services.AnimationService import AnimationService
from services.PerformanceService import PerformanceService
from models.gltf.GltfModel import GltfModel


class TestController:
    """
    Controlador para ejecutar tests de rendimiento automatizados.
    """
    def __init__(self, performance_service : PerformanceService):
        
        # Servicios útiles para la ejecución

        self.performance_service: PerformanceService = performance_service
        self.animation_service: AnimationService = AnimationService()

        # Constantes
        self.modes = ["gpu", "cpu"]
        self.skinnings = ["lbs", "dqs"]
        self.animations = ["single_bone", "all_bones"]
        self.max_test = 8
        self.bone_test_index = 3
        self.fps_duration = 300
        self.all_test_modes = []

        # Estados
        self.current_test = 0
        self.test_running = False
        self.current_skinning = "lbs"
        self.current_mode = "gpu"


        # Resultados de los test
        self.results = {}
        self.setup()
    
    def setup(self) -> None:
        """Configura todas las combinaciones de tests a ejecutar."""
        
        for mode in self.modes:
            for skinning in self.skinnings:
                for animation in self.animations:
                    self.all_test_modes.append((mode, skinning, animation))

    def start_tests(self) -> None:
        """
        Inicia la ejecución automática de todos los tests.
        Los tests se ejecutan secuencialmente.
        """
        self.current_test = 0
        self.test_running = True
        self.results = {}
        self.next_test()
    
    def next_test(self) -> None:
        """Inicia el siguiente test."""
        current_test = self.current_test

        # Condición de término
        if current_test >= self.max_test:
            self.finish_all_tests()
            return
        
        mode, skinning, animation = self.all_test_modes[current_test]

        # 1. Configurar modo y algoritmo
        self.current_mode = mode
        self.current_skinning = skinning


        # 2. Resetear métricas
        self.performance_service.reset()
        
        # 3. Iniciar animación según tipo
        if animation == "single_bone":
            self.animation_service.start_single_bone_rotation(
                bone_index=self.bone_test_index,
                axis='y',
                angle_degrees=90.0,
                duration_frames=self.fps_duration
            )
            
        elif animation == 'all_bones':
            self.animation_service.start_all_bones_rotation(
                axis='y',
                angle_degrees=45.0,
                duration_frames=self.fps_duration
            )
    
    def update(self, model : GltfModel) -> None:
        """
        Actualiza el estado del test.
        Debe ser llamado en cada frame del loop principal.
        """
        # Actualizar animación
        animation_active = self.animation_service.update(model)
        
        # Si la animación terminó, procesar resultados
        if not animation_active:
            self.finish_current_test()
            
            # Pequeña pausa entre tests
            time.sleep(0.2)
            
            self.current_test+=1
            # Avanzar al siguiente test
            self.next_test()
    
    def finish_current_test(self) -> None:

        """Finaliza el test actual y guarda resultados."""
        current_test = self.current_test
        mode, skinning, animation = self.all_test_modes[current_test]        
        
        # Capturar métricas finales
        self.performance_service.capture_snapshot()
        metrics = self.performance_service.get_current_metrics()
        
        # Guardar resultados
        test_name = f"{mode} {skinning} {animation}"
        self.results[test_name] = metrics
        
    def finish_all_tests(self) -> None:
        """Finaliza toda la suite de tests."""
        self.test_running = False
        self.export_csv()
    
    def export_csv(self) -> None:
        """Exporta resultados a CSV, agregando filas al archivo existente."""
        
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        header = ['test_name', 'mode', 'skinning', 'animation', 
                'fps_avg', 'frame_time_ms', 'skinning_time_ms', 'timestamp']
        
        rows = []
        for name, metrics in self.results.items():
            # Parsear nombre del test
            parts = name.split()
            mode = parts[0]
            skinning = parts[1]
            animation = parts[2]
            
            row = [
                name,
                mode,
                skinning,
                animation,
                metrics['fps']['average'],
                metrics['frame_time_ms']['average'],
                metrics.get('skinning_time_ms', {}).get('average', 0),
                timestamp
            ]
            rows.append(row)
        
        # Se escribe en el archivo de resultados
        filename = "performance_experiments.csv"
        file_exists = Path(filename).exists()
        with open(filename, 'a', newline='') as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(header)
            writer.writerows(rows)

    def stop(self, model) -> None:
        """Detiene el test en ejecución."""
        self.test_running = False
        self.animation_service.stop(model)
        model.skeleton.reset_to_bind_pose()
