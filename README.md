````markdown
# ToDo OOP — Gestor de Tareas en Python como proyecto de la materia Programación para el curso propedeútico para ingresar a la Maestría en Inteligencia Artificial

Aplicación de escritorio para gestionar tareas, desarrollada en **Python** con **POO** (Programación Orientada a Objetos) y **Tkinter** como interfaz gráfica.  
Soporta:
- Creación, edición, eliminación y marcado de tareas como hechas/reabiertas.
- Filtrado por estado, prioridad, etiqueta y ordenamiento.
- Temas claro y oscuro.
- Íconos personalizados para una experiencia más amigable.

---

## Requisitos

Antes de empezar, asegúrate de tener instalado:

- **Python 3.10+** (probado en 3.13)
- [pip](https://pip.pypa.io/en/stable/installation/)
- **Tkinter** (suele venir con Python, pero en macOS/Linux puede requerir instalación extra)
- **Pillow** para manejo de imágenes.

En macOS, si no tienes Tkinter, puedes instalarlo con:
```bash
brew install python-tk@3.13
````

---

## Instalación


1. Crea y activa un entorno virtual:

```bash
python3 -m venv venv
source venv/bin/activate  # macOS / Linux
venv\Scripts\activate     # Windows
```

2. Instalación:

```bash
pip install pillow
```

---

## Ejecución

Para correr la aplicación:

```bash
python3 main.py
```

---

## Estructura del proyecto

```
proyecto_Millan/
│
├── main.py                 # Punto de entrada
├── models/                 # Clases de dominio (Task, enums, etc.)
├── services/               # Lógica de negocio (TaskManager)
├── storage/                # Manejo de persistencia (JSONFileStorage)
├── gui/                    # Interfaz gráfica (app.py, views.py, icons/)
│   ├── icons/              # Íconos PNG usados en la interfaz
│   ├── app.py              # Ventana principal
│   └── views.py            # Diálogo para crear/editar tareas
└── README.md
```

---

## Personalización

* Los íconos están en `gui/icons/` y son opcionales, pero mejoran la experiencia.
* Puedes cambiar la paleta de colores en la clase `ThemeManager` (archivo `gui/app.py`).

---

## Crear ejecutable para macOS

1. Instala **PyInstaller**:

```bash
pip install pyinstaller
```

2. Empaqueta la app:

```bash
pyinstaller \
  --name "ToDo OOP" \
  --windowed \
  --noconfirm \
  --add-data "gui/icons:gui/icons" \
  main.py
```

3. El ejecutable quedará en:

```
dist/ToDo OOP.app
```

En macOS, si ves el error `Unable to find 'gui/icons'`, usa la ruta absoluta del proyecto:

```bash
--add-data "/ruta/completa/gui/icons:gui/icons"
```

---

## Tecnologías utilizadas

* **Python 3**
* **Tkinter** (GUI)
* **Pillow** (manejo de imágenes)
* **POO** aplicada para:

  * Modelado de entidades (`Task`, `Priority`, `Status`).
  * Separación de lógica (servicios, almacenamiento, interfaz).
  * Encapsulamiento y reutilización de código.