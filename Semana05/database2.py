import sqlite3
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from models import Base, Cliente, Pedido


CAMINHO_BD = Path(__file__).with_name("clientes.db")
engine: Engine | None = None


@event.listens_for(Engine, "connect")
def habilitar_chaves_estrangeiras_sqlite(dbapi_connection, connection_record) -> None:
    if isinstance(dbapi_connection, sqlite3.Connection):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


def conectar() -> Engine:
    global engine

    if engine is None:
        engine = create_engine(f"sqlite:///{CAMINHO_BD}")

    return engine


def desconectar() -> None:
    global engine

    if engine is not None:
        engine.dispose()
        engine = None


def criar_tabelas() -> None:
    database_engine = conectar()
    with database_engine.begin() as connection:
        Base.metadata.create_all(connection)


def inserir_cliente(
    nome: str,
    email: str,
    telefone: str,
) -> int | None:
    database_engine = conectar()

    try:
        with Session(database_engine) as session:
            cliente = Cliente(nome=nome, email=email, telefone=telefone)
            session.add(cliente)
            session.commit()
            session.refresh(cliente)
            print("Cliente cadastrado!")
            return cliente.id
    except Exception as error:
        print(error)
        return None


def inserir_pedido(
    cliente_id: int,
    descricao: str,
    valor: float,
) -> int | None:
    database_engine = conectar()

    try:
        with Session(database_engine) as session:
            pedido = Pedido(
                cliente_id=cliente_id,
                descricao=descricao,
                valor=valor,
            )
            session.add(pedido)
            session.commit()
            session.refresh(pedido)
            print("Pedido cadastrado!")
            return pedido.id
    except Exception as error:
        print(error)
        return None
