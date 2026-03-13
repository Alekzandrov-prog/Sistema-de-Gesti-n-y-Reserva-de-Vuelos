class Vuelo:
    def __init__(self, id_vuelo, destino, fecha):
        self.id_vuelo = int(id_vuelo)
        self.destino = destino
        self.fecha = fecha  # string YYYY-MM-DD

class VueloDB:
    ARCHIVO = "vuelos.txt"

    def obtener_todos(self):
        vuelos = []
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
                        if len(partes) != 3:
                            raise ValueError(f"Formato inválido: se esperan 3 campos, encontrados {len(partes)}")
                        idv, destino, fecha = partes
                        # Verificar y convertir ID a int
                        int(idv)  # Solo para validar, lanza ValueError si no es entero
                        # Verificar destino no vacío
                        if not destino.strip():
                            raise ValueError("Destino vacío")
                        # Validar fecha básica
                        if len(fecha) != 10 or fecha.count('-') != 2:
                            raise ValueError("Formato de fecha inválido (debe ser YYYY-MM-DD)")
                        vuelos.append(Vuelo(int(idv), destino, fecha))
                    except ValueError as ve:
                        errores.append(f"Línea {num_linea}: {str(ve)} (línea: '{linea}')")
                    except Exception as ex:
                        errores.append(f"Línea {num_linea}: Error inesperado - {str(ex)} (línea: '{linea}')")
        except FileNotFoundError:
            pass  # Archivo no existe: vacío, sin errores
        return vuelos, errores  # Retorna tupla: datos válidos + errores

    def generar_id_vuelo(self):
        vuelos, _ = self.obtener_todos()  # Ignora errores para generación
        if not vuelos:
            return 1
        ids = [v.id_vuelo for v in vuelos]
        return max(ids) + 1

    def existe_id(self, id_check):
        vuelos, _ = self.obtener_todos()  # Ignora errores
        return any(v.id_vuelo == int(id_check) for v in vuelos)

    def guardar(self, vuelo: Vuelo):
        if self.existe_id(vuelo.id_vuelo):
            raise ValueError("Este vuelo ya presenta ese ID")
        with open(self.ARCHIVO, "a", encoding="utf-8") as f:
            f.write(f"{vuelo.id_vuelo},{vuelo.destino},{vuelo.fecha}\n")

    def sobrescribir_todos(self, lista_vuelos):
        with open(self.ARCHIVO, "w", encoding="utf-8") as f:
            for v in lista_vuelos:
                f.write(f"{v.id_vuelo},{v.destino},{v.fecha}\n")
