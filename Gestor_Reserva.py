class Reserva:
    def __init__(self, id_reserva, id_vuelo, id_pasajero, fecha_reserva):
        self.id_reserva = int(id_reserva)
        self.id_vuelo = int(id_vuelo)
        self.id_pasajero = int(id_pasajero)
        self.fecha_reserva = fecha_reserva  # string YYYY-MM-DD

class ReservaDB:
    ARCHIVO = "reserva.txt"

    def obtener_todos(self):
        reservas = []
        errores = []  # Lista para recolectar errores de parsing
        try:
            with open(self.ARCHIVO, "r", encoding="utf-8") as f:
                for num_linea, linea in enumerate(f, start=1):  # Enumerar para identificar línea
                    linea = linea.strip()
                    if not linea:
                        continue
                    try:
                        # Intentar split y conversión
                        partes = linea.split(",")
                        if len(partes) != 4:
                            raise ValueError(f"Formato inválido: se esperan 4 campos, encontrados {len(partes)}")
                        idr, idv, idp, fecha = partes
                        # Verificar y convertir IDs a int
                        int(idr)  # Solo para validar, lanza ValueError si no es entero
                        int(idv)
                        int(idp)
                        # Opcional: validar fecha básica (puedes expandir)
                        if len(fecha) != 10 or fecha.count('-') != 2:
                            raise ValueError("Formato de fecha inválido")
                        reservas.append(Reserva(int(idr), int(idv), int(idp), fecha))
                    except ValueError as ve:
                        errores.append(f"Línea {num_linea}: {str(ve)} (línea: '{linea}')")
                    except Exception as ex:
                        errores.append(f"Línea {num_linea}: Error inesperado - {str(ex)} (línea: '{linea}')")
        except FileNotFoundError:
            pass  # Archivo no existe: vacío, sin errores
        return reservas, errores  # Retorna tupla: datos válidos + errores

    def generar_id_reserva(self):
        reservas, _ = self.obtener_todos()  # Ignora errores para generación
        if not reservas:
            return 1
        ids = [r.id_reserva for r in reservas]
        return max(ids) + 1

    def existe_id(self, id_check):
        reservas, _ = self.obtener_todos()  # Ignora errores
        return any(r.id_reserva == int(id_check) for r in reservas)

    def guardar(self, reserva: Reserva):
        if self.existe_id(reserva.id_reserva):
            raise ValueError("Esta reserva ya presenta ese ID")
        with open(self.ARCHIVO, "a", encoding="utf-8") as f:
            f.write(f"{reserva.id_reserva},{reserva.id_vuelo},{reserva.id_pasajero},{reserva.fecha_reserva}\n")

    def sobrescribir_todos(self, lista_reservas):
        with open(self.ARCHIVO, "w", encoding="utf-8") as f:
            for r in lista_reservas:
                f.write(f"{r.id_reserva},{r.id_vuelo},{r.id_pasajero},{r.fecha_reserva}\n")