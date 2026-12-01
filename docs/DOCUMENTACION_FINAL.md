# HotelGest – Documentación final

**Proyecto Integrador · Entornos de Desarrollo de Software**
Universidad Tecnológica de Pereira
Autor: Oscar David Muñoz García · Docente: Juan Camilo Olarte
Repositorio: <https://github.com/oscarin24000/Hotelgest>

---

## 1. Descripción del sistema

HotelGest es una aplicación web para la gestión y las reservas de un hotel. Permite al personal de recepción:

- **Habitaciones**: registrar habitaciones con número, tipo y precio por noche, y consultar su estado (Disponible u Ocupada).
- **Huéspedes**: registrar y consultar huéspedes (nombre, documento, correo y teléfono).
- **Reservas**: crear reservas validando que las fechas sean coherentes y que la habitación no esté ya reservada en ese rango.
- **Check-in y check-out**: registrar la llegada y la salida del huésped, actualizando automáticamente el estado de la reserva y de la habitación.
- **Facturación**: generar la factura de una estadía finalizada, calculando noches y total.

### Reglas de negocio principales

| Regla | Descripción |
|---|---|
| Fechas válidas | La fecha de salida debe ser posterior a la de entrada |
| Sin cruces | Una habitación no puede tener dos reservas cuyas fechas se solapen |
| Reservas consecutivas | La salida de una reserva puede coincidir con la entrada de otra |
| Flujo de estados | Activa → En curso (check-in) → Finalizada (check-out) |
| Habitación | Pasa a Ocupada en el check-in y a Disponible en el check-out |
| Facturación | Solo se factura una reserva Finalizada, una única vez: total = noches × precio |
| Datos únicos | No se repiten el número de habitación ni el documento del huésped |

### Alcance del prototipo frente al diseño

En la primera entrega se diseñaron tres tipos de usuario (huésped, recepcionista y administrador) y un módulo de reportes. Para la entrega final se implementó el **flujo completo del recepcionista**, que es el núcleo operativo del hotel y el que permite demostrar todas las reglas de negocio de punta a punta.

| Elemento del diseño | Estado en el prototipo |
|---|---|
| Habitaciones, huéspedes, reservas, check-in/out y facturación (recepcionista) | Implementado y probado |
| Autoservicio del huésped (consultar disponibilidad, reservar, cancelar) | Trabajo futuro |
| Administrador (tarifas, personal) y reportes de ocupación e ingresos | Trabajo futuro |

## 2. Arquitectura

HotelGest sigue una **arquitectura en tres capas** sobre un servidor monolítico:

| Capa | Archivos | Responsabilidad |
|---|---|---|
| Presentación | `templates/*.html`, `static/estilos.css` | Interfaz con plantillas Jinja2 que heredan de `base.html` |
| Lógica de negocio | `app.py` | Rutas Flask, validaciones y reglas del hotel |
| Datos | `datos/base_datos.py`, `hotelgest.db` | Conexión y creación de tablas en SQLite |

### Tecnologías

- **Python 3** y **Flask** (backend y plantillas)
- **SQLite** (base de datos, sin instalación adicional)
- **HTML y CSS** (interfaz)
- **pytest** (pruebas automáticas)
- **Git y GitHub**, con **GitHub Actions** (control de versiones e integración continua)

### Estructura del proyecto

```
Hotelgest/
├── app.py                  # Rutas y lógica de negocio
├── datos/
│   └── base_datos.py       # Conexión y tablas SQLite
├── templates/              # Páginas HTML (base, inicio, habitaciones,
│                           #   huéspedes, reservas, facturación, error)
├── static/estilos.css      # Estilos
├── tests/                  # Pruebas automáticas con pytest
├── docs/                   # Documentación y diagramas UML
├── .github/workflows/ci.yml  # Pipeline de integración continua
├── pytest.ini
└── requirements.txt
```

### Relación con la estructura planteada en la primera entrega

En la primera entrega se reservó una carpeta `src/` con las subcarpetas `interfaz/`, `logica/` y `datos/`. Al implementar con Flask se adoptó su estructura convencional, que conserva las mismas tres capas:

