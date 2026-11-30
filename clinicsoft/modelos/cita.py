class Cita:
    """Representa una cita médica programada en el sistema."""
    def __init__(self, codigo, paciente, medico, fecha_hora):
        self.codigo = codigo
        self.paciente = paciente
        self.medico = medico
        self.fecha_hora = fecha_hora

    def __repr__(self):
        return f"Cita(codigo={self.codigo}, medico={self.medico._nombres}, fecha={self.fecha_hora})"