"""
¿Qué hace?
- Implementa la aplicación GUI con Tkinter que es la ventana principal para gestionar tareas.
- Carga iconos PNG usando Pillow desde una carpeta de recursos que funciona tanto en modo
    desarrollo como empaquetado con PyInstaller usando "resource_path" y "_MEIPASS".
- Define estilos o temas como claro u oscuro y pinta un layout con:
    - Barra de encabezado ya sea título, botón Nuevo, botón Tema.
    - Panel de filtros por estado, prioridad, etiqueta, orden y botón Aplicar.
    - Tabla "Treeview" con columnas de ID, título, estado, prioridad, vence, etiquetas.
    - Barra de acciones como Editar, Hecha, Reabrir, Eliminar, Refrescar.
    - Barra de estado con totales de pendientes o hechas.
- Integra el diálogo modal "TaskDialog" para crear o editar tareas.
- Muestra estilos por filas como alternadas, vencidas, por prioridad mediante “tags”.

¿Cómo se ocupa POO aquí?
- Clases que encapsulan responsabilidades:
    - "ThemeManager": encapsula la lógica de tema o estilos ttk. Aplica una paleta y mapea
        colores a widgets; así separa claramente la presentación del resto de la lógica.
    - "ToDoApp (tk.Tk)": es la clase principal de la UI. Orquesta la creación de
        widgets, maneja eventos callbacks y coordina con la capa de negocio.
- Composición:
    - "ToDoApp" compone un "TaskManager" que es la capa de negocio y lo usa para persistir y
        consultar tareas. La UI no conoce el detalle de persistencia delega en "TaskManager".
    - "ToDoApp" compone íconos "ImageTk.PhotoImage" cargados por "_load_icons()" y los
        asocia a botones, también compone el diálogo "TaskDialog" para alta o edición.
- Abstracción y separación de capas:
    - La vista Tkinter se mantiene separada del dominio "Task", "Priority", "Status" y
        del almacenamiento vía "TaskManager" hacia "Storage". Cada clase cumple un rol claro.
- Polimorfismo:
    - "TaskManager" trabaja contra la interfaz "Storage"; "ToDoApp" no necesita saber si el
        almacenamiento es JSON u otro backend. Puede variarse sin tocar la GUI.
- Encapsulamiento de comportamiento de UI:
    - Métodos como "_on_add", "_on_edit", "_on_done", "_on_reopen", "_on_delete" encapsulan
        acciones de usuario y mantienen el estado de la vista sincronizado con el modelo
        "_load_tasks" refresca la tabla y recalcula totales.
    - "_toggle_theme" encapsula el cambio de tema y reaplica “tags” de la tabla.
- Utilidades para portabilidad:
    - "resource_path()" abstrae la ruta de recursos íconos para que funcione igual al
        ejecutar con Python o dentro de un ".app" de PyInstaller usando "sys._MEIPASS".
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from pathlib import Path
from typing import Optional, Dict
from PIL import Image, ImageTk

from models.enums import Priority, Status
from services.task_manager import TaskManager
from storage.json_storage import JSONFileStorage
from .views import TaskDialog

DEFAULT_DB = Path("~/.todo_oop.json")
ICONS_DIR = Path("icons")

import sys
from pathlib import Path

def resource_path(rel: str | Path) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[1]))
    return base / rel

ICONS_DIR = resource_path("gui/icons")

class ThemeManager:
    """Aplicador de tema claro/oscuro y estilos ttk."""
    def __init__(self, root: tk.Tk):
        self.root = root
        self.style = ttk.Style(root)
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass
        self.current = "light"
        self.palettes = {
            "light": {
                "bg": "#f6f7fb",
                "fg": "#1f2937",
                "muted": "#6b7280",
                "card": "#ffffff",
                "line": "#e5e7eb",
                "accent": "#2563eb",
                "danger": "#b00020",
                "success": "#0f766e",
                "row_alt": "#f3f4f6",
                "tag_high": "#fee2e2",
                "tag_med":  "#fef3c7",
                "tag_low":  "#dcfce7",
            },
            "dark": {
                "bg": "#0b1220",
                "fg": "#e5e7eb",
                "muted": "#9ca3af",
                "card": "#111827",
                "line": "#1f2937",
                "accent": "#60a5fa",
                "danger": "#f87171",
                "success": "#34d399",
                "row_alt": "#0f172a",
                "tag_high": "#7f1d1d",
                "tag_med":  "#7c2d12",
                "tag_low":  "#064e3b",
            },
        }
        self.apply("light")

    def apply(self, name: str):
        self.current = name
        p = self.palettes[name]
        self.root.configure(bg=p["bg"])

        self.style.configure("TFrame", background=p["bg"]) 
        self.style.configure("Card.TFrame", background=p["card"], relief="flat")
        self.style.configure("TLabel", background=p["bg"], foreground=p["fg"]) 
        self.style.configure("Muted.TLabel", background=p["bg"], foreground=p["muted"]) 
        
        self.style.configure("TButton", padding=8)
        self.style.configure("Accent.TButton", padding=8)
        self.style.map("Accent.TButton",
                       foreground=[("!disabled", p["card"])],
                       background=[("!disabled", p["accent"]), ("pressed", p["accent"])])
        
        self.style.configure(
            "Treeview",
            background=p["card"], fieldbackground=p["card"],
            foreground=p["fg"], bordercolor=p["line"], borderwidth=0
        )
        self.style.configure(
            "Treeview.Heading",
            background=p["card"], foreground=p["muted"], borderwidth=0
        )
        self.style.map("Treeview",
            background=[("selected", p["accent"])],
            foreground=[("selected", p["card"])]
        )

class ToDoApp(tk.Tk):
    def __init__(self, db_path: Path | None = None):
        super().__init__()
        self.title("ToDo OOP — GUI")
        self.geometry("980x600")
        self.minsize(860, 520)

        self.theme = ThemeManager(self)
        self.icons: Dict[str, Optional[ImageTk.PhotoImage]] = {}
        self._load_icons()

        storage = JSONFileStorage(db_path or DEFAULT_DB)
        self.manager = TaskManager(storage)

        self._build_ui()
        self._load_tasks()

    def _load_icons(self):
        """Carga PNGs desde ./icons, con caída elegante si faltan."""
        def load(name: str, size=(16, 16)):
            path = ICONS_DIR / f"{name}.png"
            if path.exists():
                img = Image.open(path).convert("RGBA").resize(size, Image.LANCZOS)
                return ImageTk.PhotoImage(img)
            return None
        for key in ["add", "edit", "done", "reopen", "delete", "refresh", "theme", "apply", "new"]:
            self.icons[key] = load(key)

    def _build_ui(self):
        
        header = ttk.Frame(self, padding=(14, 12))
        header.pack(fill=tk.X)
        ttk.Label(header, text="Mis tareas", font=("SF Pro Text", 16, "bold")).pack(side=tk.LEFT)
        ttk.Label(header, text="POO • Python", style="Muted.TLabel").pack(side=tk.LEFT, padx=(8,0))

        btn_new_kwargs = {"text": "Nuevo", "style": "Accent.TButton", "command": self._on_add}
        if self.icons.get("add"):
            btn_new_kwargs.update(image=self.icons["add"], compound="left")
        ttk.Button(header, **btn_new_kwargs).pack(side=tk.RIGHT)

        btn_theme_kwargs = {"text": "Tema", "command": self._toggle_theme}
        if self.icons.get("theme"):
            btn_theme_kwargs.update(image=self.icons["theme"], compound="left")
        ttk.Button(header, **btn_theme_kwargs).pack(side=tk.RIGHT, padx=(0,8))

        card = ttk.Frame(self, style="Card.TFrame", padding=12)
        card.pack(fill=tk.X, padx=14)

        self.status_var = tk.StringVar(value="ALL")
        self.priority_var = tk.StringVar(value="ALL")
        self.tag_var = tk.StringVar()
        self.sort_var = tk.StringVar(value="due")

        ttk.Label(card, text="Estado").grid(row=0, column=0, sticky=tk.W)
        ttk.Combobox(card, state="readonly", width=12, textvariable=self.status_var,
                     values=["ALL"] + [s.name for s in Status]).grid(row=1, column=0, sticky=tk.W, padx=(0,12))

        ttk.Label(card, text="Prioridad").grid(row=0, column=1, sticky=tk.W)
        ttk.Combobox(card, state="readonly", width=12, textvariable=self.priority_var,
                     values=["ALL"] + [p.name for p in Priority]).grid(row=1, column=1, sticky=tk.W, padx=(0,12))

        ttk.Label(card, text="Etiqueta").grid(row=0, column=2, sticky=tk.W)
        ttk.Entry(card, width=16, textvariable=self.tag_var).grid(row=1, column=2, sticky=tk.W, padx=(0,12))

        ttk.Label(card, text="Ordenar por").grid(row=0, column=3, sticky=tk.W)
        ttk.Combobox(card, state="readonly", width=12, textvariable=self.sort_var,
                     values=["created", "due", "priority"]).grid(row=1, column=3, sticky=tk.W, padx=(0,12))

        apply_kwargs = {"text": "Aplicar", "command": self._load_tasks}
        if self.icons.get("apply"):
            apply_kwargs.update(image=self.icons["apply"], compound="left")
        ttk.Button(card, **apply_kwargs).grid(row=1, column=4, sticky=tk.W)

        table_card = ttk.Frame(self, style="Card.TFrame", padding=(12, 10))
        table_card.pack(fill=tk.BOTH, expand=True, padx=14, pady=12)

        cols = ("id", "title", "status", "priority", "due", "tags")
        self.tree = ttk.Treeview(table_card, columns=cols, show="headings", selectmode="browse")
        self.tree.heading("id", text="ID")
        self.tree.heading("title", text="Título")
        self.tree.heading("status", text="Estado")
        self.tree.heading("priority", text="Prioridad")
        self.tree.heading("due", text="Vence")
        self.tree.heading("tags", text="Etiquetas")

        self.tree.column("id", width=90, anchor=tk.W)
        self.tree.column("title", width=380, anchor=tk.W)
        self.tree.column("status", width=100, anchor=tk.CENTER)
        self.tree.column("priority", width=100, anchor=tk.CENTER)
        self.tree.column("due", width=110, anchor=tk.CENTER)
        self.tree.column("tags", width=160, anchor=tk.W)

        self.tree.pack(fill=tk.BOTH, expand=True)

        pal = self.theme.palettes[self.theme.current]
        self.tree.tag_configure("alt", background=pal["row_alt"])  
        self.tree.tag_configure("overdue", foreground=pal["danger"]) 
        self.tree.tag_configure("done", foreground=self.theme.palettes[self.theme.current]["muted"]) 
        self.tree.tag_configure("prio_high", background=pal["tag_high"]) 
        self.tree.tag_configure("prio_med",  background=pal["tag_med"]) 
        self.tree.tag_configure("prio_low",  background=pal["tag_low"]) 

        actions = ttk.Frame(self, padding=(14, 0))
        actions.pack(fill=tk.X, pady=(6, 12))

        def btn(container, text, icon_key, cmd):
            kw = {"text": text, "command": cmd}
            if self.icons.get(icon_key):
                kw.update(image=self.icons[icon_key], compound="left")
            ttk.Button(container, **kw).pack(side=tk.LEFT, padx=6)

        btn(actions, "Editar",   "edit",   self._on_edit)
        btn(actions, "Hecha",    "done",   self._on_done)
        btn(actions, "Reabrir",  "reopen", self._on_reopen)
        btn(actions, "Eliminar", "delete", self._on_delete)

        kw_refresh = {"text": "Refrescar", "command": self._load_tasks}
        if self.icons.get("refresh"):
            kw_refresh.update(image=self.icons["refresh"], compound="left")
        ttk.Button(actions, **kw_refresh).pack(side=tk.RIGHT)

        self.statusbar = ttk.Label(self, style="Muted.TLabel", anchor=tk.W, padding=(14, 6))
        self.statusbar.pack(fill=tk.X)

        self.tree.bind("<Double-1>", lambda e: self._on_edit())

    def _toggle_theme(self):
        new = "dark" if self.theme.current == "light" else "light"
        self.theme.apply(new)
        
        pal = self.theme.palettes[self.theme.current]
        self.tree.tag_configure("alt", background=pal["row_alt"])  
        self.tree.tag_configure("overdue", foreground=pal["danger"]) 
        self.tree.tag_configure("done", foreground=self.theme.palettes[self.theme.current]["muted"]) 
        self.tree.tag_configure("prio_high", background=pal["tag_high"]) 
        self.tree.tag_configure("prio_med",  background=pal["tag_med"]) 
        self.tree.tag_configure("prio_low",  background=pal["tag_low"]) 

    def _selected_task_id(self) -> str | None:
        item = self.tree.selection()
        if not item:
            return None
        return self.tree.item(item[0], "values")[0]

    def _filters(self):
        status = None if self.status_var.get() == "ALL" else Status[self.status_var.get()]
        priority = None if self.priority_var.get() == "ALL" else Priority[self.priority_var.get()]
        tag = self.tag_var.get().strip() or None
        sort_by = self.sort_var.get()
        return dict(status=status, priority=priority, tag=tag, sort_by=sort_by)

    def _load_tasks(self):
        for i in self.tree.get_children():
            self.tree.delete(i)

        tasks = self.manager.list(**self._filters())
        count_all = len(tasks)
        count_done = len([t for t in tasks if t.status is Status.DONE])
        count_pending = count_all - count_done

        for idx, t in enumerate(tasks):
            due = t.due_date.isoformat() if t.due_date else "-"
            row = (t.id[:8], t.title, t.status.value, t.priority.name, due, ",".join(t.tags) or "-")
            tags = []
            if idx % 2 == 1: tags.append("alt")
            if t.is_overdue:  tags.append("overdue")
            if t.status is Status.DONE: tags.append("done")
            if t.priority is Priority.HIGH:   tags.append("prio_high")
            elif t.priority is Priority.MEDIUM: tags.append("prio_med")
            else: tags.append("prio_low")
            self.tree.insert("", tk.END, values=row, tags=tuple(tags))

        self.statusbar.configure(text=f"Total: {count_all} • Pendientes: {count_pending} • Hechas: {count_done}")

    def _on_add(self):
        dialog = TaskDialog(self)
        self.wait_window(dialog)
        if not dialog.result:
            return
        try:
            due = _parse_date(dialog.result.get("due"))
        except ValueError:
            return messagebox.showerror("Fecha inválida", "Usa formato YYYY-MM-DD")

        self.manager.add(
            title=dialog.result["title"],
            description=dialog.result.get("description", ""),
            priority=Priority.from_str(dialog.result.get("priority", "MEDIUM")),
            due_date=due,
            tags=_parse_tags(dialog.result.get("tags", ""))
        )
        self._load_tasks()

    def _on_edit(self):
        tid = self._selected_task_id()
        if not tid:
            return messagebox.showinfo("Selecciona", "Selecciona una tarea para editar")
        full = self._get_full_id(tid)
        t = self.manager.get(full)
        dialog = TaskDialog(self, task=t)
        self.wait_window(dialog)
        if not dialog.result:
            return
        try:
            due = _parse_date(dialog.result.get("due"))
        except ValueError:
            return messagebox.showerror("Fecha inválida", "Usa formato YYYY-MM-DD")

        self.manager.update(full,
                            title=dialog.result["title"],
                            description=dialog.result.get("description", ""),
                            priority=Priority.from_str(dialog.result.get("priority", "MEDIUM")),
                            due_date=due,
                            tags=_parse_tags(dialog.result.get("tags", "")))
        self._load_tasks()

    def _on_done(self):
        tid = self._selected_task_id()
        if not tid:
            return messagebox.showinfo("Selecciona", "Selecciona una tarea para marcar como hecha")
        self.manager.mark_done(self._get_full_id(tid))
        self._load_tasks()

    def _on_reopen(self):
        tid = self._selected_task_id()
        if not tid:
            return messagebox.showinfo("Selecciona", "Selecciona una tarea para reabrir")
        self.manager.reopen(self._get_full_id(tid))
        self._load_tasks()

    def _on_delete(self):
        tid = self._selected_task_id()
        if not tid:
            return messagebox.showinfo("Selecciona", "Selecciona una tarea para eliminar")
        if messagebox.askyesno("Confirmar", "¿Eliminar la tarea seleccionada?"):
            self.manager.delete(self._get_full_id(tid))
            self._load_tasks()

    def _get_full_id(self, short_id: str) -> str:
        for t in self.manager.list():
            if t.id.startswith(short_id):
                return t.id
        raise KeyError("ID no encontrado")

def _parse_date(text: str | None):
    if not text:
        return None
    return date.fromisoformat(text)

def _parse_tags(text: str | None):
    if not text:
        return []
    return [t.strip() for t in text.split(",") if t.strip()]