| Primera entrega | Entrega final |
|---|---|
| `src/interfaz/` | `templates/` y `static/` |
| `src/logica/` | `app.py` |
| `src/datos/` | `datos/` |

### Diagramas UML

Los diagramas de la primera entrega (PlantUML) siguen en la carpeta `diagramas/`. Los diagramas actualizados para el sistema final están en [`diagramas-uml-final.md`](diagramas-uml-final.md):
casos de uso, clases, entidad–relación, estados de la reserva, secuencia, arquitectura en capas y flujo del pipeline.

## 3. Pipeline de CI/CD

### Parte implementada: integración continua (CI)

El archivo `.github/workflows/ci.yml` se ejecuta en GitHub Actions cada vez que hay un `push` o un Pull Request hacia `main` o `develop`:

1. **Push o Pull Request** al repositorio.
2. **Descargar el código** (`actions/checkout`).
3. **Configurar Python 3.12** con caché de dependencias.
4. **Instalar dependencias** (`pip install -r requirements.txt`).
5. **Ejecutar las pruebas automáticas** (`pytest -v`).

Si alguna prueba falla, el workflow queda en rojo y el cambio no debe integrarse hasta corregirlo.

### Parte conceptual: entrega continua (CD)

Para completar el ciclo, el pipeline continuaría así cuando los cambios llegan a `main`:

| Etapa | Qué haría |
|---|---|
| Compilación / empaquetado | Python no se compila; se empaqueta la aplicación con sus dependencias (por ejemplo, una imagen Docker) |
| Pruebas automáticas | Las 23 pruebas ya implementadas actúan como compuerta de calidad |
| Despliegue a pruebas | Publicación automática en un ambiente de staging para validar |
| Despliegue a producción | Publicación en un servicio de alojamiento (por ejemplo Render o PythonAnywhere), idealmente con aprobación manual |

## 4. Pruebas del sistema

Se implementaron **23 pruebas automáticas** con pytest sobre las rutas de la aplicación (habitaciones, huéspedes, reservas, check-in/check-out, facturación y validaciones). Cada una trabaja sobre una base de datos temporal para no afectar los datos reales.

Resultados y un ejemplo de ejecución manual paso a paso en [`ejemplos-ejecucion.md`](ejemplos-ejecucion.md).

## 5. Proceso de desarrollo

1. **Análisis y diseño (primera entrega).** Se definió el problema, se redactaron los requerimientos y se diseñó la arquitectura. Se eligió un sistema de reservas y gestión de hotel (la idea inicial era una biblioteca). Se elaboraron los diagramas UML iniciales: casos de uso, clases, secuencia de reserva y arquitectura en tres capas.
2. **Control de versiones.** Se usó Git y GitHub con un flujo de ramas: `main` (versión estable), `develop` (integración) y ramas `feature/*` para cada funcionalidad, integradas mediante Pull Requests hacia `develop`.
3. **Implementación del prototipo.** Se construyó el backend con Flask y SQLite, módulo por módulo: habitaciones, huéspedes, reservas, check-in/check-out y facturación.
4. **Interfaz.** Se unificó el diseño con una plantilla base, hoja de estilos común y un panel de inicio con indicadores.
5. **Calidad.** Se añadieron validaciones (fechas, precio, datos duplicados), pruebas automáticas con pytest y el pipeline de integración continua.
6. **Documentación y diagramas.** Se actualizaron los diagramas UML para reflejar el sistema final y se redactó esta documentación.

## 6. Instrucciones de ejecución

### Requisitos

- Python 3.10 o superior
- Git

### Pasos

```bash
# 1. Clonar el repositorio
git clone https://github.com/oscarin24000/Hotelgest.git
cd Hotelgest

# 2. (Opcional) Crear un entorno virtual
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux / macOS

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Ejecutar la aplicación
python app.py
```

Abrir en el navegador: <http://127.0.0.1:5000>. La base de datos `hotelgest.db` se crea automáticamente en la primera ejecución.

### Ejecutar las pruebas

```bash
pytest -v
```

## 7. Posibles mejoras futuras

- Autenticación de usuarios y roles (recepción y administrador).
- Cancelación de reservas desde la interfaz.
- Buscador y filtros en los listados.
- Despliegue real y base de datos en servidor (PostgreSQL).
