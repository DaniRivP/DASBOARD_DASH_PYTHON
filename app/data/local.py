from sqlalchemy import create_engine
import os
from dotenv import load_dotenv

load_dotenv()

# Crear y exportar un solo engine para usar en otros archivos
engine = create_engine(os.getenv("DB_CONN"))

def get_connection():
    return engine.connect()
