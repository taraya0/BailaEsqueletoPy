import struct
import numpy as np
import numpy.typing as npt
from typing import Dict, Any, Tuple, List, Union


def get_format_spec(expected_type: str, component_type: int) -> Dict[str, Union[int, str]]:
    """
    Calcula las especificaciones de formato y tamaño de paso (stride) 
    necesarias para desempaquetar datos binarios glTF usando struct.
    """
    
    # Componentes por tipo (glTF TYPE)
    type_components = {
        'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4,
        'MAT2': 4, 'MAT3': 9, 'MAT4': 16,
    }
    
    # Formato struct por componentType (glTF Component Type ID)
    # Valor: (carácter de formato struct, tamaño en bytes)
    component_formats = {
        5120: ('b', 1),  # BYTE (int8)
        5121: ('B', 1),  # UNSIGNED_BYTE (uint8)
        5122: ('h', 2),  # SHORT (int16)
        5123: ('H', 2),  # UNSIGNED_SHORT (uint16)
        5125: ('I', 4),  # UNSIGNED_INT (uint32)
        5126: ('f', 4),  # FLOAT (float32)
    }
    
    fmt_char, component_size = component_formats[component_type]
    num_components = type_components[expected_type]
    
    # '<' indica little-endian (el estándar en glTF)
    format_string = '<' + fmt_char * num_components 
    stride = component_size * num_components
    
    return {
        "stride": stride,
        "format": format_string,
        "item_size": stride # Se asume que item_size es igual al stride del formato
    }

def extract_accessor_data(gltf, buffer_data: bytes, 
                          accessor_index: int) -> List[Tuple]:
    """
    Extrae y decodifica los datos binarios de un Accessor glTF específico 
    utilizando 'struct.unpack'.

    Combina los offsets del BufferView y del Accessor para localizar los datos 
    y luego los desempaqueta secuencialmente.
    """
    accessor = gltf.accessors[accessor_index]
    buffer_view = gltf.bufferViews[accessor.bufferView]
    
    # Calcular el offset total en el buffer_data
    offset = (buffer_view.byteOffset or 0) + (accessor.byteOffset or 0)
    
    actual_type = accessor.type
    format_spec = get_format_spec(actual_type, accessor.componentType)
    
    # Usar el byteStride del BufferView si está definido; de lo contrario, usar el stride calculado.
    stride = buffer_view.byteStride or format_spec["stride"]
    item_size = format_spec["item_size"] # Tamaño de los datos a leer para cada ítem
    
    result = []
    for i in range(accessor.count):
        # Calcular el desplazamiento para el ítem actual
        item_offset = offset + i * stride
        
        # Desempaquetar el bloque de bytes del tamaño correcto
        item_data = struct.unpack(
            format_spec["format"],
            buffer_data[item_offset:item_offset + item_size]
        )
        result.append(item_data)
    
    return result


def read_accessor(gltf, 
                  buffer_data: bytes, 
                  accessor_idx: int) -> npt.NDArray[Any]:
    """
    Lee datos de un Accessor glTF, los decodifica y los retorna como un arreglo NumPy.
    """
    accessor = gltf.accessors[accessor_idx]
    
    # 1. Extraer datos binarios decodificados
    data_list = extract_accessor_data(gltf, buffer_data, accessor_idx)
    
    # 2. Conversión inicial a numpy
    if accessor.type == 'SCALAR':
        # Si es escalar, el resultado es [v1, v2, v3, ...]
        data = np.array([item[0] for item in data_list])
    else:
        # Si es vector o matriz, el resultado es [[v1x, v1y, ...], [v2x, v2y, ...], ...]
        data = np.array(data_list)
    
    # 3. Determinar el dtype final de NumPy
    # Mapeo del ID de componentType al dtype de NumPy
    component_dtypes = {
        5120: np.int8, 
        5121: np.uint8, 
        5122: np.int16,
        5123: np.uint16,
        5125: np.uint32,
        5126: np.float32,
    }
    
    dtype = component_dtypes.get(accessor.componentType, np.float32)
    
    # 4. Retornar el arreglo con el tipo de dato final garantizado
    return data.astype(dtype)