"""
¿Qué hace?
- Implementa la clase "JSONFileStorage", una subclase concreta de "Storage" que persiste tareas "Task" en un archivo JSON.
- Funcionalidad:
    - "__init__": recibe la ruta del archivo, la normaliza "expanduser" y crea directorios si no existen.
    - "load": lee el archivo JSON si es que existe, decodifica su contenido y convierte cada elemento en una instancia de "Task" usando "Task.from_dict".
    - "save": convierte las tareas en listas de diccionarios "to_dict" y las guarda en formato JSON indentado.

¿Cómo se ocupa POO aquí?
- Herencia:
    - "JSONFileStorage" hereda de "Storage" y por tanto implementa los métodos abstractos "load" y "save".
- Composición:
    - Utiliza la clase "Task" para reconstruir objetos completos desde datos crudos "from_dict", integrando la lógica de conversión en un solo punto.
- Encapsulamiento:
    - El manejo de rutas, creación de carpetas, lectura/escritura de JSON y validaciones quedan ocultos dentro de la clase.
    - Esto aísla a la aplicación de los detalles de almacenamiento, permitiendo cambiar el backend (por ejemplo, a base de datos) sin modificar el resto del código.
- Manejo de errores:
    - Captura "json.JSONDecodeError" para detectar archivos corruptos y reportar un error claro.
"""

import json
from pathlib import Path
from typing import Iterable, List
from models.task import Task
from .base import Storage

class JSONFileStorage(Storage):
    def __init__(self, path: Path):
        self.path = Path(path).expanduser()
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def load(self) -> List[Task]:
        if not self.path.exists():
            return []
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            return [Task.from_dict(item) for item in data]
        except json.JSONDecodeError:
            raise RuntimeError(f"El archivo {self.path} está corrupto o no es JSON válido.")

    def save(self, tasks: Iterable[Task]) -> None:
        data = [t.to_dict() for t in tasks]
        self.path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")