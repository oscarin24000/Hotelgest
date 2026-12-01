import pytest

from datos import base_datos


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Cliente de pruebas con una base de datos temporal y vacía."""
    monkeypatch.setattr(base_datos, "RUTA_DB", tmp_path / "prueba.db")
    base_datos.crear_tablas()

    import app as modulo_app

    modulo_app.app.config["TESTING"] = True
    with modulo_app.app.test_client() as cliente:
        yield cliente
