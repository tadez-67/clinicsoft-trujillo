import logging
from clinicsoft.excepciones import PacienteDuplicadoError, CitaCruzadaError

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")

class RegistroClinicSoft:
    """Patrón Singleton (PD-01) que centraliza las operaciones del sistema."""
    _instancia = None

    def __new__(cls):
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia.__pacientes = []
            cls._instancia.__citas = []
            cls._instancia.__consultas = []
        return cls._instancia

    @classmethod
    def obtener_instancia(cls):
        return cls()

    @property
    def pacientes(self):
        return list(self.__pacientes)
    
    @property
    def citas(self):
        """
        Devuelve una copia de las citas programadas.

        Se devuelve una copia para impedir que la lista
        original sea modificada desde fuera de la clase.
        """
        return list(self.__citas)

    @property
    def consultas(self):
        return list(self.__consultas)

    def registrar_paciente(self, paciente):
        if any(p.es_mismo_paciente(paciente) for p in self.__pacientes):
            raise PacienteDuplicadoError(f"Ya existe el paciente {paciente.dni_enmascarado}.")
        self.__pacientes.append(paciente)
        logging.info(f"Paciente registrado: {paciente.dni_enmascarado}")

    def programar_cita(self, cita):
        if any(c.medico._dni == cita.medico._dni and c.fecha_hora == cita.fecha_hora for c in self.__citas):
            raise CitaCruzadaError("El médico ya tiene una cita en ese horario.")
        self.__citas.append(cita)
        logging.info(f"Cita {cita.codigo} programada para {cita.paciente.dni_enmascarado}")

    def registrar_consulta(self, consulta):
        self.__consultas.append(consulta)
        
    @property
    def citas(self):
        """
        Devuelve una copia de las citas programadas.
        """
        return list(self.__citas)    
        
    def reiniciar(self):
        """
        Limpia los datos guardados temporalmente.

        Este método se utiliza principalmente en las pruebas
        para que cada prueba comience con el registro vacío.
        """
        self.__pacientes.clear()
        self.__citas.clear()
        self.__consultas.clear()