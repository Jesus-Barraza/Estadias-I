#Importaciones
from backend.action import Licenses, Clients, Licenses_categories
from backend.db.credential_store import load_or_create_key
from backend.db.paths import DATABASE_PATH
from cryptography.fernet import Fernet
from datetime import date, timedelta
from pathlib import Path
import re
import sys

#Patrones
patron_correo = re.compile(r"\"?([a-zA-Z0-9.`?{}_-]+@\w+\.\w+)\"?")
patron_fecha = re.compile(r"^\d{4}-\d{2}-\d{2}$")
patron_telefono = re.compile(
    r"(?:\+\d{1,3}|\(\+?\d{1,3}\))?[\s.-]*(?:\(\d{1,4}\)|\d)[\d\s.-]*"
)

_KEY_PATH = Path(__file__).resolve().parents[2] / "secret.key"

_legacy_key_paths = [_KEY_PATH]
if getattr(sys, "frozen", False):
    _legacy_key_paths.append(Path(sys.executable).resolve().parent / "secret.key")

key = load_or_create_key(DATABASE_PATH, _legacy_key_paths)

#Clase de clientes
class Clientes():
    #Función de crear cliente
    @staticmethod
    def crear_cliente(nombre, correo, telefono):
        if not nombre:
            return False, "Inserte un nombre obligatorio"

        if correo and not re.match(patron_correo, correo):
            return False, "El correo es inválido"

        if telefono and (
            not patron_telefono.fullmatch(telefono)
            or not 8 <= sum(caracter.isdigit() for caracter in telefono) <= 15
        ):
            return False, "El teléfono es inválido"

        return Clients.anadir_cliente(nombre, correo, telefono)

    #Función de modificar cliente
    @staticmethod
    def modificar_cliente(uuid, nombre, correo, telefono):
        if not nombre:
            return False, "Inserte un nombre obligatorio"

        if correo and not re.match(patron_correo, correo):
            return False, "El correo es inválido"

        if telefono and (
            not patron_telefono.fullmatch(telefono)
            or not 8 <= sum(caracter.isdigit() for caracter in telefono) <= 15
        ):
            return False, "El teléfono es inválido"

        return Clients.actualizar_cliente(uuid, nombre, correo, telefono)

    @staticmethod
    def eliminar_cliente(uuid):
        return Clients.cancelar_cliente(uuid)

    #Mostrar la lista de clientes completa
    def lista_clientes():
        confirm, textlist = Clients.scroll_cliente()

        return confirm, textlist

    #Función para seleccionar clientes (mini)
    def select_clientes():
        confirm, textlist = Clients.scroll_cliente()

        return confirm, textlist

    def nombre_cliente(ide):
        confirm, name = Clients.name_cliente(ide)

        return confirm, name[0]

    #Función para seleccionar a un cliente específico
    def cliente_especifico(ide):
        confirm, textlist = Clients.cliente_especifico(ide)

        return confirm, textlist

    #Función para buscar clientes
    def buscar_clientes(idea):
        if not idea:
            confirm, textlist = Clients.scroll_cliente()
        else:
            confirm, textlist = Clients.busqueda_cliente(idea)

        return confirm, textlist

#Clase de categorías
class Categorias():
    #Función de crear categoría (WIP)
    def crear_categoria():
        nombre = "Temp"
        tipo = "Individual"
        usuarios = 1
        descripcion = "Licencia temporal para poder hacer las pruebas"
        zelda = "https://utd.edu.mx/"
        periodo = 12

        check, message = Licenses_categories.crear_categoria(nombre, tipo, usuarios, descripcion, zelda, periodo)

        return check, message
    #Función de selección de categoría
    def select_categoria():
        confirm, textlist = Licenses_categories.mini_categoria()

        return confirm, textlist

    #Función para mostrar la fecha de una categoría
    def fecha_categoria(ide):
        confirm, textlist = Licenses_categories.category_date(ide)

        return confirm, textlist

    def nombre_categoria(ide):
        confirm, textlist = Licenses_categories.category_name(ide)

        if textlist is None:
            return False, "No se encontró a nadie de la lista"

        if isinstance(textlist, tuple):
            nametext = confirm, f"{textlist[0]} {textlist[1]}"
            return nametext

        return confirm, textlist

    def hipervinculo_categoria(ide):
        confirm, textlist = Licenses_categories.category_link(ide)

        if confirm and textlist:
            return confirm, textlist[0]

        return confirm, None

