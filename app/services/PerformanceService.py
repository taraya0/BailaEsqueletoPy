import time
import numpy as np
from collections import deque
from typing import Dict

class PerformanceService:
    """
    Sistema de métricas de rendimiento para skinning.
    Captura FPS y tiempos de skinning.
    """
    def __init__(self, window_size: int = 60):
        # Tamaño de ventana para promedios (frames)
        self.window_size = window_size
        
        # Métricas por frame
        self.frame_times = deque(maxlen=window_size)
        self.skinning_times = deque(maxlen=window_size)
        
        # Timestamps
        self.last_frame_time = time.perf_counter()
        self.skinning_start = None
        
        # Contadores
        self.frame_count = 0
        self.total_frames = 0
        
        # Estado actual
        self.current_mode = "unknown"
        self.current_algorithm = "unknown"
        
        # Historial para análisis
        self.history = {
            'gpu_lbs': [],
            'gpu_dqs': [],
            'cpu_lbs': [],
            'cpu_dqs': []
        }
    
    def start_frame(self):
        """Marca el inicio de un frame"""
        current_time = time.perf_counter()
        frame_time = current_time - self.last_frame_time
        self.frame_times.append(frame_time)
        self.last_frame_time = current_time
        self.frame_count += 1
        self.total_frames += 1
    
    def start_skinning(self):
        """Marca el inicio del skinning"""
        self.skinning_start = time.perf_counter()
    
    def end_skinning(self):
        """Marca el fin del skinning"""
        if self.skinning_start is not None:
            elapsed = time.perf_counter() - self.skinning_start
            self.skinning_times.append(elapsed)
            self.skinning_start = None
    
    def set_mode(self, mode: str, algorithm: str):
        """Actualiza el modo y algoritmo actual"""
        self.current_mode = mode
        self.current_algorithm = algorithm
    
    def get_current_metrics(self) -> Dict:
        """Obtiene métricas actuales (ventana deslizante)"""
        if len(self.frame_times) == 0:
            return self._empty_metrics()
        
        frame_times_arr = np.array(self.frame_times)
        
        metrics = {
            'fps': {
                'average': 1.0 / np.mean(frame_times_arr) if np.mean(frame_times_arr) > 0 else 0,
            },
            'frame_time_ms': {
                'average': np.mean(frame_times_arr) * 1000,
                'min': np.min(frame_times_arr) * 1000,
                'max': np.max(frame_times_arr) * 1000,
                'std': np.std(frame_times_arr) * 1000,
            }
        }
        
        # Agregar skinning time si hay datos
        if len(self.skinning_times) > 0:
            skinning_arr = np.array(self.skinning_times)
            metrics['skinning_time_ms'] = {
                'average': np.mean(skinning_arr) * 1000,
                'min': np.min(skinning_arr) * 1000,
                'max': np.max(skinning_arr) * 1000,
                'std': np.std(skinning_arr) * 1000,
            }
        
        metrics['mode'] = self.current_mode
        metrics['algorithm'] = self.current_algorithm
        metrics['total_frames'] = self.total_frames
        
        return metrics
    
    def _empty_metrics(self) -> Dict:
        """Retorna métricas vacías"""
        return {
            'fps': {'average': 0},
            'frame_time_ms': {'average': 0, 'min': 0, 'max': 0, 'std': 0},
            'mode': self.current_mode,
            'algorithm': self.current_algorithm,
            'total_frames': self.total_frames
        }
    
    def capture_snapshot(self):
        """Captura snapshot de métricas para el modo/algoritmo actual"""
        metrics = self.get_current_metrics()
        key = f"{self.current_mode}_{self.current_algorithm}"
        
        if key in self.history:
            self.history[key].append({
                'timestamp': time.time(),
                'metrics': metrics.copy()
            })
    
    def reset(self):
        """Resetea contadores (mantiene historial)"""
        self.frame_times.clear()
        self.skinning_times.clear()
        self.frame_count = 0