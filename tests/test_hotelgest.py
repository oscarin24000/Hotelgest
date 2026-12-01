from datos.base_datos import conectar


# ---------- Funciones auxiliares ----------

def crear_habitacion(client, numero="101", tipo="Sencilla", precio="100000"):
    return client.post("/habitaciones",
                       data={"numero": numero, "tipo": tipo, "precio": precio})


def crear_huesped(client, nombre="Ana Pérez", documento="123"):
    return client.post("/huespedes", data={
        "nombre": nombre, "documento": documento,
        "correo": "ana@correo.com", "telefono": "3001234567"})


def crear_reserva(client, entrada="2026-12-10", salida="2026-12-13",
                  huesped_id=1, habitacion_id=1):
    return client.post("/reservas", data={
        "huesped_id": huesped_id, "habitacion_id": habitacion_id,
        "fecha_entrada": entrada, "fecha_salida": salida})


def consultar(sql, params=()):
    conexion = conectar()
    filas = conexion.execute(sql, params).fetchall()
    conexion.close()
    return filas


def preparar_reserva(client, **kwargs):
    crear_habitacion(client)
    crear_huesped(client)
    crear_reserva(client, **kwargs)


def reserva_finalizada(client, **kwargs):
    preparar_reserva(client, **kwargs)
    client.post("/reservas/1/checkin")
    client.post("/reservas/1/checkout")


# ---------- Páginas generales ----------

def test_salud(client):
    respuesta = client.get("/salud")
    assert respuesta.status_code == 200
    assert "funcionando" in respuesta.get_json()["estado"]


def test_paginas_principales_cargan(client):
    for ruta in ["/", "/habitaciones", "/huespedes", "/reservas", "/facturacion"]:
        assert client.get(ruta).status_code == 200


# ---------- Habitaciones ----------

def test_crear_habitacion(client):
    respuesta = crear_habitacion(client)
    assert respuesta.status_code == 302
    filas = consultar("SELECT * FROM habitaciones")
    assert len(filas) == 1
    assert filas[0]["numero"] == "101"
    assert filas[0]["estado"] == "Disponible"


def test_listar_habitaciones(client):
    crear_habitacion(client, numero="205", tipo="Suite")
    html = client.get("/habitaciones").get_data(as_text=True)
    assert "205" in html and "Suite" in html


# ---------- Huéspedes ----------

def test_crear_huesped(client):
    respuesta = crear_huesped(client)
    assert respuesta.status_code == 302
    filas = consultar("SELECT * FROM huespedes")
    assert len(filas) == 1
    assert filas[0]["nombre"] == "Ana Pérez"


def test_listar_huespedes(client):
    crear_huesped(client, nombre="Carlos Ruiz", documento="999")
    html = client.get("/huespedes").get_data(as_text=True)
    assert "Carlos Ruiz" in html


# ---------- Reservas ----------

def test_crear_reserva_valida(client):
    preparar_reserva(client)
    filas = consultar("SELECT * FROM reservas")
    assert len(filas) == 1
    assert filas[0]["estado"] == "Activa"


def test_reserva_con_fechas_invalidas(client):
    crear_habitacion(client)
    crear_huesped(client)
    respuesta = crear_reserva(client, entrada="2026-12-10", salida="2026-12-10")
    assert "posterior" in respuesta.get_data(as_text=True)
    assert consultar("SELECT * FROM reservas") == []


def test_reserva_en_conflicto_es_rechazada(client):
    preparar_reserva(client, entrada="2026-12-10", salida="2026-12-15")
    respuesta = crear_reserva(client, entrada="2026-12-12", salida="2026-12-18")
    assert "no está disponible" in respuesta.get_data(as_text=True)
    assert len(consultar("SELECT * FROM reservas")) == 1


def test_reservas_consecutivas_sin_solapamiento(client):
    preparar_reserva(client, entrada="2026-12-10", salida="2026-12-13")
    crear_reserva(client, entrada="2026-12-13", salida="2026-12-15")
    assert len(consultar("SELECT * FROM reservas")) == 2


