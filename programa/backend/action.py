#Importaciones
from backend.db.conexiondb import *
import uuid
#from argon2 import PasswordHasher
from importlib import import_module
PasswordHasher = import_module("argon2").PasswordHasher
from argon2.exceptions import VerifyMismatchError

ph = PasswordHasher()

#Acciones de las categorías de las licencias
class Licenses_categories():
    @staticmethod
    def crear_categoria(cat_name, cat_type, num_us, desc, url):
        try:
            cursor.execute("INSERT INTO licenses_category (cat_name, cat_type, num_us, desc, url) VALUES (?, ?, ?, ?, ?)",
            [cat_name, cat_type, num_us, desc, url]
            )
            conexion.commit()
            return True
        except Exception as e:
            print("Error:", e)
            return False

    @staticmethod
    def modificar_categoria(cat_id, cat_name, cat_type, num_us, desc, url):
        try:
            cursor.execute("UPDATE licenses_category SET cat_name = ?, cat_type = ?, num_us = ?, desc = ?, url = ? WHERE cat_id = ?",
            [cat_name, cat_type, num_us, desc, url, cat_id]
            )
            conexion.commit()
            return True
        except Exception as e:
            print("Error:", e)
            return False

    @staticmethod
    def eliminar_categoria(cat_id):
        try:
            cursor.execute("DELETE FROM licenses_category WHERE cat_id = ?",
            [cat_id, ]
            )
            conexion.commit()
            return True
        except Exception as e:
            print("Error:", e)
            return False

    @staticmethod
    def mostrar_categoria():
        try:
            cursor.execute("SELECT * FROM licenses_category")
            list = cursor.fetchall()
            return list
        except Exception as e:
            print("Error:", e)
            return []

    @staticmethod
    def scroll_categoria():
        try:
            cursor.execute("SELECT cat_id, cat_name, cat_type, num_us FROM licenses_category")
            list = cursor.fetchall()
            return list
        except Exception as e:
            print("Error:", e)
            return []

#Acciones hacia los clientes
class Clients():
    @staticmethod
    def anadir_cliente(cli_name, cli_mail, cli_phone):
        try:
            cli_uuid=str(uuid.uuid7())
            cursor.execute("INSERT INTO clients (cli_uuid, cli_name, cli_mail, cli_phone) VALUES (?, ?, ?, ?)",
            [cli_uuid, cli_name, cli_mail, cli_phone]
            )
            conexion.commit()
            return True
        except Exception as e:
            print("Error:", e)
            return False

    @staticmethod
    def actualizar_cliente(cli_uuid, cli_name, cli_mail, cli_phone):
        try:
            cursor.execute("UPDATE clients SET cli_name = ?, cli_mail = ?, cli_phone = ? WHERE cli_uuid = ?",
            [cli_name, cli_mail, cli_phone, cli_uuid]
            )
            conexion.commit()
            return True
        except Exception as e:
            print("Error:", e)
            return False

    @staticmethod
    def cancelar_cliente(cli_uuid):
        try:
            cursor.execute("DELETE FROM clients WHERE cli_uuid =?",
            [cli_uuid, ]
            )
            conexion.commit()
            return True
        except Exception as e:
            print("Error:", e)
            return False

    @staticmethod
    def scroll_cliente():
        try:
            cursor.execute("SELECT cli_uuid, cli_name FROM clients")
            list = cursor.fetchall()
            return list
        except Exception as e:
            print("Error:", e)
            return []

    @staticmethod
    def vista_cliente(cli_uuid):
        try:
            cursor.execute("SELECT * FROM clients WHERE cli_uuid = ?",
            [cli_uuid, ]
            )
            client = cursor.fetchone()
        except:
            client = []
        if not client:
            return client
        try:
            cursor.execute("SELECT ca.cat_name, ca.num_us, l.lic_id, l.cad FROM licenses AS l JOIN licenses_category AS ca ON ca.cat_id = l.fk_cat_id WHERE l.fk_cli_uuid = ?",
            [cli_uuid]
            )
            licenses = cursor.fetchall()
            return [client, licenses]
        except:
            return []
        
