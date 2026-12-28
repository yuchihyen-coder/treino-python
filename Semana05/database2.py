import sqlite3
from pathlib import Path

from sqlalchemy import create_engine, delete, event, select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, selectinload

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


def inserir_cliente(cliente: Cliente) -> int | None:
    database_engine = conectar()

    try:
        with Session(database_engine) as session:
            session.add(cliente)
            session.commit()
            session.refresh(cliente)
            print("Cliente cadastrado!")
            return cliente.id
    except Exception as error:
        print(error)
        return None


def inserir_pedido(pedido: Pedido) -> int | None:
    database_engine = conectar()

    try:
        with Session(database_engine) as session:
            session.add(pedido)
            session.commit()
            session.refresh(pedido)
            print("Pedido cadastrado!")
            return pedido.id
    except Exception as error:
        print(error)
        return None


def listar_clientes() -> list[Cliente] | None:
    database_engine = conectar()

    try:
        with Session(database_engine) as session:
            statement = select(Cliente)
            return list(session.scalars(statement).all())
    except Exception as error:
        print(error)
        return None


def pesquisar_cliente(nome: str) -> list[Cliente] | None:
    database_engine = conectar()

    try:
        with Session(database_engine) as session:
            statement = select(Cliente).where(Cliente.nome.like(f"%{nome}%"))
            return list(session.scalars(statement).all())
    except Exception as error:
        print(error)
        return None


def alterar_cliente(cliente: Cliente) -> bool:
    if cliente.id is None:
        return False

    database_engine = conectar()

    try:
        with Session(database_engine) as session:
            cliente_existente = session.get(Cliente, cliente.id)
            if cliente_existente is None:
                print("Cliente não encontrado")
                return False

            cliente_existente.nome = cliente.nome
            cliente_existente.email = cliente.email
            cliente_existente.telefone = cliente.telefone
            session.commit()
            print("Cliente alterado!")
            return True
    except Exception as error:
        print(error)
        return False


def deletar_cliente(id: int) -> bool:
    database_engine = conectar()

    try:
        with Session(database_engine) as session:
            cliente = session.get(Cliente, id)
            if cliente is None:
                return False

            session.delete(cliente)
            session.commit()
            return True
    except Exception as error:
        print(error)
        return False


def deletar_tudo_cliente() -> int:
    database_engine = conectar()

    try:
        with Session(database_engine) as session:
            session.execute(delete(Pedido))
            resultado = session.execute(delete(Cliente))
            session.commit()
            quantidade = resultado.rowcount
            print(f"Deletou {quantidade} clientes")
            return quantidade
    except Exception as error:
        print(error)
        return 0


def listar_pedidos(cliente_id: int) -> list[Pedido] | None:
    database_engine = conectar()

    try:
        with Session(database_engine) as session:
            statement = select(Pedido).options(selectinload(Pedido.cliente))
            if cliente_id != 0:
                statement = statement.where(Pedido.cliente_id == cliente_id)

            return list(session.scalars(statement).unique().all())
    except Exception as error:
        print(error)
        return None


def alterar_pedido(pedido: Pedido) -> bool:
    if pedido.id is None:
        return False

    database_engine = conectar()

    try:
        with Session(database_engine) as session:
            pedido_existente = session.get(Pedido, pedido.id)
            if pedido_existente is None:
                print("Pedido não encontrado")
                return False

            pedido_existente.cliente_id = pedido.cliente_id
            pedido_existente.descricao = pedido.descricao
            pedido_existente.valor = pedido.valor
            session.commit()
            print("Pedido alterado!")
            return True
    except Exception as error:
        print(error)
        return False


def deletar_pedido(id: int) -> bool:
    database_engine = conectar()

    try:
        with Session(database_engine) as session:
            pedido = session.get(Pedido, id)
            if pedido is None:
                return False

            session.delete(pedido)
            session.commit()
            return True
    except Exception as error:
        print(error)
        return False
