from sqlalchemy import create_engine, text
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()
DB_CONN = os.getenv("DB_CONN")

engine = create_engine(DB_CONN)

def obtener_usuarios():
    with engine.connect() as conn:
        df = pd.read_sql("SELECT * FROM usuarios", conn)
        return df

def agregar_usuario(username, nombre, rol):
    with engine.begin() as conn:
        conn.execute(
            text("INSERT INTO usuarios (username, nombre, rol) VALUES (:u, :n, :r)"),
            {"u": username, "n": nombre, "r": rol}
        )

def actualizar_usuario(id_usuario, username, nombre, rol):
    with engine.begin() as conn:
        conn.execute(
            text("""UPDATE usuarios SET username = :u, nombre = :n, rol = :r WHERE id = :id"""),
            {"u": username, "n": nombre, "r": rol, "id": id_usuario}
        )
