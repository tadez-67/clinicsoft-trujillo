# ClinicSoft-Trujillo - UN SOLO ARCHIVO, SIN NINGUN IMPORT.
# Ejecutar:  python clinicsoft.py


# ---------------------------------------------------------------- EXCEPCIONES
class ClinicSoftError(Exception):
    """Excepción base del dominio."""

class DatoInvalidoError(ClinicSoftError): pass
class PacienteDuplicadoError(ClinicSoftError): pass
class CitaCruzadaError(ClinicSoftError): pass
class AccesoDenegadoError(ClinicSoftError): pass
class ConfiguracionError(ClinicSoftError): pass


# ------------------------------------------------------------------ SEGURIDAD
def enmascarar_dni(dni):
    return "*" * (len(dni) - 2) + dni[-2:]


def hash_simple(texto):
    """Hash didáctico (sin librerías) para guardar claves."""
    h = 5381
    for caracter in texto:
        h = (h * 33 + ord(caracter)) % (2 ** 61 - 1)
    return h


class Cifrador:
    """Cifrado didáctico sin librerías (XOR con clave + salida en hexadecimal)."""

    def __init__(self, clave):
        if not clave:
            raise ConfiguracionError("Falta la clave de cifrado de ClinicSoft.")
        self.__clave = clave

    def cifrar(self, texto):
        datos = texto.encode("utf-8")
        clave = self.__clave.encode("utf-8")
        cifrado = bytes(b ^ clave[i % len(clave)] ^ (i * 7 % 256)
                        for i, b in enumerate(datos))
        return cifrado.hex()

    def descifrar(self, token):
        try:
            datos = bytes.fromhex(token)
            clave = self.__clave.encode("utf-8")
            return bytes(b ^ clave[i % len(clave)] ^ (i * 7 % 256)
                         for i, b in enumerate(datos)).decode("utf-8")
        except Exception:
            raise ConfiguracionError(
                "No se pudo descifrar: clave incorrecta o dato dañado.") from None


# -------------------------------------------------------------------- MODELOS
class HistoriaClinica:
    def __init__(self):
        self.__consultas = []

    def agregar_consulta(self, codigo):
        self.__consultas.append(codigo)

    @property
    def consultas(self):
        return tuple(self.__consultas)


class Paciente:
    def __init__(self, dni, nombres, fecha_nacimiento, telefono):
        self.__dni = self._validar_dni(dni)          # privado
        self.nombres = nombres
        self.__fecha_nacimiento = fecha_nacimiento
        self.telefono = telefono
        self.__historia = HistoriaClinica()          # composición

    @staticmethod
    def _validar_dni(dni):
        if not (isinstance(dni, str) and dni.isdigit() and len(dni) == 8):
            raise DatoInvalidoError("El DNI debe tener exactamente 8 dígitos.")
        return dni

    @property
    def dni_enmascarado(self):
        return enmascarar_dni(self.__dni)

    @property
    def nombres(self):
        return self.__nombres

    @nombres.setter
    def nombres(self, valor):
        if not valor or not valor.strip():
            raise DatoInvalidoError("Los nombres son obligatorios.")
        self.__nombres = valor.strip().title()

    @property
    def telefono(self):
        return self.__telefono

    @telefono.setter
    def telefono(self, valor):
        valor = (valor or "").strip()
        if valor and not (valor.isdigit() and 7 <= len(valor) <= 9):
            raise DatoInvalidoError("El teléfono debe tener entre 7 y 9 dígitos.")
        self.__telefono = valor

    @property
    def historia(self):
        return self.__historia

    def es_mismo_paciente(self, otro):
        return self.__dni == otro.__dni              # compara sin exponer el DNI

    def __repr__(self):
        return f"Paciente(dni={self.dni_enmascarado}, nombres={self.nombres!r})"


class Personal:
    """Clase base (herencia). Las subclases redefinen descripcion_rol()."""

    def __init__(self, dni, nombres, usuario, clave):
        if not (isinstance(dni, str) and dni.isdigit() and len(dni) == 8):
            raise DatoInvalidoError("El DNI debe tener exactamente 8 dígitos.")
        if not nombres or not nombres.strip():
            raise DatoInvalidoError("Los nombres son obligatorios.")
        if not clave or len(clave) < 6:
            raise DatoInvalidoError("La clave debe tener al menos 6 caracteres.")
        self.__dni = dni
        self.__nombres = nombres.strip().title()
        self.__usuario = usuario
        self.__clave_hash = hash_simple(clave)

    @property
    def dni_enmascarado(self):
        return enmascarar_dni(self.__dni)

    @property
    def nombres(self):
        return self.__nombres

    def verificar_clave(self, clave):
        return self.__clave_hash == hash_simple(clave)

    def descripcion_rol(self):
        raise NotImplementedError("Cada subclase define su rol.")

    def __repr__(self):
        return f"{self.descripcion_rol()}(dni={self.dni_enmascarado}, nombres={self.nombres!r})"