# ---------- Check-in / Check-out ----------

def test_checkin_actualiza_estados(client):
    preparar_reserva(client)
    respuesta = client.post("/reservas/1/checkin")
    assert respuesta.status_code == 302
    assert consultar("SELECT estado FROM reservas")[0]["estado"] == "En curso"
    assert consultar("SELECT estado FROM habitaciones")[0]["estado"] == "Ocupada"


def test_checkin_reserva_inexistente(client):
    assert client.post("/reservas/99/checkin").status_code == 404


def test_checkin_doble_es_rechazado(client):
    preparar_reserva(client)
    client.post("/reservas/1/checkin")
    respuesta = client.post("/reservas/1/checkin")
    assert "no permite" in respuesta.get_data(as_text=True)


def test_checkout_libera_habitacion(client):
    preparar_reserva(client)
    client.post("/reservas/1/checkin")
    respuesta = client.post("/reservas/1/checkout")
    assert respuesta.status_code == 302
    assert consultar("SELECT estado FROM reservas")[0]["estado"] == "Finalizada"
    assert consultar("SELECT estado FROM habitaciones")[0]["estado"] == "Disponible"


def test_checkout_sin_checkin_es_rechazado(client):
    preparar_reserva(client)
    respuesta = client.post("/reservas/1/checkout")
    assert "no permite" in respuesta.get_data(as_text=True)
    assert consultar("SELECT estado FROM reservas")[0]["estado"] == "Activa"


# ---------- Facturación ----------

def test_factura_calcula_total(client):
    reserva_finalizada(client, entrada="2026-12-10", salida="2026-12-13")
    respuesta = client.post("/facturacion/generar/1")
    assert respuesta.status_code == 302
    factura = consultar("SELECT * FROM facturas")[0]
    assert factura["noches"] == 3
    assert factura["total"] == 300000


def test_factura_duplicada_es_rechazada(client):
    reserva_finalizada(client)
    client.post("/facturacion/generar/1")
    respuesta = client.post("/facturacion/generar/1")
    assert respuesta.status_code == 400
    assert len(consultar("SELECT * FROM facturas")) == 1


def test_no_se_factura_reserva_sin_finalizar(client):
    preparar_reserva(client)
    respuesta = client.post("/facturacion/generar/1")
    assert respuesta.status_code == 400
    assert consultar("SELECT * FROM facturas") == []


def test_pagina_facturacion_muestra_factura(client):
    reserva_finalizada(client)
    client.post("/facturacion/generar/1")
    html = client.get("/facturacion").get_data(as_text=True)
    assert "Factura #1" in html
    assert "300,000" in html


# ---------- Validaciones ----------

def test_documento_duplicado_no_rompe_la_app(client):
    crear_huesped(client, documento="555")
    respuesta = crear_huesped(client, nombre="Otra Persona", documento="555")
    assert respuesta.status_code == 400
    assert "Ya existe" in respuesta.get_data(as_text=True)
    assert len(consultar("SELECT * FROM huespedes")) == 1


def test_habitacion_duplicada_no_rompe_la_app(client):
    crear_habitacion(client, numero="101")
    respuesta = crear_habitacion(client, numero="101")
    assert respuesta.status_code == 400
    assert len(consultar("SELECT * FROM habitaciones")) == 1


def test_precio_negativo_es_rechazado(client):
    respuesta = crear_habitacion(client, precio="-5")
    assert respuesta.status_code == 400
    assert consultar("SELECT * FROM habitaciones") == []


def test_habitacion_ocupada_se_puede_reservar_a_futuro(client):
    preparar_reserva(client, entrada="2026-12-10", salida="2026-12-13")
    client.post("/reservas/1/checkin")
    crear_reserva(client, entrada="2026-12-20", salida="2026-12-22")
    assert len(consultar("SELECT * FROM reservas")) == 2
