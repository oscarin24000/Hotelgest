import sqlite3
from pathlib import Path

RUTA_DB = Path(__file__).resolve().parent / "hotelgest.db"


def conectar():
    conexion = sqlite3.connect(RUTA_DB)
    conexion.row_factory = sqlite3.Row
    return conexion


def crear_tablas():
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS habitaciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            numero TEXT NOT NULL UNIQUE,
            tipo TEXT NOT NULL,
            precio REAL NOT NULL,
            estado TEXT NOT NULL DEFAULT 'Disponible'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS huespedes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            documento TEXT NOT NULL UNIQUE,
            correo TEXT,
            telefono TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reservas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            huesped_id INTEGER NOT NULL,
            habitacion_id INTEGER NOT NULL,
            fecha_entrada TEXT NOT NULL,
            fecha_salida TEXT NOT NULL,
            estado TEXT NOT NULL DEFAULT 'Activa',
            FOREIGN KEY (huesped_id) REFERENCES huespedes(id),
            FOREIGN KEY (habitacion_id) REFERENCES habitaciones(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS facturas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reserva_id INTEGER NOT NULL UNIQUE,
            fecha_emision TEXT NOT NULL,
            noches INTEGER NOT NULL,
            total REAL NOT NULL,
            FOREIGN KEY (reserva_id) REFERENCES reservas(id)
        )
    """)
    conexion.commit()
    conexion.close()
