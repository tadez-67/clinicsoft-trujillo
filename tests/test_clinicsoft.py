import pytest


from clinicsoft.excepciones import (DatoInvalidoError,PacienteDuplicadoError,CitaCruzadaError,AccesoDenegadoError,)

from clinicsoft.servicios.registro import RegistroClinicSoft

from clinicsoft.modelos.paciente import Paciente
from clinicsoft.modelos.cita import Cita
from clinicsoft.modelos.personal import Medico

from cryptography.fernet import Fernet

from clinicsoft.modelos.consulta import Consulta
from clinicsoft.modelos.personal import Recepcionista
from clinicsoft.seguridad.cifrado import Cifrador

from clinicsoft.servicios.reporte_ingresos import total_ingresos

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
        
def test_cita_cruzada_lanza_excepcion():
    """
    Verifica que un médico no pueda tener dos citas
    en la misma fecha y hora.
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
        "87654321",
        "Paciente Dos",
        "1998-06-20",
        "912345678"
    )

    medico = Medico(
        "45678912",
        "Carlos Mendoza",
        "cmendoza",
        "clave_hash_prueba"
    )

    fecha_hora = "02/12/2026 10:00"

    cita_1 = Cita(
        1,
        paciente_1,
        medico,
        fecha_hora
    )

    cita_2 = Cita(
        2,
        paciente_2,
        medico,
        fecha_hora
    )

    registro.programar_cita(cita_1)

    with pytest.raises(CitaCruzadaError):
        registro.programar_cita(cita_2)     
        
def test_recepcionista_no_puede_leer_diagnostico():
    """
    Verifica que una recepcionista no pueda leer
    el diagnóstico cifrado de una consulta.
    """

    clave = Fernet.generate_key()
    cifrador = Cifrador(clave)

    recepcionista = Recepcionista(
        "45678912",
        "Lucia Ramos",
        "lramos",
        "clave_hash_prueba"
    )

    consulta = Consulta(
        1,
        "Medicina general",
        120.00,
        "Diagnóstico ficticio de prueba",
        cifrador
    )

    with pytest.raises(AccesoDenegadoError):
        consulta.leer_diagnostico(
            cifrador,
            recepcionista
        )   
        
def test_total_ingresos_es_trescientos():
    """
    Verifica que dos consultas de S/ 120 y S/ 180
    produzcan un ingreso total de S/ 300.
    """

    clave = Fernet.generate_key()
    cifrador = Cifrador(clave)

    consulta_1 = Consulta(
        1,
        "Medicina general",
        120.00,
        "Diagnóstico ficticio uno",
        cifrador
    )

    consulta_2 = Consulta(
        2,
        "Odontología",
        180.00,
        "Diagnóstico ficticio dos",
        cifrador
    )

    total = total_ingresos(
        [consulta_1, consulta_2]
    )

    assert total == 300.00