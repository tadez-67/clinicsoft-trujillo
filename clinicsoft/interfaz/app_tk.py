import tkinter as tk
from tkinter import messagebox
from clinicsoft.excepciones import ClinicSoftError
from clinicsoft.modelos.paciente import Paciente
from clinicsoft.servicios.registro import RegistroClinicSoft

class AppClinicSoft:
    """Interfaz gráfica orientada a eventos usando Tkinter (DD-03)."""
    def __init__(self, root):
        self.root = root
        self.root.title("ClinicSoft-Trujillo | Gestión de Pacientes")
        self.root.geometry("450x300")
        self.registro = RegistroClinicSoft.obtener_instancia()

        # Componentes de la interfaz
        tk.Label(root, text="Registro Rápido de Pacientes", font=("Arial", 12, "bold")).pack(pady=10)

        tk.Label(root, text="DNI (8 dígitos):").pack()
        self.entry_dni = tk.Entry(root, width=30)
        self.entry_dni.pack(pady=5)

        tk.Label(root, text="Nombres y Apellidos:").pack()
        self.entry_nombres = tk.Entry(root, width=30)
        self.entry_nombres.pack(pady=5)

        # Botón de registro (Orientado a eventos)
        self.btn_registrar = tk.Button(root, text="Registrar Paciente", bg="#4CAF50", fg="white", command=self.al_registrar)
        self.btn_registrar.pack(pady=15)

        # Evento de teclado (<Return>)
        self.root.bind("<Return>", lambda event: self.al_registrar())

    def al_registrar(self):
        dni = self.entry_dni.get().strip()
        nombres = self.entry_nombres.get().strip()
        try:
            paciente = Paciente(dni, nombres, "2000-01-01", "999999999")
            self.registro.registrar_paciente(paciente)
            messagebox.showinfo("Éxito", f"Paciente registrado correctamente:\n{paciente.dni_enmascarado}")
            self.entry_dni.delete(0, tk.END)
            self.entry_nombres.delete(0, tk.END)
        except ClinicSoftError as error:
            messagebox.showerror("Error Controlado", str(error))

if __name__ == "__main__":
    root = tk.Tk()
    app = AppClinicSoft(root)
    root.mainloop()