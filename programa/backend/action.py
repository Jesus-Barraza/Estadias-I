#Importaciones
import sqlite3
from contextlib import closing
from pathlib import Path
import uuid
import os

APPDATA_DIR = Path(
    os.environ.get("APPDATA")
    or (Path.home() / "AppData" / "Roaming")
) / "Programa-de-licencias"
DATABASE_PATH = APPDATA_DIR / "licencias.db"

#Acciones de las categorías de las licencias
class Licenses_categories():
    @staticmethod
    def crear_categoria(cat_name, cat_type, num_us, desc, url, per):
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                conexion.execute("""INSERT INTO licenses_category
                    (cat_name, cat_type, num_us, desc, url, per)
                    VALUES (?, ?, ?, ?, ?, ?)
                """,
                [cat_name, cat_type, num_us, desc, url, per]
                )
                conexion.commit()
            return True, "Se ha creado la categoría con éxito"
        except Exception as e:
            print("Error:", e)
            return False, f"Error: {e}"

    @staticmethod
    def modificar_categoria(cat_id, cat_name, cat_type, num_us, desc, url, per):
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                conexion.execute("""UPDATE licenses_category 
                    SET cat_name = ?, cat_type = ?, num_us = ?, desc = ?, url = ?, per = ?
                    WHERE cat_id = ?
                """,
                [cat_name, cat_type, num_us, desc, url, per, cat_id]
                )
                conexion.commit()
            return True, "Se han exportado los datos con éxito"
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def eliminar_categoria(cat_id):
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                conexion.execute("""DELETE FROM licenses_category 
                    WHERE cat_id = ?
                """,
                [cat_id, ]
                )
                conexion.commit()
            return True
        except Exception as e:
            print("Error:", e)
            return False

    @staticmethod
    def mostrar_categorias():
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                list = conexion.execute("""SELECT * 
                    FROM licenses_category
                """).fetchall()
            return True, list
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def scroll_categoria():
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                list = conexion.execute("""SELECT cat_id, cat_name, cat_type, num_us, per
                    FROM licenses_category
                """).fetchall()
            return list
        except Exception as e:
            print("Error:", e)
            return []

    @staticmethod
    def mini_categoria():
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                list = conexion.execute("""SELECT cat_id, cat_name, cat_type
                    FROM licenses_category
                """).fetchall()
            return True, list
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def specs_categoria(cat_id):
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                cat = conexion.execute("""SELECT *
                    FROM licenses_category
                    WHERE cat_id = ?
                """,
                [cat_id, ]
                ).fetchone()
            return True, cat
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def category_date(cat_id):
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                date = conexion.execute("""SELECT per
                    FROM licenses_category
                    WHERE cat_id = ?
                """,
                [cat_id, ]
                ).fetchone()
            return True, date
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def category_name(cat_id):
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                name = conexion.execute("""SELECT cat_name, cat_type
                    FROM licenses_category
                    WHERE cat_id = ?
                """,
                [cat_id, ]
                ).fetchone()
            return True, name
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def category_link(cat_id):
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                link = conexion.execute("""SELECT url
                    FROM licenses_category
                    WHERE cat_id = ?
                """,
                [cat_id, ]
                ).fetchone()
            return True, link
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def buscar_categorias(busqueda):
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                search = conexion.execute("""
                    SELECT cat_id, cat_name, cat_type, num_us, desc, url, per
                    FROM licenses_category
                    WHERE (cat_name || ' ' || cat_type) LIKE '%' || ? || '%'
                    ORDER BY cat_name, cat_type
                """, (busqueda,)
                ).fetchall()
            return True, search
        except Exception as e:
            return False, f"Error: {e}"


