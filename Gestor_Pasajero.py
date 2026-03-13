class Pasajero:
    def __init__(self, id_pasajero, nombre, pasaporte):
        self.id_pasajero = int(id_pasajero)
        self.nombre = nombre
        self.pasaporte = pasaporte

class PasajeroDB:
    ARCHIVO = "pasajeros.txt"

    def obtener_todos(self):
        pasajeros = []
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
                        id_p, nombre, pasaporte = partes
                        # Verificar y convertir ID a int
                        int(id_p)  # Solo para validar, lanza ValueError si no es entero
                        # Verificar strings no vacíos
                        if not nombre.strip() or not pasaporte.strip():
                            raise ValueError("Nombre o pasaporte vacío")
                        pasajeros.append(Pasajero(int(id_p), nombre, pasaporte))
                    except ValueError as ve:
                        errores.append(f"Línea {num_linea}: {str(ve)} (línea: '{linea}')")
                    except Exception as ex:
                        errores.append(f"Línea {num_linea}: Error inesperado - {str(ex)} (línea: '{linea}')")
        except FileNotFoundError:
            pass  # Archivo no existe: vacío, sin errores
        return pasajeros, errores  # Retorna tupla: datos válidos + errores

    def generar_id(self):
        pasajeros, _ = self.obtener_todos()  # Ignora errores para generación
        if not pasajeros:
            return 1
        ids = [p.id_pasajero for p in pasajeros]
        return max(ids) + 1

    def existe_id(self, id_check):
        pasajeros, _ = self.obtener_todos()  # Ignora errores
        return any(p.id_pasajero == int(id_check) for p in pasajeros)

    def guardar(self, pasajero: Pasajero):
        # Verificar unicidad (aunque id se genera automáticamente)
        if self.existe_id(pasajero.id_pasajero):
            raise ValueError("Este usuario ya presenta ese ID")
        with open(self.ARCHIVO, "a", encoding="utf-8") as f:
            f.write(f"{pasajero.id_pasajero},{pasajero.nombre},{pasajero.pasaporte}\n")

    def sobrescribir_todos(self, lista_pasajeros):
        with open(self.ARCHIVO, "w", encoding="utf-8") as f:
            for p in lista_pasajeros:
                f.write(f"{p.id_pasajero},{p.nombre},{p.pasaporte}\n")