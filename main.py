import os
from clinicsoft.seguridad.cifrado import Cifrador
from clinicsoft.modelos.paciente import Paciente
from clinicsoft.modelos.personal import Medico
from clinicsoft.modelos.cita import Cita
from clinicsoft.modelos.consulta import Consulta
from clinicsoft.servicios.registro import RegistroClinicSoft
from clinicsoft.servicios.reporte_ingresos import ingresos_por_especialidad, total_ingresos
from clinicsoft.excepciones import ClinicSoftError

def ejecutar_sistema():
    # 1. Comprobar que la clave esté configurada
    if "CLINICSOFT_CLAVE" not in os.environ:
        print(
            "[ERROR CONTROLADO] "
            "Falta configurar CLINICSOFT_CLAVE."
        )
        return

    # 2. Inicializar el cifrador
    cifrador = Cifrador(
        os.environ["CLINICSOFT_CLAVE"].encode("utf-8")
    )

    registro = RegistroClinicSoft.obtener_instancia()

    print("=== CLINICSOFT-TRUJILLO: EJECUCIÓN DEL FLUJO OPERATIVO ===")

    # 2. Registrar pacientes
    p1 = Paciente("72345636", "Ana Torres", "1998-03-10", "987654321")
    p2 = Paciente("48596089", "Juan Quispe", "1995-07-22", "912345678")

    try:
        registro.registrar_paciente(p1)
        registro.registrar_paciente(p2)
    except ClinicSoftError as e:
        print("[ERROR CONTROLADO]", e)

    # Intento de duplicado (Error controlado)
    try:
        p_dup = Paciente("72345636", "Ana Duplicada", "1998-03-10", "987654321")
        registro.registrar_paciente(p_dup)
    except ClinicSoftError as e:
        print("[ERROR CONTROLADO]", e)

    # 3. Programar Citas y verificar cruces
    medico1 = Medico("10203040", "Dr. Carlos Ruiz", "cruiz", "hash123")
    fecha_cita = "2026-11-20 10:00"

    cita1 = Cita(1, p1, medico1, fecha_cita)
    registro.programar_cita(cita1)

    # Intento de cruce de horario (Error controlado)
    try:
        cita_cruzada = Cita(2, p2, medico1, fecha_cita)
        registro.programar_cita(cita_cruzada)
    except ClinicSoftError as e:
        print("[ERROR CONTROLADO] El médico ya tiene una cita en ese horario.")

    # 4. Registrar Consultas con Diagnóstico Cifrado
    c1 = Consulta(1, "Medicina general", 120.0, "Infección respiratoria aguda", cifrador)
    c2 = Consulta(2, "Odontología", 180.0, "Caries dental profunda con tratamiento de canal", cifrador)
    
    registro.registrar_consulta(c1)
    registro.registrar_consulta(c2)

    # 5. Mostrar resultados y reportes
    print("\nPacientes:")
    for p in registro.pacientes:
        print(f"  {p}")

    print(f"\nConsulta protegida: {c1}")
    
    # Demostración de descifrado autorizado por Médico
    diagnostico_descifrado = c1.leer_diagnostico(cifrador, medico1)
    print(f"Diagnóstico descifrado (Autorizado - Médico): {diagnostico_descifrado}")

    # Reportes con funciones de orden superior (map, filter, reduce)
    ingresos_esp = ingresos_por_especialidad(registro.consultas)
    ingreso_tot = total_ingresos(registro.consultas)

    print(f"\nIngresos por especialidad: {ingresos_esp}")
    print(f"Ingreso total: S/ {ingreso_tot:.1f}")

if __name__ == "__main__":
    ejecutar_sistema()