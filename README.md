# 🏨 HotelGest

Sistema de reservas y gestión de hotel para controlar habitaciones, huéspedes, reservas, check-in/check-out y facturación.

## Datos del proyecto

| | |
|---|---|
| Institución | Universidad Tecnológica de Pereira |
| Asignatura | Entornos de Desarrollo de Software |
| Proyecto | Proyecto Integrador, entrega final |
| Integrante | Oscar David Muñoz García |
| Docente | Juan Camilo Olarte |

## Problema

El hotel lleva las reservas de los huéspedes en cuadernos o en hojas de Excel. Esto causa reservas duplicadas, poca claridad sobre qué habitaciones están libres u ocupadas, facturas hechas a mano con errores y falta de información sobre la ocupación.

## Objetivo

Centralizar la información del hotel en un sistema que automatice las reservas, el check-in, el check-out y la facturación.

## Usuarios

| Usuario | Qué hace |
|---|---|
| Huésped | Consulta disponibilidad, reserva, cancela y ve su factura. |
| Recepcionista | Registra huéspedes y reservas, hace check-in y check-out y genera facturas. |
| Administrador | Gestiona habitaciones, tarifas y personal, y consulta reportes. |

> **Alcance del prototipo:** la entrega final implementa el flujo del **recepcionista** (habitaciones, huéspedes, reservas, check-in/out y facturación). Los roles de huésped y administrador y los reportes quedan como trabajo futuro. Ver [documentación final](docs/DOCUMENTACION_FINAL.md).

## Funcionalidades

| Funcionalidad | Estado |
|---|---|
| Gestión de habitaciones | ✅ Implementada |
| Gestión de huéspedes | ✅ Implementada |
| Reservas con validación de disponibilidad | ✅ Implementada |
| Check-in y check-out | ✅ Implementada |
| Facturación | ✅ Implementada |
| Reportes de ocupación e ingresos | ⏳ Trabajo futuro |

## Tecnologías

Python · Flask · SQLite · HTML/CSS · pytest · GitHub Actions

## Ejecución rápida

```bash
git clone https://github.com/oscarin24000/Hotelgest.git
cd Hotelgest
pip install -r requirements.txt
python app.py
```

Abrir <http://127.0.0.1:5000>

## Pruebas

```bash
pytest -v
```

Las pruebas también se ejecutan automáticamente con GitHub Actions en cada push y Pull Request hacia `main` y `develop`.

## Arquitectura

Arquitectura en tres capas:

| Capa | Dónde está |
|---|---|
| Interfaz de usuario | `templates/` y `static/` |
| Lógica de negocio | `app.py` |
| Acceso a datos | `datos/` (SQLite) |

## Estructura del repositorio

```
Hotelgest/
├── README.md
├── app.py
├── datos/
├── templates/
├── static/
├── tests/
├── docs/
│   ├── analisis.md
│   ├── requerimientos.md
│   ├── arquitectura.md
│   ├── diagramas.md
│   ├── diagramas-uml-final.md
│   ├── DOCUMENTACION_FINAL.md
│   └── ejemplos-ejecucion.md
├── diagramas/              # Diagramas PlantUML de la primera entrega
├── .github/workflows/ci.yml
├── pytest.ini
└── requirements.txt
```

## Documentación

- [Documentación final](docs/DOCUMENTACION_FINAL.md)
- [Diagramas UML mejorados](docs/diagramas-uml-final.md)
- [Pruebas y ejemplos de ejecución](docs/ejemplos-ejecucion.md)
- [Análisis del sistema](docs/analisis.md)
- [Requerimientos funcionales y no funcionales](docs/requerimientos.md)
- [Arquitectura propuesta](docs/arquitectura.md)
- [Diagramas UML de la primera entrega](docs/diagramas.md)

## Estrategia de ramas

| Rama | Uso |
|---|---|
| `main` | Versión estable. No se trabaja directamente sobre ella. |
| `develop` | Integración del trabajo. |
| `feature/*` | Una rama por cada tarea. |

### Flujo de trabajo

1. Actualizar `develop` con `git pull`.
2. Crear una rama `feature/...` desde `develop`.
3. Hacer commits pequeños y con mensajes claros (`docs:`, `chore:`, `feat:`, `test:`).
4. Subir la rama y abrir un Pull Request hacia `develop`.
5. Esperar que el pipeline de GitHub Actions pase en verde, revisar y hacer el merge.

## Estado del proyecto

Primera entrega: análisis, modelado y organización del proyecto. ✅
Entrega final: prototipo funcional, pruebas, pipeline de CI y documentación. ✅
