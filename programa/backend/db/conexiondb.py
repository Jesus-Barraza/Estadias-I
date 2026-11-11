#importaciones
import sqlite3;

#conexión
try:
    conexion = sqlite3.connect("licencias.db")

    conexion.execute("PRAGMA foreign_keys = ON")

    cursor = conexion.cursor()
except:
    print("La base de datos no se puede conectar, inténtalo de nuevo")

'''
#comprobar que todo esté bien
cursor.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table';
""")

print(cursor.fetchall())
'''