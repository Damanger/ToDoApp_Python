"""
¿Qué hace?
- Implementa la clase "TaskManager", que centraliza toda la lógica de negocio para gestionar tareas "Task".
- Funcionalidad:
    - Crea, lee, actualiza, elimina tareas, conocido como CRUD.
    - Marca tareas como hechas "mark_done" o reabre tareas "reopen".
    - Lista tareas con múltiples filtros: estado "Status", prioridad "Priority", etiqueta, fecha de vencimiento, etc.
    - Ordena resultados según fecha de creación, vencimiento o prioridad.
    - Persiste cambios automáticamente llamando a "_persist" después de cada operación.

¿Cómo se ocupa POO aquí?
- Encapsulamiento:
    - La gestión de tareas está aislada dentro de "TaskManager", evitando que otras partes del programa manipulen directamente la colección "_tasks".
    - "_persist" es un método interno que asegura que siempre se guarde el estado actualizado.
- Composición:
    - "TaskManager" recibe en el constructor "__init__" un objeto "Storage" ya sea cualquier clase que implemente "load" y "save" para manejar la persistencia.
    - Esto permite cambiar el tipo de almacenamiento JSON, base de datos, etc., sin modificar la lógica del administrador.
- Abstracción:
    - El resto de la aplicación no necesita saber cómo se guardan las tareas, solo usa los métodos de "TaskManager".
- Polimorfismo:
    - "storage" puede ser cualquier implementación concreta de "Storage".
- Relación entre objetos:
    - Trabaja con instancias de "Task", aprovechando sus métodos "complete", "reopen" y propiedades "due_date", "priority", etc., en vez de manipular datos crudos.
"""

from typing import Dict, List, Optional, Iterable
from datetime import date

from models.task import Task
from models.enums import Priority, Status
from storage.base import Storage

class TaskManager:
    def __init__(self, storage: Storage):
        self.storage = storage
        self._tasks: Dict[str, Task] = {t.id: t for t in self.storage.load()}

    def add(self, title: str, description: str = "", priority: Priority = Priority.MEDIUM,
            due_date: Optional[date] = None, tags: Optional[List[str]] = None) -> Task:
        task = Task(title=title, description=description, priority=priority, due_date=due_date, tags=tags or [])
        self._tasks[task.id] = task
        self._persist()
        return task

    def get(self, task_id: str) -> Task:
        if task_id not in self._tasks:
            raise KeyError(f"No existe tarea con id {task_id}")
        return self._tasks[task_id]

    def update(self, task_id: str, **fields) -> Task:
        t = self.get(task_id)
        for k, v in fields.items():
            if hasattr(t, k):
                setattr(t, k, v)
        self._persist()
        return t

    def delete(self, task_id: str) -> None:
        if task_id in self._tasks:
            del self._tasks[task_id]
            self._persist()
        else:
            raise KeyError(f"No existe tarea con id {task_id}")

    def mark_done(self, task_id: str) -> Task:
        t = self.get(task_id)
        t.complete()
        self._persist()
        return t

    def reopen(self, task_id: str) -> Task:
        t = self.get(task_id)
        t.reopen()
        self._persist()
        return t

    def list(self,
             status: Optional[Status] = None,
             priority: Optional[Priority] = None,
             tag: Optional[str] = None,
             due_before: Optional[date] = None,
             due_after: Optional[date] = None,
             sort_by: str = "created",
             reverse: bool = False,
             ) -> List[Task]:
        items = list(self._tasks.values())
        if status:
            items = [t for t in items if t.status is status]
        if priority:
            items = [t for t in items if t.priority is priority]
        if tag:
            items = [t for t in items if tag in t.tags]
        if due_before:
            items = [t for t in items if t.due_date and t.due_date <= due_before]
        if due_after:
            items = [t for t in items if t.due_date and t.due_date >= due_after]

        def key(t: Task):
            if sort_by == "due":
                return (t.due_date or date.max, -t.priority.value)
            if sort_by == "priority":
                return (-t.priority.value, t.due_date or date.max)
            return (t.created_at,)

        items.sort(key=key, reverse=reverse)
        return items

    def _persist(self) -> None:
        self.storage.save(self._tasks.values())