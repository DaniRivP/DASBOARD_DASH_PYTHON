from sqlalchemy import create_engine, text
import pandas as pd
import os
from app.data.local import engine

def obtener_permisos_usuario(username):
    # Primero obtenemos el rol del usuario
    rol_query = "SELECT rol FROM usuarios WHERE username = :user"
    with engine.connect() as conn:
        result = conn.execute(text(rol_query), {"user": username}).fetchone()
        if not result:
            return pd.DataFrame()  # usuario no encontrado
        rol = result[0]

        # Luego usamos ese rol para traer los permisos
        permisos_query = """
        SELECT pais, bodega, compania
        FROM permisos_acceso
        WHERE rol = :rol
        """
        df = pd.read_sql(text(permisos_query), conn, params={"rol": rol})
    return df

def tiene_acceso_total(username):
    query = """
    SELECT r.acceso_total
    FROM usuarios u
    JOIN roles r ON u.rol = r.rol
    WHERE u.username = :user
    """
    with engine.connect() as conn:
        row = conn.execute(text(query), {"user": username}).fetchone()
        return bool(row and row[0])