#Acciones de las licencias
class Licenses():
    @staticmethod
    def crear_licencia(fk_cli_uuid, fk_cat_id, lic_mail, lic_pass, key, start, cad):
        try:
            cursor.execute("INSERT INTO licenses (fk_cli_uuid, fk_cat_id, lic_mail, lic_pass, key, start, cad) VALUES (?, ?, ?, ?, ?, ?, ?)", 
            [fk_cli_uuid, fk_cat_id, lic_mail, lic_pass, key, start, cad]
            )
            conexion.commit()
            return True
        except Exception as e:
            print("Error:", e)
            return False

    @staticmethod
    def actualizar_licencia(lic_id, key, start, cad):
        try:
            cursor.execute("UPDATE licenses SET key = ?, start = ?, cad = ? WHERE lic_id = ?",
            [key, start, cad, lic_id]
            )
            conexion.commit()
            return True
        except Exception as e:
            print("Error:", e)
            return False

    @staticmethod
    def modificar_licencia(lic_id, fk_cli_uuid, fk_cat_id, lic_mail, lic_pass, key, start, cad):
        try:
            cursor.execute("UPDATE licenses SET fk_cli_uuid = ?, fk_cat_id = ?, lic_mail = ?, lic_pass = ?, key = ?, start = ?, cad = ? where lic_id = ?",
            [fk_cli_uuid, fk_cat_id, lic_mail, lic_pass, key, start, cad, lic_id]
            )
            conexion.commit()
            return True
        except Exception as e:
            print("Error:", e)
            return False

    @staticmethod
    def borrar_licencia(lic_id):
        try:
            cursor.execute("DELETE FROM licenses WHERE lic_id = ?",
            [lic_id]
            )
            conexion.commit()
            return True
        except Exception as e:
            print("Error:", e)
            return False

    @staticmethod
    def mostrar_credenciales(lic_id):
        try:
            cursor.execute("SELECT ca.url, l.lic_mail, l.lic_pass From licenses AS l JOIN licenses_category AS ca ON ca.cat_id = l.fk_cat_id WHERE lic_id = ?",
            [lic_id, ]
            )
            cred = cursor.fetchone()
            return cred
        except Exception as e:
            print("Error:", e)
            return []

    @staticmethod
    def scroll_licencia():
        try:
            cursor.execute("SELECT l.lic_id, ca.cat_name, ca.num_us, c.cli_name, l.cad FROM licenses AS l JOIN clients AS c ON c.cli_uuid = l.fk_cli_uuid JOIN licenses_category AS ca ON ca.cat_id = l.fk_cat_id")
            scroll = cursor.fetchall()
            return scroll
        except Exception as e:
            print("Error:", e)
            return []

#Funciones regulares de usuarios
class Users():
    @staticmethod
    def login(mail, password):
        try:
            cursor.execute("SELECT us_pass FROM users WHERE us_mail = ?",
            [mail, ]
            )
            us_pass = cursor.fetchone()

            if not us_pass:
                return False, "Correo o contraseña incorrectos"
            
            try:
                ph.verify(us_pass[0], password)
                return True, ""
            except VerifyMismatchError:
                return False, "Correo o contraseña incorrectos"
            
        except Exception as e:
            return False, f"Error: {e}"

    def search_users():
        try:
            cursor.execute("SELECT * FROM users WHERE admin = 1")
            exist = cursor.fetchall()

            if not exist:
                return False, ""

            return True, ""
        except Exception as e:
            return True, f"Error: {e}"

#Funciones de admin en usuarios
class Admin():
    @staticmethod
    def register(us_name, us_mail, password, admin):
        try:
            us_pass = ph.hash(password)
            cursor.execute("INSERT INTO users (us_name, us_mail, us_pass, admin) VALUES (?, ?, ?, ?)",
            [us_name, us_mail, us_pass, admin]
            )
            conexion.commit()
            return True, ""
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def conceder_admin(us_id):
        try:
            cursor.execute("SELECT admin FROM users WHERE us_id = ?",
            [us_id]
            )
            status = cursor.fetchone()
            if not status:
                return False
            if status[0] == 0:
                new_status=1
            else:
                new_status=0
            cursor.execute("UPDATE users SET admin = ? WHERE us_id = ?",
            [new_status, us_id]
            )
            conexion.commit()
            return True
        except Exception as e:
            print("Error:", e)
            return False

    @staticmethod
    def cambiar_contrasena(us_id, password):
        try:
            us_pass = ph.hash(password)
            cursor.execute("UPDATE users SET us_pass = ? WHERE us_id = ?",
            [us_pass, us_id]
            )
            conexion.commit()
            return True
        except Exception as e:
            print("Error:", e)
            return False

    @staticmethod
    def retirar_usuario(us_id):
        try:
            cursor.execute("DELETE FROM users WHERE us_id = ?",
            [us_id]
            )
            conexion.commit()
            return True
        except Exception as e:
            print("Error:", e)
            return False

    @staticmethod
    def mostrar_usuario():
        try:
            cursor.execute("SELECT us_id, us_mail, admin FROM users")
            scroll = cursor.fetchall()
            return scroll
        except Exception as e:
            print("Error:", e)
            return []
