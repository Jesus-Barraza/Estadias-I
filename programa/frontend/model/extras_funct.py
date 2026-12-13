#Importaciones
from backend.action import Licenses_categories
from backend.session import Users, Admin
import re

patron_correo = re.compile(r"\"?([a-zA-Z0-9.`?{}_-]+@\w+\.\w+)\"?")
patron_special = re.compile(r'[^a-zA-Z0-9 ]')

#Clase de categorías de licencia
class Categorias():
    #Función de crear categoría
    @staticmethod
    def crear_categoria(cat_name, cat_type, num_us, desc, url, per):
        if not cat_name or not cat_type or not num_us or not url or not per:
            return False, "Inserte datos correspondientes"

        try: 
            periodo = int(per)
            usuarios = int(num_us)
        except (ValueError, TypeError) as e:
            return False, f"{e}, Periodo y número de usuarios deben de ser números"

        return Licenses_categories.crear_categoria(cat_name, cat_type, usuarios, desc, url, periodo)

    #Función de modificar licencia
    @staticmethod
    def modificar_categoria(cat_id, cat_name, cat_type, num_us, desc, url, per):
        if not cat_name or not cat_type or not num_us or not url or not per:
            return False, "Inserte datos correspondientes"

        try: 
            per = int(per)
            num_us = int(num_us)
        except (ValueError, TypeError) as e:
            return False, f"{e}, Periodo y número de usuarios son números"
        
        return Licenses_categories.modificar_categoria(cat_id, cat_name, cat_type, num_us, desc, url, per)

    #Función de eliminación de categoría
    @staticmethod
    def eliminar_categoria(cat_id):
        return Licenses_categories.eliminar_categoria(cat_id)

    #Función de scroll de categorías
    @staticmethod
    def lista_categorias():
        return Licenses_categories.mostrar_categorias()

    #Función de datos específicos de categoría
    @staticmethod
    def especificar_categoria(cat_id):
        return Licenses_categories.specs_categoria(cat_id)

    #Función de búsqueda de verdad
    @staticmethod
    def busqueda_categorias(busqueda):
        return Licenses_categories.buscar_categorias(busqueda)

#Clase de usuarios
class Usuarios():
    #Mostrar el scroll de usuarios
    @staticmethod
    def lista_usuarios():
        return Users.scroll_users()

    #Mostrar el resultado de búsqueda de usuarios
    @staticmethod
    def buscar_usuarios(busqueda):
        return Users.scroll_users(busqueda)

#Clase de administración
class Administracion():
    #Registrar un nuevo usuario
    @staticmethod
    def registrar(nombre, correo, contrasena, confirmar, err_text):
        #Texto de fallo (si falla)
        failtext = "Error al verificar:"

        #Verificación de que haya algo
        if not nombre or not correo or not contrasena or not confirmar:
            failtext += "\nIngresa todos los datos."
            err_text.setText(failtext)
            return False

        #Verificadores de la contraseña
        fail = False
        space = False
        upper = False
        lower = False
        digit = False
        special = False

        #Verificación de contraseña por caracter
        for caracter in contrasena:
            if caracter.isspace() == True:
                space = True
                failtext += "\n-La contraseña no debe de llevar espacios"
            if caracter.isupper() == True:
                upper = True
            if caracter.islower() == True:
                lower = True
            if caracter.isdigit() == True:
                digit = True

        #Verificación de carácteres especiales
        if bool(patron_special.search(contrasena)):
            special = True

        #Fallo por contraseña
        if space or not upper or not lower or not digit or not special:
            fail = True

        #Los porque de los fallos
        if not upper:
            failtext += "\n-La contraseña debe de llevar mayúsculas" 

        if not lower:
            failtext += "\n-La contraseña debe de llevar minúsculas"

        if not digit:
            failtext += "\n-La contraseña debe de llevar números"

        if not special:
            failtext += "\n-La contraseña debe de llevar al menos un caracter especial"

        if len(contrasena) < 8:
            fail = True
            failtext += "\n-La contraseña debe de ser mínimo 8 carácteres"

        if contrasena != confirmar:
            fail = True
            failtext += "\n-Las contraseñas no coinciden"

        #Verificación de correo
        if not re.match(patron_correo, correo):
            failtext += "\n-Formato de correo inválido."
            fail = True

        #Fallo
        if fail:
            err_text.setText(failtext)
            return False

        # Si todo cumple        
        verity, message = Admin.register(nombre, correo, contrasena, 0)

        if not verity:
            failtext += f"\n {message}"
            err_text.setText(failtext)
            return False
        return True

    #Función para modificar usuarios (no contraseña)
    @staticmethod
    def modificar_usuario(ide, nombre, correo, admin):
        if not nombre or not correo: 
            return False, "Faltan datos correspondientes"

        if not re.match(patron_correo, correo):
            return False, "El correo es inválido"

        return Admin.modificar_usuario(ide, nombre, correo, admin)

    #Función para cambiar la contraseña
    @staticmethod
    def cambiar_contrasena(ide, contrasena, confirmar, err_text): 
        failtext = "Error al verificar: "
        
        if not contrasena or not confirmar:
            failtext += "\nIngresa todos los datos."
            err_text.setText(failtext)
            return False

        #Verificadores de la contraseña
        fail = False
        space = False
        upper = False
        lower = False
        digit = False
        special = False

        #Verificación de contraseña por caracter
        for caracter in contrasena:
            if caracter.isspace() == True:
                space = True
                failtext += "\n-La contraseña no debe de llevar espacios"
            if caracter.isupper() == True:
                upper = True
            if caracter.islower() == True:
                lower = True
            if caracter.isdigit() == True:
                digit = True

        #Verificación de carácteres especiales
        if bool(patron_special.search(contrasena)):
            special = True

        #Fallo por contraseña
        if space or not upper or not lower or not digit or not special:
            fail = True

        #Los porque de los fallos
        if not upper:
            failtext += "\n-La contraseña debe de llevar mayúsculas" 

        if not lower:
            failtext += "\n-La contraseña debe de llevar minúsculas"

        if not digit:
            failtext += "\n-La contraseña debe de llevar números"

        if not special:
            failtext += "\n-La contraseña debe de llevar al menos un caracter especial"

        if len(contrasena) < 8:
            fail = True
            failtext += "\n-La contraseña debe de ser mínimo 8 carácteres"

        if contrasena != confirmar:
            fail = True
            failtext += "\n-Las contraseñas no coinciden"

        #Fallo
        if fail:
            err_text.setText(failtext)
            return False

        # Si todo cumple        
        verity, message = Admin.cambiar_contrasena(ide, contrasena)

        if not verity:
            failtext += f"\n {message}"
            err_text.setText(failtext)
            return False
        return True

    #Función para asignar admin
    @staticmethod
    def cambiar_admin(ide):
        return Admin.conceder_admin(ide)

    #Función para ver si eliminan la cuenta
    @staticmethod
    def eliminar_cuenta(ide):
        return Admin.retirar_usuario(ide)

    #Función para traer datos específicos del usuario
    @staticmethod
    def usuario_específico(ide):
        return Admin.mostrar_usuario(ide)