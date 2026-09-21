#importaciones
import sqlite3;

#conexión
conexion = sqlite3.connect("licencias.db")

conexion.execute("PRAGMA foreign_keys = ON")

cursor = conexion.cursor()

'''Tablas'''
#usuarios
cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        us_id INTEGER PRIMARY KEY,
        us_name TEXT NOT NULL,
        us_mail TEXT NOT NULL UNIQUE,
        us_pass TEXT NOT NULL
    );""")
conexion.commit()

#clientes
cursor.execute("""
    CREATE TABLE IF NOT EXISTS clients (
        cli_uuid TEXT PRIMARY KEY,
        cli_name TEXT NOT NULL,
        cli_mail TEXT UNIQUE,
        cli_phone TEXT
    );""")
conexion.commit()

#categoría de las licencias
cursor.execute("""
    CREATE TABLE IF NOT EXISTS licences_category (
        cat_id INTEGER PRIMARY KEY,
        cat_name TEXT NOT NULL,
        num_us INTEGER NOT NULL,
        desc TEXT
    );""")
conexion.commit()

#licencias
cursor.execute("""
    CREATE TABLE IF NOT EXISTS licenses (
        lic_id INTEGER PRIMARY KEY,
        fk_cli_uuid TEXT NOT NULL,
        fk_cat_id INTEGER NOT NULL,
        lic_mail TEXT NOT NULL UNIQUE,
        lic_pass TEXT NOT NULL,
        key TEXT NOT NULL,
        start TEXT NOT NULL,
        cad TEXT NOT NULL,
        CONSTRAINT fk_Clients 
            FOREIGN KEY (fk_cli_uuid) 
            REFERENCES clients(cli_uuid),
        CONSTRAINT fk_categories
            FOREIGN KEY (fk_cat_id)
            REFERENCES licences_category(cat_id)
    );""")
conexion.commit()

'''vistas y procedimientos'''
#próximamente


conexion.commit()
conexion.close()