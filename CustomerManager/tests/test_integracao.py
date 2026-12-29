from __future__ import annotations

import sys
from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import Session, sessionmaker


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from database.connection import Base
from models import Cliente, Pedido
from repositories.cliente_repository import ClienteRepository
from repositories.pedido_repository import (
    PedidoRepository,
    PedidoRepositoryError,
)


@pytest.fixture()
def test_session(tmp_path: Path) -> Iterator[Session]:
    database_path = tmp_path / "integracao_tests.db"
    engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={"check_same_thread": False},
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(
        dbapi_connection: object,
        _connection_record: object,
    ) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    assert Cliente is not None
    assert Pedido is not None
    Base.metadata.create_all(engine)
    factory = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )

    with factory() as session:
        yield session

    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture()
def cliente_repository(test_session: Session) -> ClienteRepository:
    return ClienteRepository(session=test_session)


@pytest.fixture()
def pedido_repository(test_session: Session) -> PedidoRepository:
    return PedidoRepository(session=test_session)


def criar_cliente(
    repository: ClienteRepository,
    nome: str,
    email: str,
) -> Cliente:
    return repository.cadastrar(
        Cliente(
            nome=nome,
            email=email,
            telefone="11999999999",
        )
    )


def test_listar_clientes_sem_pedidos_com_clientes_e_pedidos(
    cliente_repository: ClienteRepository,
    pedido_repository: PedidoRepository,
) -> None:
    sem_pedido = criar_cliente(
        cliente_repository,
        "Sem Pedido",
        "sem@example.com",
    )
    com_pedido = criar_cliente(
        cliente_repository,
        "Com Pedido",
        "com@example.com",
    )
    pedido_repository.insert(
        Pedido(
            cliente_id=com_pedido.id,
            descricao="Pedido existente",
            valor=10.0,
        )
    )

    resultado = cliente_repository.listar_sem_pedidos()

    assert [cliente.id for cliente in resultado] == [sem_pedido.id]


def test_excluir_cliente_remove_seus_pedidos_em_cascata(
    cliente_repository: ClienteRepository,
    pedido_repository: PedidoRepository,
    test_session: Session,
) -> None:
    cliente = criar_cliente(
        cliente_repository,
        "Cliente Cascata",
        "cascata@example.com",
    )
    pedido_repository.insert(
        Pedido(
            cliente_id=cliente.id,
            descricao="Pedido A",
            valor=10.0,
        )
    )
    pedido_repository.insert(
        Pedido(
            cliente_id=cliente.id,
            descricao="Pedido B",
            valor=20.0,
        )
    )

    cliente_repository.excluir(cliente.id)

    pedidos = test_session.scalars(
        select(Pedido).where(Pedido.cliente_id == cliente.id)
    ).all()
    assert test_session.get(Cliente, cliente.id) is None
    assert list(pedidos) == []


def test_calcular_total_por_cliente_com_duas_tabelas(
    cliente_repository: ClienteRepository,
    pedido_repository: PedidoRepository,
) -> None:
    cliente_a = criar_cliente(
        cliente_repository,
        "Cliente A",
        "a@example.com",
    )
    cliente_b = criar_cliente(
        cliente_repository,
        "Cliente B",
        "b@example.com",
    )
    pedido_repository.insert(
        Pedido(cliente_id=cliente_a.id, descricao="A1", valor=10.25)
    )
    pedido_repository.insert(
        Pedido(cliente_id=cliente_a.id, descricao="A2", valor=20.75)
    )
    pedido_repository.insert(
        Pedido(cliente_id=cliente_b.id, descricao="B1", valor=99.0)
    )

    total_a = pedido_repository.calcular_valor_total_por_id_cliente(
        cliente_a.id
    )
    total_b = pedido_repository.calcular_valor_total_por_id_cliente(
        cliente_b.id
    )

    assert total_a == 31.0
    assert total_b == 99.0


def test_inserir_pedido_para_cliente_inexistente_rejeita_integridade(
    pedido_repository: PedidoRepository,
) -> None:
    pedido = Pedido(
        cliente_id=999999,
        descricao="Pedido sem cliente",
        valor=10.0,
    )

    with pytest.raises(PedidoRepositoryError):
        pedido_repository.insert(pedido)
