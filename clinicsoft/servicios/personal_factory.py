from clinicsoft.modelos.personal import Medico, Recepcionista
from clinicsoft.excepciones import DatoInvalidoError

class PersonalFactory:
    """Patrón Factory (PD-02) para instanciar el personal sin acoplar la interfaz."""
    @staticmethod
    def crear(tipo, dni, nombres, usuario, clave_hash):
        tipo_norm = tipo.strip().lower()
        if tipo_norm == "medico":
            return Medico(dni, nombres, usuario, clave_hash)
        elif tipo_norm == "recepcionista":
            return Recepcionista(dni, nombres, usuario, clave_hash)
        raise DatoInvalidoError(f"Tipo de personal desconocido: {tipo}")