"""
¿Qué hace?
- Define la clase abstracta "Storage", que es el contrato o base para cualquier mecanismo
    de persistencia de tareas "Task".
- Especifica dos métodos que deben implementarse en subclases concretas:
    - "load() -> List[Task]": cargar y devolver todas las tareas almacenadas.
    - "save(tasks: Iterable[Task]) -> None": guardar una colección de tareas.

¿Cómo se ocupa POO aquí?
- Abstracción e interfaz:
    - "Storage" no implementa la lógica, sólo declara la forma que deben tener sus métodos.
    - Esto crea un contrato común para diferentes backends como JSON, base de datos, API, etc.
- Polimorfismo:
    - Cualquier clase que herede de "Storage" puede ser usada de forma intercambiable en el
        resto del sistema, siempre que implemente "load" y "save".
- Encapsulamiento de persistencia:
    - El resto de la aplicación no necesita saber cómo se guardan/cargan las tareas,
        sólo interactúa con la interfaz "Storage".
"""

from typing import Iterable, List
from models.task import Task

class Storage:
    def load(self) -> List[Task]:
        raise NotImplementedError

    def save(self, tasks: Iterable[Task]) -> None:
        raise NotImplementedError