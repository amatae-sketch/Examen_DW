from sqlalchemy import Column, Integer, String, Enum, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
import enum
import os

Base = declarative_base()

class Dificultad(enum.Enum):
    bajo = "bajo"
    medio = "medio"
    alto = "alto"

class Estado(enum.Enum):
    pendiente = "pendiente"
    en_proceso = "en proceso"
    completado = "completado"

class Reto(Base):
    __tablename__ = "retos"
    id = Column(Integer, primary_key=True, autoincrement=True)
    titulo = Column(String(120), nullable=False)
    descripcion = Column(String(300), nullable=False)
    categoria = Column(String(60), nullable=False)
    dificultad = Column(Enum(Dificultad), nullable=False)
    estado = Column(Enum(Estado), nullable=False, default=Estado.pendiente)

DB_PATH = os.path.join(os.path.dirname(__file__), "retos.db")
ENGINE = create_engine(f"sqlite:///{DB_PATH}", echo=False, future=True)
SessionLocal = sessionmaker(bind=ENGINE, expire_on_commit=False)

def init_db():
    Base.metadata.create_all(ENGINE)