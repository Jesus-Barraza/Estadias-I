#Importaciones
import sqlite3
from contextlib import closing
from importlib import import_module
from pathlib import Path
PasswordHasher = import_module("argon2").PasswordHasher
from argon2.exceptions import VerifyMismatchError
import os

ph = PasswordHasher()

APPDATA_DIR = Path(
    os.environ.get("APPDATA")
    or (Path.home() / "AppData" / "Roaming")
) / "Programa-de-licencias"
DATABASE_PATH = APPDATA_DIR / "licencias.db"

#Funciones regulares de usuarios
class Users():
    @staticmethod
    def login(mail, password):
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                user = conexion.execute(
                    """SELECT us_pass, admin
                    FROM users
                    WHERE us_mail = ?;
                    """,
                    [mail],
                ).fetchone()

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
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                exist = conexion.execute(
                    """SELECT 1
                    FROM users
                    WHERE admin = 1;
                    """
                ).fetchone()

            if not exist:
                return False, ""

            return True, ""
        except Exception as e:
            return False, f"Error: {e}"

    def scroll_users():
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                cursor = conexion.execute("""SELECT us_id, us_name, us_mail, admin
                    FROM users
                """)
                scroll = cursor.fetchall()
            return True, scroll
        except Exception as e:
            return False, f"Error: {e}"

    def search_users(idea):
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                scroll = conexion.execute("""SELECT us_id, us_name, us_mail, admin
                    FROM users
                    WHERE us_name like '%' || ? || '%'
                """, 
                [idea, ]
                ).fetchall()
            return True, scroll
        except Exception as e:
            return False, f"Error: {e}"


#Funciones de admin en usuarios
class Admin():
    @staticmethod
    def register(us_name, us_mail, password, admin):
        try:
            us_pass = ph.hash(password)
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                conexion.execute("""INSERT INTO users
                    (us_name, us_mail, us_pass, admin)
                    VALUES
                    (?, ?, ?, ?);
                    """,
                    [us_name, us_mail, us_pass, admin]
                )
                conexion.commit()
            return True, "La cuenta se ha creado con éxito"
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def conceder_admin(us_id):
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                status = conexion.execute("""SELECT admin
                    FROM users
                    WHERE us_id = ?;
                """,
                [us_id]
                ).fetchone()
            if not status:
                return False, "No se encontró un usuario"
            if status[0] == 0:
                new_status=1
                message = "Se ha asignado administrador"
            else:
                new_status=0
                message = "Se ha removido administrador"
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                conexion.execute("""UPDATE users
                    SET admin = ?
                    WHERE us_id = ?;
                """,
                [new_status, us_id]
                )
            return True, message
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def cambiar_contrasena(us_id, password):
        try:
            us_pass = ph.hash(password)
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                conexion.execute("""UPDATE users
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
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                conexion.execute("""UPDATE users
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
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                conexion.execute("""DELETE FROM users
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
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                scroll = conexion.execute("""SELECT us_id, us_name, us_mail, admin
                    FROM users
                    WHERE us_id = ?
                """,
                [us_id, ]
                ).fetchone()
            return True, scroll
        except Exception as e:
            return False, f"Error: {e}"