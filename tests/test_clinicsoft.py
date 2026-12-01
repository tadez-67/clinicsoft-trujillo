import pytest

from clinicsoft.modelos.paciente import Paciente
from clinicsoft.excepciones import (DatoInvalidoError,PacienteDuplicadoError,)
from clinicsoft.servicios.registro import RegistroClinicSoft

def test_dni_enmascarado_correcto():
    """Verifica que el DNI se enmascare mostrando solo los últimos 2 dígitos."""
    p = Paciente("72345636", "Ana Torres", "1995-05-12", "987654321")
    assert p.dni_enmascarado == "******36"

def test_dni_invalido_lanza_excepcion():
    """Verifica que un DNI con formato incorrecto lance DatoInvalidoError."""
    with pytest.raises(DatoInvalidoError):
        Paciente("123", "Juan Quispe", "1990-01-01", "912345678")

def test_paciente_duplicado_lanza_excepcion():
    """
    Verifica que no se pueda registrar dos veces
    un paciente con el mismo DNI.
    """

    registro = RegistroClinicSoft.obtener_instancia()
    registro.reiniciar()

    paciente_1 = Paciente(
        "12345678",
        "Paciente Uno",
        "2000-01-15",
        "987654321"
    )

    paciente_2 = Paciente(
        "12345678",
        "Paciente Dos",
        "1998-06-20",
        "912345678"
    )

    registro.registrar_paciente(paciente_1)

    with pytest.raises(PacienteDuplicadoError):
        registro.registrar_paciente(paciente_2)        