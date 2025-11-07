from sqlalchemy import text
import pandas as pd
from app.data.local import engine

def obtener_dashboards_usuario(username, is_admin=False):
    with engine.connect() as conn:
        if is_admin:
            query = """
                SELECT nombre, departamento, estado, ruta_enlace
                FROM dashboards
                WHERE estado = 'activo'
                ORDER BY orden
            """
            return pd.read_sql(query, conn)
        else:
            query = """
                SELECT d.nombre, d.departamento, d.estado, d.ruta_enlace
                FROM dashboard_usuarios du
                JOIN dashboards d ON du.dashboard_id = d.id
                WHERE du.username = :user
                  AND d.estado = 'activo'
                ORDER BY d.orden
            """
            return pd.read_sql(text(query), conn, params={"user": username})
