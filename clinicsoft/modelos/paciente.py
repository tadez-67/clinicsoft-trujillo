import hmac
from clinicsoft.excepciones import DatoInvalidoError
from clinicsoft.seguridad.cifrado import enmascarar_dni

class HistoriaClinica:
    """Clase que representa la historia clínica asociada a un paciente (Composición R-02)."""
    def __init__(self):
        self.atenciones = []

class Paciente:
    def __init__(self, dni, nombres, fecha_nacimiento, telefono):
        self.__dni = self._validar_dni(dni)
        self.nombres = nombres
        self.__fecha_nacimiento = fecha_nacimiento
        self.telefono = telefono
        self.__historia = HistoriaClinica()
        
    def _validar_dni(self, dni):
        if not dni or len(str(dni)) != 8 or not str(dni).isdigit():
            raise DatoInvalidoError("El DNI debe tener exactamente 8 dígitos.")
        return str(dni)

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
        
    def es_mismo_paciente(self, otro):
        return hmac.compare_digest(self.__dni, otro.__dni)

    def __repr__(self):
        return f"Paciente(dni={self.dni_enmascarado}, nombres='{self.__nombres}')"