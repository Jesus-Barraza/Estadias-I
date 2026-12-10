#Importaciones
from backend.db.conexiondb import *
from importlib import import_module
PasswordHasher = import_module("argon2").PasswordHasher
from argon2.exceptions import VerifyMismatchError

ph = PasswordHasher()

#Funciones regulares de usuarios
class Users():
    @staticmethod
    def login(mail, password):
        try:
            cursor.execute("""SELECT us_pass, admin 
                FROM users
                WHERE us_mail = ?;
            """,
            [mail, ]
            )
            user = cursor.fetchone()

            if not user:
                return False, "Correo o contraseña incorrectos"
            
            try:
                ph.verify(user[0], password)
                return True, bool(user[1])
            except VerifyMismatchError:
                return False, "Correo o contraseña incorrectos"
            
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def search_admin():
        try:
            cursor.execute("""SELECT 1
                FROM users
                WHERE admin = 1;
            """)
            exist = cursor.fetchall()

            if not exist:
                return False, ""

            return True, ""
        except Exception as e:
            return True, f"Error: {e}"

    def scroll_users():
        try:
            cursor.execute("""SELECT us_id, us_name, us_mail, admin
                FROM users
            """)
            scroll = cursor.fetchall()
            return True, scroll
        except Exception as e:
            return False, f"Error: {e}"

    def search_users(idea):
        try:
            cursor.execute("""SELECT us_id, us_name, us_mail, admin
                FROM users
                WHERE us_name like '%' || ? || '%'
            """, 
            [idea, ]
            )
            scroll = cursor.fetchall()
            return True, scroll
        except Exception as e:
            return False, f"Error: {e}"


#Funciones de admin en usuarios
class Admin():
    @staticmethod
    def register(us_name, us_mail, password, admin):
        try:
            us_pass = ph.hash(password)
            cursor.execute("""INSERT INTO users
                (us_name, us_mail, us_pass, admin)
                VALUES 
                (?, ?, ?, ?);
            """,
            [us_name, us_mail, us_pass, admin]
            )
            conexion.commit()
            return True, "La "
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def conceder_admin(us_id):
        try:
            cursor.execute("""SELECT admin
                FROM users
                WHERE us_id = ?;
            """,
            [us_id]
            )
            status = cursor.fetchone()
            if not status:
                return False, "No se encontró un usuario"
            if status[0] == 0:
                new_status=1
                message = "Se ha asignado administrador"
            else:
                new_status=0
                message = "Se ha removido administrador"
            cursor.execute("""UPDATE users
                SET admin = ?
                WHERE us_id = ?;
            """,
            [new_status, us_id]
            )
            conexion.commit()
            return True, message
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def cambiar_contrasena(us_id, password):
        try:
            us_pass = ph.hash(password)
            cursor.execute("""UPDATE users
                SET us_pass = ?
                WHERE us_id = ?
            """,
            [us_pass, us_id]
            )
            conexion.commit()
            return True, "Se cambió la contraseña correctamente"
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def modificar_usuario(us_id, us_name, us_mail, admin):
        try:
            cursor.execute("""UPDATE users
                SET us_name = ?, us_mail = ?, admin = ?
                WHERE us_id = ?
            """,
            [us_name, us_mail, admin, us_id]
            )
            conexion.commit()
            return True, "Se actualizó al usuario correctamente"
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def retirar_usuario(us_id):
        try:
            cursor.execute("""DELETE FROM users
                WHERE us_id = ?
            """,
            [us_id]
            )
            conexion.commit()
            return True, "Se eliminó el usuario correctamente"
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def mostrar_usuario(us_id):
        try:
            cursor.execute("""SELECT us_id, us_name, us_mail, admin
                FROM users
                WHERE us_id = ?
            """,
            [us_id, ])
            scroll = cursor.fetchone()
            return True, scroll
        except Exception as e:
            return False, f"Error: {e}"