#Acciones hacia los clientes
class Clients():
    @staticmethod
    def anadir_cliente(cli_name, cli_mail, cli_phone):
        try:
            cli_uuid = str(uuid.uuid7())
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                conexion.execute("""INSERT INTO clients
                    (cli_uuid, cli_name, cli_mail, cli_phone) 
                    VALUES (?, ?, ?, ?)
                """,
                [cli_uuid, cli_name, cli_mail, cli_phone]
                )
                conexion.commit()
            return True, "Se ha creado el cliente con éxito"
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def actualizar_cliente(cli_uuid, cli_name, cli_mail, cli_phone):
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                conexion.execute("""UPDATE clients 
                    SET cli_name = ?, cli_mail = ?, cli_phone = ? 
                    WHERE cli_uuid = ?
                """,
                [cli_name, cli_mail, cli_phone, cli_uuid]
                )
                conexion.commit()
            return True, "El cliente se ha actualizado con éxito"
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def cancelar_cliente(cli_uuid):
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                conexion.execute("PRAGMA foreign_keys = ON")
                with conexion:
                    conexion.execute(
                        "DELETE FROM licenses WHERE fk_cli_uuid = ?",
                        [cli_uuid],
                    )
                    cursor = conexion.execute(
                        "DELETE FROM clients WHERE cli_uuid = ?",
                        [cli_uuid],
                    )
                    if cursor.rowcount != 1:
                        raise ValueError("No se encontró el cliente")
            return True
        except Exception as e:
            print("Error:", e)
            return False
        
    @staticmethod
    def scroll_cliente():
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                list = conexion.execute("""SELECT cli_uuid, cli_name
                    FROM clients
                    ORDER BY cli_name;
                """).fetchall()
            return True, list
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def name_cliente(uuide):
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                name = conexion.execute("""SELECT cli_name
                    FROM clients
                    WHERE cli_uuid = ?
                """,
                [uuide, ]
                ).fetchone()
            return True, name
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def busqueda_cliente(busqueda):
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                list = conexion.execute("""SELECT cli_uuid, cli_name
                    FROM clients
                    WHERE cli_name LIKE '%' || ? || '%'
                    ORDER BY cli_name;
                """,
                [busqueda, ]
                ).fetchall()
            return True, list
        except Exception as e:
            return False, f"Error: {e}"

    def cliente_especifico(cli_uuid):
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                client = conexion.execute("""SELECT *
                    FROM clients
                    WHERE cli_uuid = ?
                """,
                [cli_uuid, ]
                ).fetchone()
            return True, client
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def vista_cliente(cli_uuid):
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                client = conexion.execute("""SELECT *
                    FROM clients
                    WHERE cli_uuid = ?
                """,
                [cli_uuid, ]
                ).fetchone()
        except Exception as e:
            client = f"Error: {e}"
        if isinstance(client, str):
            return False, client, []
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                licenses = conexion.execute("""SELECT ca.cat_name, ca.num_us, l.lic_id, l.cad
                    FROM licenses AS l 
                    JOIN licenses_category AS ca ON ca.cat_id = l.fk_cat_id 
                    WHERE l.fk_cli_uuid = ?
                """,
                [cli_uuid]
                ).fetchall()
            return True, client, licenses
        except:
            return False, client, "No hay licencias designadas al usuario"

#Acciones de las licencias
class Licenses():
    @staticmethod
    def crear_licencia(fk_cli_uuid, fk_cat_id, lic_mail, lic_pass, key, start, cad):
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                conexion.execute("""INSERT INTO licenses 
                    (fk_cli_uuid, fk_cat_id, lic_mail, lic_pass, key, start, cad) 
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, 
                [fk_cli_uuid, fk_cat_id, lic_mail, lic_pass, key, start, cad]
                )
                conexion.commit()
            return True, "Datos exportados con éxito"
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def actualizar_licencia(lic_id, key, start, cad):
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                conexion.execute("""UPDATE licenses 
                    SET key = ?, start = ?, cad = ? 
                    WHERE lic_id = ?
                """,
                [key, start, cad, lic_id]
                )
                conexion.commit()
            return True, "Licencia actualizada correctamente"
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def modificar_licencia(lic_id, fk_cli_uuid, fk_cat_id, lic_mail, lic_pass, key, start, cad):
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                conexion.execute("""UPDATE licenses 
                    SET fk_cli_uuid = ?, fk_cat_id = ?, lic_mail = ?, lic_pass = ?, key = ?, start = ?, cad = ? 
                    where lic_id = ?
                """,
                [fk_cli_uuid, fk_cat_id, lic_mail, lic_pass, key, start, cad, lic_id]
                )
                conexion.commit()
            return True, "Se ha modificado la licencia con éxito"
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def borrar_licencia(lic_id):
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                conexion.execute("""DELETE FROM licenses 
                    WHERE lic_id = ?
                """,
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
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                conexion.execute("""SELECT ca.url, l.lic_mail, l.lic_pass 
                    FROM licenses AS l 
                    JOIN licenses_category AS ca ON ca.cat_id = l.fk_cat_id 
                    WHERE lic_id = ?
                """,
                [lic_id, ]
                )
                cred = conexion.fetchone()
            return cred
        except Exception as e:
            print("Error:", e)
            return []

    @staticmethod
    def scroll_licencia():
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                scroll = conexion.execute("""SELECT l.lic_id, ca.cat_name, ca.cat_type, c.cli_name, l.cad 
                    FROM licenses AS l 
                    JOIN clients AS c ON c.cli_uuid = l.fk_cli_uuid 
                    JOIN licenses_category AS ca ON ca.cat_id = l.fk_cat_id 
                    ORDER BY l.cad;
                """).fetchall()
            return True, scroll
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def specs_licencia(lic_id):
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                item = conexion.execute("""SELECT fk_cli_uuid, fk_cat_id, lic_mail, lic_pass, key, start, cad
                FROM licenses
                WHERE lic_id = ?
                """,
                [lic_id, ]
                ).fetchone()
            return True, item
        except Exception as e:
            return False, f"Error: {e}"

    @staticmethod
    def buscar_licencia(busqueda):
        try:
            with closing(sqlite3.connect(str(DATABASE_PATH))) as conexion:
                scroll = conexion.execute("""SELECT l.lic_id, ca.cat_name, ca.cat_type, c.cli_name, l.cad
                        FROM licenses AS l
                        JOIN clients AS c ON c.cli_uuid = l.fk_cli_uuid
                        JOIN licenses_category AS ca ON ca.cat_id = l.fk_cat_id
                        WHERE ca.cat_name LIKE '%' || ? || '%'
                        ORDER BY l.cad;
                    """,
                    [busqueda, ]
                ).fetchall()
            return True, scroll
        except Exception as e:
            return False, f"Error: {e}"
