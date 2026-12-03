# Diagramas UML – HotelGest (entrega final)

Los diagramas están escritos en **Mermaid**, que GitHub renderiza automáticamente al abrir este archivo.
Para exportarlos como imagen: copiar el bloque en <https://mermaid.live> y descargar PNG o SVG.

## 1. Diagrama de casos de uso

```mermaid
flowchart LR
    R(["👤 Recepcionista"])

    subgraph SISTEMA["Sistema HotelGest"]
        UC1(["Registrar habitación"])
        UC2(["Consultar habitaciones"])
        UC3(["Registrar huésped"])
        UC4(["Consultar huéspedes"])
        UC5(["Crear reserva"])
        UC6(["Validar disponibilidad por fechas"])
        UC7(["Realizar check-in"])
        UC8(["Realizar check-out"])
        UC9(["Generar factura"])
        UC10(["Consultar facturas"])
    end

    R --- UC1
    R --- UC2
    R --- UC3
    R --- UC4
    R --- UC5
    R --- UC7
    R --- UC8
    R --- UC9
    R --- UC10

    UC5 -. "«include»" .-> UC6
    UC9 -. "«precondición: reserva finalizada»" .-> UC8
```


> Este diagrama muestra el actor **Recepcionista**, que es el flujo implementado en el prototipo. Los actores Huésped y Administrador del diseño inicial (ver `diagramas/casos-de-uso.puml`) quedan como trabajo futuro.

## 2. Diagrama de clases (modelo de dominio)

```mermaid
classDiagram
    class Habitacion {
        +int id
        +str numero
        +str tipo
        +float precio
        +str estado
    }

    class Huesped {
        +int id
        +str nombre
        +str documento
        +str correo
        +str telefono
    }

    class Reserva {
        +int id
        +int huesped_id
        +int habitacion_id
        +date fecha_entrada
        +date fecha_salida
        +str estado
    }

    class Factura {
        +int id
        +int reserva_id
        +date fecha_emision
        +int noches
        +float total
    }

    Huesped "1" --> "0..*" Reserva : realiza
    Habitacion "1" --> "0..*" Reserva : es reservada en
    Reserva "1" --> "0..1" Factura : genera
```

Reglas del dominio:

- `Habitacion.estado`: `Disponible` u `Ocupada`.
- `Reserva.estado`: `Activa`, `En curso`, `Finalizada` (y `Cancelada`, contemplada en la validación de disponibilidad).
- `Factura.total = noches × Habitacion.precio`, y solo se genera para reservas `Finalizada`.
- `numero` de habitación y `documento` de huésped son únicos.

## 3. Modelo entidad–relación de la base de datos

```mermaid
erDiagram
    HUESPEDES ||--o{ RESERVAS : realiza
    HABITACIONES ||--o{ RESERVAS : "se reserva en"
    RESERVAS ||--o| FACTURAS : genera

    HABITACIONES {
        int id PK
        text numero UK
        text tipo
        real precio
        text estado
    }
    HUESPEDES {
        int id PK
        text nombre
        text documento UK
        text correo
        text telefono
    }
    RESERVAS {
        int id PK
        int huesped_id FK
        int habitacion_id FK
        text fecha_entrada
        text fecha_salida
        text estado
    }
    FACTURAS {
        int id PK
        int reserva_id FK, UK
        text fecha_emision
        int noches
        real total
    }
```

## 4. Diagrama de estados de la reserva

```mermaid
stateDiagram-v2
    state "En curso" as EnCurso

    [*] --> Activa : crear reserva
    Activa --> EnCurso : check-in\n(habitación pasa a Ocupada)
    EnCurso --> Finalizada : check-out\n(habitación pasa a Disponible)
    Finalizada --> [*] : se puede facturar
```

## 5. Diagrama de secuencia: reserva, estadía y facturación

```mermaid
sequenceDiagram
    actor U as Recepcionista
    participant W as Navegador (HTML)
    participant A as Flask (app.py)
    participant D as SQLite (hotelgest.db)

    U->>W: Completa formulario de reserva
    W->>A: POST /reservas
    A->>A: Valida fechas (salida > entrada)
    A->>D: ¿Hay reservas que se crucen en esa habitación?
    D-->>A: Sin conflicto
    A->>D: INSERT reserva (estado Activa)
    A-->>W: Redirige a /reservas

    U->>W: Pulsa Check-in
    W->>A: POST /reservas/{id}/checkin
    A->>D: reserva = En curso, habitación = Ocupada
    A-->>W: Redirige a /reservas

    U->>W: Pulsa Check-out
    W->>A: POST /reservas/{id}/checkout
    A->>D: reserva = Finalizada, habitación = Disponible
    A-->>W: Redirige a /reservas

    U->>W: Pulsa Generar factura
    W->>A: POST /facturacion/generar/{id}
    A->>D: Lee precio de la habitación
    A->>A: A->>A: Calcula noches (salida - entrada) y total (noches × precio) - entrada; total = noches × precio
    A->>D: INSERT factura
    A-->>W: Redirige a /facturacion
```

## 6. Arquitectura en capas

```mermaid
flowchart TB
    subgraph PRES["Capa de presentación"]
        T["templates/*.html (Jinja2)"]
        C["static/estilos.css"]
    end

    subgraph LOG["Capa de lógica de negocio"]
        R["app.py: rutas Flask y reglas<br/>(disponibilidad, check-in/out, facturación)"]
    end

    subgraph DAT["Capa de datos"]
        B["datos/base_datos.py"]
        S[("SQLite: hotelgest.db")]
    end

    T --> R
    C --> T
    R --> B
    B --> S
```

## 7. Flujo del pipeline CI/CD

```mermaid
flowchart LR
    A["Desarrollador<br/>feature/*"] -->|git push| B["Repositorio GitHub"]
    B -->|Pull Request a develop| C{"GitHub Actions"}
    C --> D["Descargar código"]
    D --> E["Instalar Python y dependencias"]
    E --> F["Ejecutar pytest"]
    F -->|Falla| G["❌ PR bloqueado: se corrige"]
    F -->|Pasa| H["✅ Merge a develop"]
    H -->|Merge a main| I["Despliegue (conceptual)"]
```