#Clase de licencias
class Licencias():
    #Primera función para crear una licencia
    def crear_licencia1(cli_uuid, cat_id, correo, contrasena):
        if not cli_uuid or not cat_id or not correo or not contrasena:
            return False, "Faltan datos correspondientes"

        if not re.match(patron_correo, correo):
            return False, "Formato del correo inválido"

        return True, [cli_uuid, cat_id, correo, contrasena]

    #Segunda función para crear una licencia
    def crear_licencia2(cli_uuid, cat_id, correo, contrasena, clave, inicio, caducidad):
        cipher = Fernet(key)

        if not clave or not inicio or not caducidad:
            return False, "Faltan datos correspondientes"

        if not patron_fecha.fullmatch(inicio) or not patron_fecha.fullmatch(caducidad):
            return False, "Formato de fecha incorrecto, introducir como yyyy-mm-dd"

        cifra = cipher.encrypt(contrasena.encode())
        llave = cipher.encrypt(clave.encode())

        return Licenses.crear_licencia(cli_uuid, cat_id, correo, cifra, llave, inicio, caducidad)

    #Modificar la licencia
    def modificar_licencia(lic_id, cli_uuid, cat_id, correo, contrasena, clave, inicio, caducidad):
        cipher = Fernet(key)

        if not cli_uuid or not cat_id or not correo or not contrasena or not clave or not inicio or not caducidad:
            return False, "Faltan datos correspondientes"

        if not re.match(patron_correo, correo):
            return False, "Formato del correo inválido"

        if not patron_fecha.fullmatch(inicio) or not patron_fecha.fullmatch(caducidad):
            return False, "Formato de fecha incorrecto, introducir como yyyy-mm-dd"
        
        cifra = cipher.encrypt(contrasena.encode())
        llave = cipher.encrypt(clave.encode())

        confirm, text = Licenses.modificar_licencia(lic_id, cli_uuid, cat_id, correo, cifra, llave, inicio, caducidad)

        return confirm, text

    #Función para actualizar licencia
    def actualizar_licencia(lic_id, clave, inicio, caducidad):
        cipher = Fernet(key)

        if not clave or not inicio or not caducidad:
            return False, "Faltan datos correspondientes"

        if not patron_fecha.fullmatch(inicio) or not patron_fecha.fullmatch(caducidad):
            return False, "Formato de fecha incorrecto, introducir como yyyy-mm-dd"

        llave = cipher.encrypt(clave.encode())

        return Licenses.actualizar_licencia(lic_id, llave, inicio, caducidad)

    #Función de borrar licencia
    def eliminar_licencia(ide):
        return Licenses.borrar_licencia(ide)

    #Función para enlistar las licencias
    def lista_licencias():
        confirm, scrolltext = Licenses.scroll_licencia()

        return confirm, scrolltext

    #Licencia específica (para funciones de modificar)
    def licencia_especifica(ide):
        confirm, textlist = Licenses.specs_licencia(ide)
        cipher = Fernet(key)

        if not isinstance(textlist, str):
            textlist = list(textlist)
            textlist[3] = cipher.decrypt(textlist[3]).decode("utf-8")
            textlist[4] = cipher.decrypt(textlist[4]).decode("utf-8")

        return confirm, textlist

    #Función de la búsqueda de la licencia
    def buscar_licencias(idea):
        if not idea:
            confirm, textlist = Licenses.scroll_licencia()
        else:
            confirm, textlist = Licenses.buscar_licencia(idea)

        return confirm, textlist

    #Función para obtener las licencias de un cliente
    def licencias_clientes(uuid):
        confirm, client, scroll = Clients.vista_cliente(uuid)

        return confirm, client, scroll

    #Función para enlistar las licencias expiradas
    def licencias_expiradas():
        confirm, scrolltext = Licenses.scroll_licencia()

        if not confirm or isinstance(scrolltext, str):
            return confirm, scrolltext

        hoy = date.today()
        expiradas = [
            licencia
            for licencia in scrolltext
            if date.fromisoformat(licencia[4]) <= hoy
        ]

        return confirm, expiradas

    #Función para enlistar las licencias por expirar
    def licencias_por_expirar():
        confirm, scrolltext = Licenses.scroll_licencia()

        if not confirm or isinstance(scrolltext, str):
            return confirm, scrolltext

        hoy = date.today()
        limite = hoy + timedelta(days=10)
        por_expirar = [
            licencia
            for licencia in scrolltext
            if hoy < date.fromisoformat(licencia[4]) <= limite
        ]

        return confirm, por_expirar