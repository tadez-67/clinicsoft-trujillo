import os
from datetime import date, datetime
from clinicsoft.seguridad.cifrado import Cifrador
from clinicsoft.modelos.paciente import Paciente
from clinicsoft.modelos.personal import Medico
from clinicsoft.modelos.cita import Cita
from clinicsoft.modelos.consulta import Consulta
from clinicsoft.servicios.registro import RegistroClinicSoft
from clinicsoft.servicios.reporte_ingresos import ingresos_por_especialidad, total_ingresos
from clinicsoft.excepciones import (ClinicSoftError,DatoInvalidoError,)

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
    registro.reiniciar()

    print("=== CLINICSOFT-TRUJILLO: EJECUCIÓN DEL FLUJO OPERATIVO ===")

    # 2. Registrar pacientes
    p1 = Paciente("72345636", "Ana Torres", date.fromisoformat("1998-03-10"), "987654321")
    p2 = Paciente("48596089", "Juan Quispe", date.fromisoformat("1995-07-22"), "912345678")

    try:
        registro.registrar_paciente(p1)
        registro.registrar_paciente(p2)
    except ClinicSoftError as e:
        print("[ERROR CONTROLADO]", e)

    # Intento de duplicado (Error controlado)
    try:
        p_dup = Paciente("72345636", "Ana Duplicada", "10/03/1998", "987654321")
        registro.registrar_paciente(p_dup)
    except ClinicSoftError as e:
        print("[ERROR CONTROLADO]", e)

    # 3. Programar Citas y verificar cruces
    medico1 = Medico("10203040", "Dr. Carlos Ruiz", "cruiz", "hash123")
    fecha_cita = "20/11/2026 10:00"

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

def mostrar_menu():
    print("\n" + "=" * 50)
    print("CLINICSOFT-TRUJILLO")
    print("=" * 50)
    print("1. Registrar un paciente")
    print("2. Listar pacientes")
    print("3. Programar una cita")
    print("4. Listar citas")
    print("5. Ejecutar demostración")
    print("6. Salir")
    print("=" * 50)

    return input("Seleccione una opción: ").strip()


def pedir_paciente():
    print("\nREGISTRO DE PACIENTE")

    dni = input("DNI de 8 dígitos: ").strip()
    
    nombres = input("Nombres completos: ").strip()
    
    fecha_texto = input("Fecha de nacimiento DD/MM/AAAA: ").strip()

    telefono = input(
        "Teléfono de 9 dígitos: "
    ).strip()

    fecha_nacimiento = datetime.strptime(fecha_texto, "%d/%m/%Y").strftime("%Y-%m-%d")

    return Paciente(
        dni,
        nombres,
        fecha_nacimiento,
        telefono
)

def buscar_paciente_por_dni(registro, dni_buscado):
    """
    Busca un paciente registrado por su DNI.
    El DNI completo no se imprime.
    """

    paciente_temporal = Paciente(
        dni_buscado,
        "Paciente Temporal",
        "2000-01-01",
        "900000000"
    )

    for paciente in registro.pacientes:
        if paciente.es_mismo_paciente(paciente_temporal):
            return paciente

    raise DatoInvalidoError(
        "No existe un paciente registrado con ese DNI."
    )


def pedir_cita(registro, medico):
    print("\nPROGRAMACIÓN DE CITA")

    codigo_texto = input(
        "Código numérico de la cita: "
    ).strip()

    dni_paciente = input(
        "DNI del paciente registrado: "
    ).strip()

    fecha_texto = input(
        "Fecha de la cita DD/MM/AAAA: "
    ).strip()

    hora_texto = input(
        "Hora de la cita HH:MM: "
    ).strip()

    if not codigo_texto.isdigit():
        raise DatoInvalidoError(
            "El código debe contener únicamente números."
        )

    paciente = buscar_paciente_por_dni(
        registro,
        dni_paciente
    )

    fecha_hora = datetime.strptime(
        f"{fecha_texto} {hora_texto}",
        "%d/%m/%Y %H:%M"
    )

    if fecha_hora <= datetime.now():
        raise DatoInvalidoError(
            "La cita debe programarse para una fecha futura."
        )

    return Cita(
        int(codigo_texto),
        paciente,
        medico,
        fecha_hora
    )

def ejecutar_menu():
    registro = RegistroClinicSoft.obtener_instancia()
    
    medico_principal = Medico(
        "45678912",
        "Carlos Mendoza",
        "cmendoza",
        "clave_hash_prueba"
    )
    
    while True:
        opcion = mostrar_menu()

        try:
            if opcion == "1":
                paciente = pedir_paciente()
                registro.registrar_paciente(paciente)

                print(
                    "Paciente registrado correctamente:",
                    paciente
                )

            elif opcion == "2":
                pacientes = registro.pacientes

                if not pacientes:
                    print("No existen pacientes registrados.")

                else:
                    print("\nPACIENTES REGISTRADOS")

                    for paciente in pacientes:
                        print(paciente)

            elif opcion == "3":
                cita = pedir_cita(
                    registro,
                    medico_principal
                )

                registro.programar_cita(cita)

                print(
                    "Cita programada correctamente:",
                    cita
                )

            elif opcion == "4":
                citas = registro.citas

                if not citas:
                    print(
                        "No existen citas programadas."
                    )
                else:
                    print("\nCITAS PROGRAMADAS")

                    for cita in citas:
                        print(cita)

            elif opcion == "5":
                print(
                    "\nAVISO: La demostración reiniciará "
                    "los datos temporales del sistema."
                )

                confirmar = input(
                    "¿Desea continuar? S/N: "
                ).strip().lower()

                if confirmar == "s":
                    ejecutar_sistema()
                else:
                    print("Demostración cancelada.")

            elif opcion == "6":
                print("Programa finalizado.")
                break

            else:
                print("Opción incorrecta. Seleccione del 1 al 6.")

        except ValueError as error:
            print(
                "[ERROR CONTROLADO] "
                "No se pudo registrar el paciente."
            )
            print("Detalle técnico:", error)

        except ClinicSoftError as error:
            print("[ERROR CONTROLADO]", error)
if __name__ == "__main__":
    ejecutar_menu()