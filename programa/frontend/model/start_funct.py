from backend.session import Users, Admin
import re

patron_correo = re.compile(r"\"?([a-zA-Z0-9.`?{}_-]+@\w+\.\w+)\"?")
patron_special = re.compile(r'[^a-zA-Z0-9 ]')

def validar_login(correo, contrasena, err_text):

    #Texto de fallo (si falla)
    failtext = "Error al verificar:"

    #Verificación de que haya algo
    if not correo or not contrasena:
        failtext += "\nIngresa tu correo y contraseña."
        err_text.setText(failtext)
        return False, False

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

    #Verificación de correo
    if not re.match(patron_correo, correo):
        failtext += "\n-Formato de correo inválido."
        fail = True

    #Fallo
    if fail:
        err_text.setText(failtext)
        return False, False

    # Si todo cumple        
    verity, is_admin = Users.login(correo, contrasena)

    if not verity:
        failtext += f"\n {is_admin}"
        err_text.setText(failtext)
        return False, False
    return True, is_admin

def buscar_admin():
    verity, message = Users.search_admin()

    if message:
        return False, message

    return verity, ""

def new_register(nombre, correo, contrasena, confirmar, err_text):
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
    verity, message = Admin.register(nombre, correo, contrasena, 1)

    if not verity:
        failtext += f"\n {message}"
        err_text.setText(failtext)
        return False
    return True