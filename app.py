import sqlite3
from datetime import date

from flask import Flask, render_template, request, redirect, url_for

from datos.base_datos import conectar, crear_tablas

app = Flask(__name__)

crear_tablas()


def error(mensaje, codigo=400):
    """Muestra un mensaje de error con el diseño de la aplicación."""
    return render_template("error.html", mensaje=mensaje), codigo


@app.route("/")
def inicio():
    conexion = conectar()
    resumen = {
        "habitaciones": conexion.execute(
            "SELECT COUNT(*) FROM habitaciones").fetchone()[0],
        "disponibles": conexion.execute(
            "SELECT COUNT(*) FROM habitaciones WHERE estado = 'Disponible'"
        ).fetchone()[0],
        "huespedes": conexion.execute(
            "SELECT COUNT(*) FROM huespedes").fetchone()[0],
        "reservas": conexion.execute(
            "SELECT COUNT(*) FROM reservas "
            "WHERE estado IN ('Activa', 'En curso')").fetchone()[0],
    }
    conexion.close()
    return render_template("index.html", resumen=resumen)


@app.route("/salud")
def salud():
    return {"estado": "HotelGest funcionando correctamente"}


# ---------------------------------------------------------------- Habitaciones

@app.route("/habitaciones", methods=["GET", "POST"])
def habitaciones():
    if request.method == "POST":
        numero = request.form["numero"].strip()
        tipo = request.form["tipo"].strip()

        try:
            precio = float(request.form["precio"])
        except ValueError:
            return error("El precio debe ser un número.")

        if precio <= 0:
            return error("El precio por noche debe ser mayor que cero.")

        conexion = conectar()
        try:
            conexion.execute(
                "INSERT INTO habitaciones (numero, tipo, precio) "
                "VALUES (?, ?, ?)",
                (numero, tipo, precio)
            )
            conexion.commit()
        except sqlite3.IntegrityError:
            return error(f"Ya existe una habitación con el número {numero}.")
        finally:
            conexion.close()

        return redirect(url_for("habitaciones"))

    conexion = conectar()
    lista = conexion.execute(
        "SELECT * FROM habitaciones ORDER BY numero"
    ).fetchall()
    conexion.close()

    return render_template("habitaciones.html", habitaciones=lista)


# ------------------------------------------------------------------ Huéspedes

@app.route("/huespedes", methods=["GET", "POST"])
def huespedes():
    if request.method == "POST":
        nombre = request.form["nombre"].strip()
        documento = request.form["documento"].strip()
        correo = request.form["correo"].strip()
        telefono = request.form["telefono"].strip()

        conexion = conectar()
        try:
            conexion.execute(
                """INSERT INTO huespedes
                (nombre, documento, correo, telefono)
                VALUES (?, ?, ?, ?)""",
                (nombre, documento, correo, telefono)
            )
            conexion.commit()
        except sqlite3.IntegrityError:
            return error(
                f"Ya existe un huésped con el documento {documento}.")
        finally:
            conexion.close()

        return redirect(url_for("huespedes"))

    conexion = conectar()
    lista = conexion.execute(
        "SELECT * FROM huespedes ORDER BY nombre"
    ).fetchall()
    conexion.close()

    return render_template("huespedes.html", huespedes=lista)


# ------------------------------------------------------------------- Reservas

@app.route("/reservas", methods=["GET", "POST"])
def reservas():
    conexion = conectar()

    if request.method == "POST":
        huesped_id = request.form["huesped_id"]
        habitacion_id = request.form["habitacion_id"]
        entrada = request.form["fecha_entrada"]
        salida = request.form["fecha_salida"]

        if salida <= entrada:
            conexion.close()
            return error("La fecha de salida debe ser posterior a la entrada.")

        conflicto = conexion.execute("""
            SELECT * FROM reservas
            WHERE habitacion_id = ?
            AND estado != 'Cancelada'
            AND fecha_entrada < ?
            AND fecha_salida > ?
        """, (habitacion_id, salida, entrada)).fetchone()

        if conflicto:
            conexion.close()
            return error("La habitación no está disponible en esas fechas.")

        conexion.execute("""
            INSERT INTO reservas
            (huesped_id, habitacion_id, fecha_entrada, fecha_salida)
            VALUES (?, ?, ?, ?)
        """, (huesped_id, habitacion_id, entrada, salida))

        conexion.commit()
        conexion.close()

        return redirect(url_for("reservas"))

    lista = conexion.execute("""
        SELECT reservas.*, huespedes.nombre AS huesped,
               habitaciones.numero AS habitacion
        FROM reservas
        JOIN huespedes ON reservas.huesped_id = huespedes.id
        JOIN habitaciones ON reservas.habitacion_id = habitaciones.id
        ORDER BY reservas.fecha_entrada
    """).fetchall()

    lista_huespedes = conexion.execute(
        "SELECT * FROM huespedes ORDER BY nombre"
    ).fetchall()

    # Se listan todas las habitaciones: la disponibilidad real depende de las
    # fechas y ya se valida al guardar la reserva.
    lista_habitaciones = conexion.execute(
        "SELECT * FROM habitaciones ORDER BY numero"
    ).fetchall()

    conexion.close()

    return render_template(
        "reservas.html",
        reservas=lista,
        huespedes=lista_huespedes,
        habitaciones=lista_habitaciones
    )


