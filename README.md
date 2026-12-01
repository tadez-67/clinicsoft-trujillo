CLINICSOFT-TRUJILLO

Sistema académico para la gestión básica de pacientes, citas, consultas médicas y reportes de ingresos de la Clínica Primavera, ubicada en Trujillo.

El proyecto fue desarrollado en Python aplicando programación orientada a objetos, programación funcional y programación orientada a eventos.

FUNCIONALIDADES:

ClinicSoft-Trujillo permite
-Registrar pacientes.
-Validar que el DNI tenga exactamente 8 dígitos.
-Mostrar el DNI enmascarado.
-Impedir el registro de pacientes duplicados.
-Listar los pacientes registrados.
-Registrar personal médico y de recepción.
-Programar citas médicas.
-Detectar citas cruzadas del mismo médico.
-Registrar consultas médicas.
-Cifrar los diagnósticos mediante Fernet.
-Restringir el acceso al diagnóstico según el rol.
-Generar reportes de ingresos.
-Calcular ingresos por especialidad.
-Ejecutar pruebas automatizadas con pytest.
-Programar citas solicitando código, DNI, fecha y hora.
-Listar las citas programadas.
-Validar que la cita corresponda a un paciente registrado.
-Rechazar fechas anteriores a la fecha actual.
-Detectar cruces de horario del médico.

TECNOLOGÍAS UTILIZADAS:

-Python 3.14
-Visual Studio Code
-Git
-GitHub
-pytest
-cryptography
-Fernet
-Tkinter
-SQLite

PARADIGMAS UTILIZADOS:

PROGRAMACIÓN ORIENTADA A OBJETOS

Se utiliza para representar las entidades principales:
-Paciente
-Historia clínica
-Personal
-Médico
-Recepcionista
-Cita
-Consulta
-Comprobante

PROGRAMACIÓN FUNCIONAL

Se utiliza en los reportes mediante:
-filter
-map
-reduce

PROGRAMACIÓN ORIENTADA A EVENTOS

Se aplica en la interfaz gráfica construida con Tkinter, mediante botones, eventos y cuadros de mensajes.

ESTRUCTURA DEL PROYECTO:

clinicsoft-trujillo/

├── clinicsoft/

│   ├── interfaz/

│   │   └── app_tk.py

│   ├── modelos/

│   │   ├── cita.py

│   │   ├── comprobante.py

│   │   ├── consulta.py

│   │   ├── paciente.py

│   │   └── personal.py

│   ├── seguridad/

│   │   └── cifrado.py

│   ├── servicios/

│   │   ├── personal_factory.py

│   │   ├── registro.py

│   │   └── reporte_ingresos.py

│   └── excepciones.py

├── tests/

│   └── test_clinicsoft.py

├── main.py

├── requirements.txt

├── .env.example

├── .gitignore

└── README.md
