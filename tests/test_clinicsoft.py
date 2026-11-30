import pytest
from clinicsoft.modelos.paciente import Paciente
from clinicsoft.excepciones import DatoInvalidoError

def test_dni_enmascarado_correcto():
    """Verifica que el DNI se enmascare mostrando solo los últimos 2 dígitos."""
    p = Paciente("72345636", "Ana Torres", "1995-05-12", "987654321")
    assert p.dni_enmascarado == "******36"

def test_dni_invalido_lanza_excepcion():
    """Verifica que un DNI con formato incorrecto lance DatoInvalidoError."""
    with pytest.raises(DatoInvalidoError):
        Paciente("123", "Juan Quispe", "1990-01-01", "912345678")