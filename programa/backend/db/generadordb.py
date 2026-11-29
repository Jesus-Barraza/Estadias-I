from conexiondb import *

'''Tablas'''
#usuarios
cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        us_id INTEGER PRIMARY KEY,
        us_name TEXT NOT NULL,
        us_mail TEXT NOT NULL UNIQUE,
        us_pass TEXT NOT NULL,
        admin INTEGER NOT NULL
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
    CREATE TABLE IF NOT EXISTS licenses_category (
        cat_id INTEGER PRIMARY KEY,
        cat_name TEXT NOT NULL,
        cat_type TEXT NOT NULL,
        num_us INTEGER NOT NULL,
        desc TEXT,
        url TEXT NOT NULL,
        per INTEGER NOT NULL
    );""")
conexion.commit()

#licencias
cursor.execute("""
    CREATE TABLE IF NOT EXISTS licenses (
        lic_id INTEGER PRIMARY KEY,
        fk_cli_uuid TEXT NOT NULL,
        fk_cat_id INTEGER NOT NULL,
        lic_mail TEXT NOT NULL,
        lic_pass TEXT NOT NULL,
        key TEXT NOT NULL,
        start TEXT DEFAULT (date('now', 'localtime')),
        cad TEXT NOT NULL,
        CONSTRAINT fk_Clients 
            FOREIGN KEY (fk_cli_uuid) 
            REFERENCES clients(cli_uuid),
        CONSTRAINT fk_categories
            FOREIGN KEY (fk_cat_id)
            REFERENCES licenses_category(cat_id)
    );""")
conexion.commit()

conexion.close()