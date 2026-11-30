from functools import reduce

def consultas_de_especialidad(consultas, especialidad):
    return list(filter(lambda c: c.especialidad == especialidad, consultas))

def montos_de_consultas(consultas):
    return list(map(lambda c: c.monto, consultas))

def total_ingresos(consultas):
    return reduce(lambda total, monto: total + monto,
                  montos_de_consultas(consultas), 0.0)

def ingresos_por_especialidad(consultas):
    def acumular(resultado, consulta):
        return {
            **resultado,
            consulta.especialidad: resultado.get(consulta.especialidad, 0.0) + consulta.monto
        }
    return reduce(acumular, consultas, {})