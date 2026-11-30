from abc import ABC, abstractmethod

class Personal(ABC):
    """Clase abstracta base para el personal del centro de salud (Herencia R-01)."""
    def __init__(self, dni, nombres, usuario, clave_hash):
        self._dni = dni
        self._nombres = nombres
        self._usuario = usuario
        self._clave_hash = clave_hash

    @abstractmethod
    def descripcion_rol(self):
        pass

class Medico(Personal):
    def descripcion_rol(self):
        return "Médico"

class Recepcionista(Personal):
    def descripcion_rol(self):
        return "Recepcionista"