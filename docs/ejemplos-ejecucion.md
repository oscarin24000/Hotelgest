# Pruebas del sistema y ejemplos de ejecución

## Cómo ejecutar las pruebas

```
pip install -r requirements.txt
pytest -v
```

Cada prueba usa una base de datos temporal, por lo que no modifica los datos reales de `hotelgest.db`.

## Salida real de la ejecución

```text
collecting ... collected 23 items
test_salud PASSED                               [  4%]
test_paginas_principales_cargan PASSED          [  8%]
test_crear_habitacion PASSED                    [ 13%]
test_listar_habitaciones PASSED                 [ 17%]
test_crear_huesped PASSED                       [ 21%]
test_listar_huespedes PASSED                    [ 26%]
test_crear_reserva_valida PASSED                [ 30%]
test_reserva_con_fechas_invalidas PASSED        [ 34%]
test_reserva_en_conflicto_es_rechazada PASSED   [ 39%]
test_reservas_consecutivas_sin_solapamiento PASSED [ 43%]
test_checkin_actualiza_estados PASSED           [ 47%]
test_checkin_reserva_inexistente PASSED         [ 52%]
test_checkin_doble_es_rechazado PASSED          [ 56%]
test_checkout_libera_habitacion PASSED          [ 60%]
test_checkout_sin_checkin_es_rechazado PASSED   [ 65%]
test_factura_calcula_total PASSED               [ 69%]
test_factura_duplicada_es_rechazada PASSED      [ 73%]
test_no_se_factura_reserva_sin_finalizar PASSED [ 78%]
test_pagina_facturacion_muestra_factura PASSED  [ 82%]
test_documento_duplicado_no_rompe_la_app PASSED [ 86%]
test_habitacion_duplicada_no_rompe_la_app PASSED [ 91%]
test_precio_negativo_es_rechazado PASSED        [ 95%]
test_habitacion_ocupada_se_puede_reservar_a_futuro PASSED [100%]
============================== 23 passed in 0.35s ==============================
```

## Qué cubren las pruebas

| Módulo | Casos probados |
|---|---|
| General | Endpoint `/salud`; todas las páginas cargan (200) |
| Habitaciones | Crear, listar, número duplicado, precio inválido |
| Huéspedes | Crear, listar, documento duplicado |
| Reservas | Reserva válida, fechas inválidas, conflicto de fechas, reservas consecutivas, reservar a futuro una habitación ocupada |
| Check-in / Check-out | Cambio de estados de reserva y habitación, reserva inexistente (404), check-in doble, check-out sin check-in |
| Facturación | Cálculo de noches y total, factura duplicada, reserva sin finalizar, factura visible en pantalla |

## Ejemplo de ejecución manual del flujo completo

1. Iniciar la aplicación: `python app.py` y abrir <http://127.0.0.1:5000>.
2. **Habitaciones**: registrar habitación `101`, tipo `Sencilla`, precio `100000`.
3. **Huéspedes**: registrar `Ana Pérez`, documento `123`.
4. **Reservas**: crear reserva de Ana en la 101, entrada `2026-12-10`, salida `2026-12-13`. Estado: *Activa*.
5. Pulsar **Check-in**: la reserva pasa a *En curso* y la habitación a *Ocupada*.
6. Pulsar **Check-out**: la reserva pasa a *Finalizada* y la habitación vuelve a *Disponible*.
7. **Facturación**: pulsar *Generar factura*. Resultado esperado: **3 noches, total $300,000**.
8. **Prueba de conflicto**: intentar crear otra reserva de la habitación 101 del `2026-12-11` al `2026-12-14`. El sistema responde *"La habitación no está disponible en esas fechas."*
