class Comprobante:
    """Representa el comprobante de pago generado por una consulta."""
    def __init__(self, codigo, consulta, total):
        self.codigo = codigo
        self.consulta = consulta
        self.total = total