class Medico(Personal):
    def __init__(self, dni, nombres, usuario, clave, especialidad):
        super().__init__(dni, nombres, usuario, clave)
        self.especialidad = especialidad

    def descripcion_rol(self):
        return "Médico"


class Recepcionista(Personal):
    def descripcion_rol(self):
        return "Recepcionista"


class Cita:
    def __init__(self, codigo, paciente, medico, fecha_hora):
        self.codigo, self.paciente = codigo, paciente
        self.medico, self.fecha_hora = medico, fecha_hora


class Consulta:
    def __init__(self, codigo, paciente, medico, especialidad, diagnostico, monto, cifrador):
        if monto < 0:
            raise DatoInvalidoError("El monto no puede ser negativo.")
        self.codigo, self.paciente, self.medico = codigo, paciente, medico
        self.especialidad, self.monto = especialidad, monto
        self.__diagnostico_cifrado = cifrador.cifrar(diagnostico)

    def leer_diagnostico(self, cifrador, personal):
        if personal.descripcion_rol() != "Médico":
            raise AccesoDenegadoError("El perfil no puede ver diagnósticos.")
        return cifrador.descifrar(self.__diagnostico_cifrado)

    def __repr__(self):
        return f"Consulta(codigo={self.codigo}, diagnostico=[CIFRADO])"


# ------------------------------------------------------------------ SERVICIOS
class PersonalFactory:                                # Factory
    @staticmethod
    def crear(tipo, datos):
        if tipo == "medico":
            return Medico(datos["dni"], datos["nombres"], datos["usuario"],
                          datos["clave"], datos["especialidad"])
        if tipo == "recepcionista":
            return Recepcionista(datos["dni"], datos["nombres"],
                                 datos["usuario"], datos["clave"])
        raise DatoInvalidoError(f"Tipo de personal desconocido: {tipo!r}.")


class RegistroClinicSoft:                             # Singleton
    __instancia = None

    def __new__(cls):
        if cls.__instancia is None:
            obj = super().__new__(cls)
            obj._pacientes, obj._citas, obj._consultas = [], [], []
            cls.__instancia = obj
        return cls.__instancia

    @property
    def pacientes(self):
        return tuple(self._pacientes)

    @property
    def consultas(self):
        return tuple(self._consultas)

    def registrar_paciente(self, paciente):
        if any(p.es_mismo_paciente(paciente) for p in self._pacientes):
            raise PacienteDuplicadoError(f"Ya existe el paciente {paciente.dni_enmascarado}.")
        self._pacientes.append(paciente)
        print(f"INFO | Paciente registrado: {paciente.dni_enmascarado}")

    def programar_cita(self, paciente, medico, fecha_hora):
        if any(c.medico is medico and c.fecha_hora == fecha_hora for c in self._citas):
            raise CitaCruzadaError("El médico ya tiene una cita en ese horario.")
        cita = Cita(len(self._citas) + 1, paciente, medico, fecha_hora)
        self._citas.append(cita)
        print(f"INFO | Cita {cita.codigo} programada para {paciente.dni_enmascarado}")
        return cita

    def buscar_paciente(self, dni):
        temporal = Paciente(dni, "x", "", "")          # valida el DNI
        for p in self._pacientes:
            if p.es_mismo_paciente(temporal):
                return p
        raise DatoInvalidoError("No existe un paciente con ese DNI.")

    def registrar_consulta(self, consulta):
        self._consultas.append(consulta)
        consulta.paciente.historia.agregar_consulta(consulta.codigo)


# ------------------------------------------------------ FUNCIONAL (reporte)
def reduce(funcion, coleccion, inicial):
    """reduce propio (sin importar functools)."""
    resultado = inicial
    for elemento in coleccion:
        resultado = funcion(resultado, elemento)
    return resultado

def consultas_de_especialidad(consultas, especialidad):
    return list(filter(lambda c: c.especialidad == especialidad, consultas))

def montos_de_consultas(consultas):
    return list(map(lambda c: c.monto, consultas))

def total_ingresos(consultas):
    return reduce(lambda total, monto: total + monto, montos_de_consultas(consultas), 0.0)

def ingresos_por_especialidad(consultas):
    def acumular(resultado, consulta):
        return {**resultado,
                consulta.especialidad: resultado.get(consulta.especialidad, 0.0) + consulta.monto}
    return reduce(acumular, consultas, {})


