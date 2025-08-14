"""
¿Qué hace?
- Define "TaskDialog", una ventana modal o subclase de "tk.Toplevel" usada para crear o editar una tarea.
- Presenta campos de entrada para:
    - Título, descripción Textarea, prioridad Combobox con valores de "Priority",
        fecha de vencimiento por año-mes-día y etiquetas separadas por comas.
- Botones:
    - Cancelar: cierra el diálogo sin cambios.
    - Guardar: construye un diccionario con los valores capturados y lo deja en "self.result";
        luego cierra el diálogo. Si existe "icons/save.png", lo usa como ícono del botón.
- Bloquea la interacción con la ventana principal "grab_set" hasta que el usuario termine de usar el modal,
    y se asegura de enfocarse y comportarse como diálogo con "transient", "protocol".

¿Cómo se ocupa POO aquí?
- Herencia:
    - "TaskDialog" hereda de "tk.Toplevel", especializando una ventana para el caso de uso “editar o crear tarea”.
- Encapsulamiento:
    - La lógica de UI o validación mínima y la recolección de datos viven dentro de la clase.
    - La comunicación con el exterior es limpia: al cerrar, el diálogo expone un único resultado
        "self.result" que la ventana principal puede leer, no se comparten variables globales.
- Composición:
    - Usa la entidad de dominio "Task" para prellenar los campos.
    - Integra "Priority" enum en la UI con un Combobox tipado que evita strings libres.
    - Opcionalmente compone un recurso gráfico "PhotoImage" si el ícono existe.
"""

import tkinter as tk
from tkinter import ttk
from typing import Optional
from pathlib import Path
from PIL import Image, ImageTk

from models.task import Task
from models.enums import Priority

class TaskDialog(tk.Toplevel):
    def __init__(self, master, task: Optional[Task] = None):
        super().__init__(master)
        self.title("Tarea")
        self.resizable(False, False)
        self.result = None

        self.columnconfigure(1, weight=1)

        ttk.Label(self, text="Título:").grid(row=0, column=0, sticky=tk.W, padx=10, pady=8)
        self.title_var = tk.StringVar(value=task.title if task else "")
        ttk.Entry(self, width=40, textvariable=self.title_var).grid(row=0, column=1, sticky=tk.EW, padx=10, pady=8)

        ttk.Label(self, text="Descripción:").grid(row=1, column=0, sticky=tk.NW, padx=10, pady=8)
        self.desc = tk.Text(self, width=40, height=5)
        if task and task.description:
            self.desc.insert("1.0", task.description)
        self.desc.grid(row=1, column=1, sticky=tk.EW, padx=10, pady=8)

        ttk.Label(self, text="Prioridad:").grid(row=2, column=0, sticky=tk.W, padx=10, pady=8)
        self.prio_var = tk.StringVar(value=(task.priority.name if task else "MEDIUM"))
        ttk.Combobox(self, state="readonly", textvariable=self.prio_var, values=[p.name for p in Priority]).grid(row=2, column=1, sticky=tk.W, padx=10, pady=8)

        ttk.Label(self, text="Vence (YYYY-MM-DD):").grid(row=3, column=0, sticky=tk.W, padx=10, pady=8)
        self.due_var = tk.StringVar(value=(task.due_date.isoformat() if task and task.due_date else ""))
        ttk.Entry(self, width=20, textvariable=self.due_var).grid(row=3, column=1, sticky=tk.W, padx=10, pady=8)

        ttk.Label(self, text="Etiquetas (coma):").grid(row=4, column=0, sticky=tk.W, padx=10, pady=8)
        self.tags_var = tk.StringVar(value=(",".join(task.tags) if task else ""))
        ttk.Entry(self, width=40, textvariable=self.tags_var).grid(row=4, column=1, sticky=tk.EW, padx=10, pady=8)

        btns = ttk.Frame(self)
        btns.grid(row=5, column=0, columnspan=2, sticky=tk.E, padx=10, pady=10)
        ttk.Button(btns, text="Cancelar", command=self.destroy).pack(side=tk.RIGHT)

        icon_path = Path("icons/save.png")
        if icon_path.exists():
            save_img = Image.open(icon_path).resize((16, 16), Image.LANCZOS)
            self.save_icon = ImageTk.PhotoImage(save_img)
            ttk.Button(btns, text="Guardar", image=self.save_icon, compound="left", command=self._on_ok).pack(side=tk.RIGHT, padx=6)
        else:
            ttk.Button(btns, text="Guardar", command=self._on_ok).pack(side=tk.RIGHT, padx=6)

        self.grab_set()
        self.transient(master)
        self.protocol("WM_DELETE_WINDOW", self.destroy)
        self.wait_visibility()
        self.focus()

    def _on_ok(self):
        title = self.title_var.get().strip()
        if not title:
            return
        raw_due = self.due_var.get().strip()
        self.result = {
            "title": title,
            "description": self.desc.get("1.0", tk.END).strip(),
            "priority": self.prio_var.get(),
            "due": raw_due,
            "tags": self.tags_var.get().strip(),
        }
        self.destroy()