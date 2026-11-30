from clinicsoft.excepciones import AccesoDenegadoError

class Consulta:
    """Representa una consulta médica con diagnóstico cifrado (Seguridad de datos)."""
    def __init__(self, codigo, especialidad, monto, diagnostico, cifrador):
        self.codigo = codigo
        self.especialidad = especialidad
        self.monto = float(monto)
        self.__diagnostico_cifrado = cifrador.cifrar(diagnostico)

    def leer_diagnostico(self, cifrador, personal):
        if personal.descripcion_rol() != "Médico":
            raise AccesoDenegadoError("El perfil no puede ver diagnósticos.")
        return cifrador.descifrar(self.__diagnostico_cifrado).decode("utf-8")

    def __repr__(self):
        return f"Consulta(codigo={self.codigo}, diagnostico=[CIFRADO])"