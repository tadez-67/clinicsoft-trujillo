class ClinicSoftError(Exception):
    """Excepción base del dominio ClinicSoft."""
    pass

class PacienteDuplicadoError(ClinicSoftError):
    pass

class CitaCruzadaError(ClinicSoftError):
    pass

class DatoInvalidoError(ClinicSoftError):
    pass

class AccesoDenegadoError(ClinicSoftError):
    pass

class ConfiguracionError(ClinicSoftError):
    pass