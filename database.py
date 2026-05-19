from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from dotenv import load_dotenv
import os

#Váriaveis de ambiente
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

#Criação do Banco de Dados da Academia// Conexão
engine = create_engine(DATABASE_URL)

#Cria a base do Banco de dados
class Base(DeclarativeBase):
    pass

#Cria as fabricas de sessoes
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

#Dependency para usar nas rotas
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()






