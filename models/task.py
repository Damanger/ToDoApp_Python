"""
¿Qué hace?
- Define la entidad de dominio "Task" con sus datos y comportamiento:
    - Atributos: título, descripción, prioridad, fecha límite, etiquetas, id único,
        estado, marcas de tiempo de creación y de completado.
    - Comportamiento: "complete()" es para marcar como hecha, "reopen()" para reabrir,
        "is_overdue" para la propiedad calculada para saber si está vencida.
    - Serialización: "to_dict()" y "from_dict()" para guardar o cargar desde almacenamiento.

¿Cómo se ocupa POO aquí?
- Clase como modelo del dominio: "Task" encapsula datos y reglas de negocio de una
    tarea.
- Dataclass: "@dataclass(slots=True)" genera "__init__", "__repr__", comparaciones,
    y con "slots" mejora uso de memoria y evita atributos dinámicos accidentales.
- Estados y enums: usa "Priority" y "Status" composición para dar un tipo y restringir
    valores válidos.
- Identidad y fábricas:
    - "id" se genera por defecto con "uuid4().hex", cada Task tiene identidad única.
    - "from_dict" es un constructor alterno ("@classmethod") que centraliza la
        reconstrucción tipada enums o fechas desde datos crudos.
- Encapsulamiento del comportamiento:
    - "complete()" y "reopen()" mutan estado de forma controlada y coherente.
    - "is_overdue" como propiedad expone una regla de negocio calculada sin
        duplicar lógica en otros módulos.
"""

from __future__ import annotations
from dataclasses import dataclass, field, asdict
from datetime import datetime, date
from typing import Optional, List, Dict
import uuid

from .enums import Priority, Status

@dataclass(slots=True)
class Task:
    title: str
    description: str = ""
    priority: Priority = Priority.MEDIUM
    due_date: Optional[date] = None
    tags: List[str] = field(default_factory=list)
    id: str = field(default_factory=lambda: uuid.uuid4().hex)
    status: Status = Status.PENDING
    created_at: datetime = field(default_factory=lambda: datetime.now().astimezone())
    completed_at: Optional[datetime] = None

    def complete(self) -> None:
        if self.status is Status.DONE:
            return
        self.status = Status.DONE
        self.completed_at = datetime.now().astimezone()

    def reopen(self) -> None:
        if self.status is Status.PENDING:
            return
        self.status = Status.PENDING
        self.completed_at = None

    @property
    def is_overdue(self) -> bool:
        return self.status is Status.PENDING and self.due_date is not None and date.today() > self.due_date

    def to_dict(self) -> Dict:
        d = asdict(self)
        d["priority"] = self.priority.name
        d["status"] = self.status.value
        d["created_at"] = self.created_at.isoformat()
        d["completed_at"] = self.completed_at.isoformat() if self.completed_at else None
        d["due_date"] = self.due_date.isoformat() if self.due_date else None
        return d

    @classmethod
    def from_dict(cls, d: Dict) -> "Task":
        from datetime import datetime, date
        return cls(
            id=d.get("id"),
            title=d["title"],
            description=d.get("description", ""),
            priority=Priority.from_str(d.get("priority", "MEDIUM")),
            due_date=date.fromisoformat(d["due_date"]) if d.get("due_date") else None,
            tags=d.get("tags", []),
            status=Status(d.get("status", "PENDING")),
            created_at=datetime.fromisoformat(d["created_at"]) if d.get("created_at") else datetime.now().astimezone(),
            completed_at=datetime.fromisoformat(d["completed_at"]) if d.get("completed_at") else None,
        )