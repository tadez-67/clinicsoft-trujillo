import os
from cryptography.fernet import Fernet, InvalidToken
from clinicsoft.excepciones import ConfiguracionError

def enmascarar_dni(dni):
    """Enmascara el DNI mostrando solo los 2 últimos dígitos (Ley N.° 29733)."""
    dni_str = str(dni)
    return "******" + dni_str[-2:] if len(dni_str) >= 2 else "******"

class Cifrador:
    VARIABLE_CLAVE = "CLINICSOFT_CLAVE"

    def __init__(self, clave=None):
        valor = clave if clave else os.environ.get(self.VARIABLE_CLAVE, "").encode()
        if not valor:
            raise ConfiguracionError("Falta la clave de cifrado de ClinicSoft.")
        try:
            self.__fernet = Fernet(valor)
        except Exception:
            raise ConfiguracionError("La clave de cifrado no tiene un formato válido.")

    def cifrar(self, texto):
        return self.__fernet.encrypt(texto.encode("utf-8"))

    def descifrar(self, token):
        try:
            return self.__fernet.decrypt(token)
        except InvalidToken:
            raise ConfiguracionError("No se pudo descifrar el diagnóstico médico.")