# ----------------------------------------------------------------------- MENÚ
def pedir(texto):
    return input(texto).strip()


def pedir_numero(texto):
    try:
        return float(pedir(texto).replace(",", "."))
    except ValueError:
        raise DatoInvalidoError("El monto debe ser un número.") from None


def opcion_registrar_paciente(registro):
    dni = pedir("DNI (8 dígitos): ")
    nombres = pedir("Nombres: ")
    nacimiento = pedir("Fecha de nacimiento (dd/mm/aaaa): ")
    telefono = pedir("Teléfono (opcional): ")
    registro.registrar_paciente(Paciente(dni, nombres, nacimiento, telefono))


def opcion_registrar_personal(personal):
    tipo = pedir("Tipo (medico / recepcionista): ").lower()
    datos = {"dni": pedir("DNI (8 dígitos): "), "nombres": pedir("Nombres: "),
             "usuario": pedir("Usuario: "), "clave": pedir("Clave (mín. 6): ")}
    if tipo == "medico":
        datos["especialidad"] = pedir("Especialidad: ")
    nuevo = PersonalFactory.crear(tipo, datos)
    if datos["usuario"] in personal:
        raise DatoInvalidoError("Ese usuario ya existe.")
    personal[datos["usuario"]] = nuevo
    print(f"INFO | {nuevo.descripcion_rol()} registrado: {nuevo.dni_enmascarado}")


def buscar_medico(personal, usuario):
    medico = personal.get(usuario)
    if medico is None or medico.descripcion_rol() != "Médico":
        raise DatoInvalidoError("No existe un médico con ese usuario.")
    return medico


def opcion_programar_cita(registro, personal):
    paciente = registro.buscar_paciente(pedir("DNI del paciente: "))
    medico = buscar_medico(personal, pedir("Usuario del médico: "))
    registro.programar_cita(paciente, medico, pedir("Fecha y hora (dd/mm/aaaa hh:mm): "))


def opcion_registrar_consulta(registro, personal, cifrador):
    paciente = registro.buscar_paciente(pedir("DNI del paciente: "))
    medico = buscar_medico(personal, pedir("Usuario del médico: "))
    diagnostico = pedir("Diagnóstico: ")
    monto = pedir_numero("Monto (S/): ")
    codigo = len(registro.consultas) + 1
    consulta = Consulta(codigo, paciente, medico, medico.especialidad,
                        diagnostico, monto, cifrador)
    registro.registrar_consulta(consulta)
    print("Consulta protegida:", consulta)


def opcion_ver_diagnostico(registro, personal, cifrador):
    usuario = pedir("Su usuario: ")
    persona = personal.get(usuario)
    if persona is None or not persona.verificar_clave(pedir("Su clave: ")):
        raise AccesoDenegadoError("Usuario o clave incorrectos.")
    codigo = pedir("Código de la consulta: ")
    for c in registro.consultas:
        if str(c.codigo) == codigo:
            print("Diagnóstico:", c.leer_diagnostico(cifrador, persona))
            return
    raise DatoInvalidoError("No existe esa consulta.")


def opcion_listar(registro):
    print("Pacientes:")
    for p in registro.pacientes:
        print(" ", p)
    for c in registro.consultas:
        print(" ", c)


def opcion_reporte(registro):
    print("Ingresos por especialidad:", ingresos_por_especialidad(registro.consultas))
    print(f"Ingreso total: S/ {total_ingresos(registro.consultas):.2f}")


MENU = """
===== ClinicSoft-Trujillo =====
1. Registrar paciente
2. Registrar personal (médico / recepcionista)
3. Programar cita
4. Registrar consulta
5. Ver diagnóstico (solo médico, con clave)
6. Listar pacientes y consultas
7. Reporte de ingresos
8. Salir
"""


def main():
    cifrador = Cifrador("clave-secreta-clinicsoft")
    registro = RegistroClinicSoft()
    personal = {}
    while True:
        print(MENU)
        opcion = pedir("Elija una opción: ")
        if opcion == "0":
            print("Hasta luego.")
            break
        try:
            if opcion == "1":
                opcion_registrar_paciente(registro)
            elif opcion == "2":
                opcion_registrar_personal(personal)
            elif opcion == "3":
                opcion_programar_cita(registro, personal)
            elif opcion == "4":
                opcion_registrar_consulta(registro, personal, cifrador)
            elif opcion == "5":
                opcion_ver_diagnostico(registro, personal, cifrador)
            elif opcion == "6":
                opcion_listar(registro)
            elif opcion == "7":
                opcion_reporte(registro)
            else:
                print("Opción no válida.")
        except ClinicSoftError as error:
            print("[ERROR CONTROLADO]", error)


if __name__ == "__main__":
    main()