"""
¿Qué hace?
- Define dos enumeraciones o subclases de "Enum" para modelar valores finitos y semánticos del dominio:
    - "Priority": niveles LOW, MEDIUM, HIGH asociados a enteros.
    - "Status": estados textuales PENDING y DONE.
- Incluye un método de utilidad "Priority.from_str(...)" que convierte cadenas del usuario
    a un miembro válido de la enumeración, normalizando mayúsculas y validando el valor.

¿Cómo se usa POO aquí?
- Clases y herencia: "Priority" y "Status" heredan de "Enum", aprovechando el
    comportamiento de enumeraciones.
- Encapsulamiento de reglas del dominio: los posibles valores de prioridad/estado
quedan encapsulados dentro de sus clases, evitando “strings mágicos” dispersos.
- Método de clase factory: "from_str" es un "@classmethod" que actúa como constructor
    alterno, centralizando la lógica de creación/validación desde texto y elevando un "ValueError"
    ante entradas inválidas.
- Tipado y legibilidad: al usar enums, el código que consume estas clases trabaja con
    tipos explícitos, lo que mejora autocompletado, validación y
    reduce errores de tipeo.
"""

from enum import Enum

class Priority(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3

    @classmethod
    def from_str(cls, s: str) -> "Priority":
        try:
            return cls[s.upper()]
        except KeyError:
            raise ValueError(f"Prioridad inválida: {s}. Usa LOW, MEDIUM o HIGH.")

class Status(Enum):
    PENDING = "PENDING"
    DONE = "DONE"