@app.route("/reservas/<int:reserva_id>/checkin", methods=["POST"])
def checkin(reserva_id):
    conexion = conectar()

    reserva = conexion.execute(
        "SELECT * FROM reservas WHERE id = ?",
        (reserva_id,)
    ).fetchone()

    if reserva is None:
        conexion.close()
        return error("Reserva no encontrada.", 404)

    if reserva["estado"] != "Activa":
        conexion.close()
        return error("Esta reserva no permite realizar check-in.")

    conexion.execute(
        "UPDATE reservas SET estado = 'En curso' WHERE id = ?",
        (reserva_id,)
    )
    conexion.execute(
        "UPDATE habitaciones SET estado = 'Ocupada' WHERE id = ?",
        (reserva["habitacion_id"],)
    )

    conexion.commit()
    conexion.close()

    return redirect(url_for("reservas"))


@app.route("/reservas/<int:reserva_id>/checkout", methods=["POST"])
def checkout(reserva_id):
    conexion = conectar()

    reserva = conexion.execute(
        "SELECT * FROM reservas WHERE id = ?",
        (reserva_id,)
    ).fetchone()

    if reserva is None:
        conexion.close()
        return error("Reserva no encontrada.", 404)

    if reserva["estado"] != "En curso":
        conexion.close()
        return error("Esta reserva no permite realizar check-out.")

    conexion.execute(
        "UPDATE reservas SET estado = 'Finalizada' WHERE id = ?",
        (reserva_id,)
    )
    conexion.execute(
        "UPDATE habitaciones SET estado = 'Disponible' WHERE id = ?",
        (reserva["habitacion_id"],)
    )

    conexion.commit()
    conexion.close()

    return redirect(url_for("reservas"))


# ---------------------------------------------------------------- Facturación

@app.route("/facturacion", methods=["GET"])
def facturacion():
    conexion = conectar()

    pendientes = conexion.execute("""
        SELECT r.id, h.nombre AS huesped,
               hab.numero AS habitacion,
               r.fecha_entrada, r.fecha_salida
        FROM reservas r
        JOIN huespedes h ON r.huesped_id = h.id
        JOIN habitaciones hab ON r.habitacion_id = hab.id
        WHERE r.estado = 'Finalizada'
        AND r.id NOT IN (
            SELECT reserva_id FROM facturas
        )
    """).fetchall()

    facturas = conexion.execute("""
        SELECT f.*, h.nombre AS huesped,
               hab.numero AS habitacion
        FROM facturas f
        JOIN reservas r ON f.reserva_id = r.id
        JOIN huespedes h ON r.huesped_id = h.id
        JOIN habitaciones hab ON r.habitacion_id = hab.id
        ORDER BY f.id DESC
    """).fetchall()

    conexion.close()

    return render_template(
        "facturacion.html",
        reservas=pendientes,
        facturas=facturas
    )


@app.route("/facturacion/generar/<int:reserva_id>", methods=["POST"])
def generar_factura(reserva_id):
    conexion = conectar()

    reserva = conexion.execute("""
        SELECT r.*, hab.precio
        FROM reservas r
        JOIN habitaciones hab ON r.habitacion_id = hab.id
        WHERE r.id = ?
    """, (reserva_id,)).fetchone()

    if reserva is None or reserva["estado"] != "Finalizada":
        conexion.close()
        return error("No se puede facturar esta reserva.")

    existente = conexion.execute(
        "SELECT id FROM facturas WHERE reserva_id = ?",
        (reserva_id,)
    ).fetchone()

    if existente:
        conexion.close()
        return error("Esta reserva ya tiene una factura.")

    fecha_entrada = date.fromisoformat(reserva["fecha_entrada"])
    fecha_salida = date.fromisoformat(reserva["fecha_salida"])
    noches = (fecha_salida - fecha_entrada).days

    if noches <= 0:
        conexion.close()
        return error("Las fechas de la reserva no son válidas.")

    total = noches * reserva["precio"]

    conexion.execute("""
        INSERT INTO facturas
        (reserva_id, fecha_emision, noches, total)
        VALUES (?, ?, ?, ?)
    """, (reserva_id, date.today().isoformat(), noches, total))

    conexion.commit()
    conexion.close()

    return redirect(url_for("facturacion"))


if __name__ == "__main__":
    app.run(debug=True)
