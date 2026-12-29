from __future__ import annotations

import sys
from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from database.connection import Base
from models import Cliente, Pedido
from repositories.pedido_repository import (
    PedidoNaoEncontradoError,
    PedidoRepository,
)
from services.pedido_service import PedidoDadosInvalidosError


@pytest.fixture()
def test_session(tmp_path: Path) -> Iterator[Session]:
    database_path = tmp_path / "pedido_tests.db"
    engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={"check_same_thread": False},
    )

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
def repository(test_session: Session) -> PedidoRepository:
    return PedidoRepository(session=test_session)


def criar_cliente(
    test_session: Session,
    nome: str = "Ana Silva",
    email: str = "ana@example.com",
) -> Cliente:
    cliente = Cliente(
        nome=nome,
        email=email,
        telefone="11999999999",
    )
    test_session.add(cliente)
    test_session.commit()
    test_session.refresh(cliente)
    return cliente


def criar_pedido(
    cliente_id: int,
    descricao: str = "Pedido A",
    valor: float = 10.50,
) -> Pedido:
    return Pedido(
        cliente_id=cliente_id,
        descricao=descricao,
        valor=valor,
    )


def test_cadastrar_pedido(
    repository: PedidoRepository,
    test_session: Session,
) -> None:
    cliente = criar_cliente(test_session)

    pedido = repository.insert(criar_pedido(cliente.id))

    assert pedido.id is not None
    assert pedido.cliente_id == cliente.id
    assert pedido.descricao == "Pedido A"
    assert pedido.valor == 10.50


def test_listar_todos_ordenado_por_descricao(
    repository: PedidoRepository,
    test_session: Session,
) -> None:
    cliente = criar_cliente(test_session)
    repository.insert(criar_pedido(cliente.id, "Zebra", 20.0))
    repository.insert(criar_pedido(cliente.id, "Alpha", 10.0))

    pedidos = repository.listar_todos()

    assert [pedido.descricao for pedido in pedidos] == ["Alpha", "Zebra"]


def test_pesquisar_por_descricao(
    repository: PedidoRepository,
    test_session: Session,
) -> None:
    cliente = criar_cliente(test_session)
    repository.insert(criar_pedido(cliente.id, "Notebook Gamer", 3000.0))
    repository.insert(criar_pedido(cliente.id, "Mouse Gamer", 150.0))
    repository.insert(criar_pedido(cliente.id, "Teclado", 200.0))

    resultado = repository.pesquisar_por_descricao("gamer")

    assert {pedido.descricao for pedido in resultado} == {
        "Notebook Gamer",
        "Mouse Gamer",
    }


def test_pesquisar_por_id_cliente(
    repository: PedidoRepository,
    test_session: Session,
) -> None:
    cliente_a = criar_cliente(test_session)
    cliente_b = criar_cliente(
        test_session,
        nome="Bruno Souza",
        email="bruno@example.com",
    )
    repository.insert(criar_pedido(cliente_a.id, "Pedido A", 10.0))
    repository.insert(criar_pedido(cliente_a.id, "Pedido B", 20.0))
    repository.insert(criar_pedido(cliente_b.id, "Pedido C", 30.0))

    resultado = repository.pesquisar_por_id_cliente(cliente_a.id)

    assert {pedido.descricao for pedido in resultado} == {
        "Pedido A",
        "Pedido B",
    }


def test_alterar_valor_por_id(
    repository: PedidoRepository,
    test_session: Session,
) -> None:
    cliente = criar_cliente(test_session)
    pedido = repository.insert(criar_pedido(cliente.id))

    atualizado = repository.alterar_valor_por_id(pedido.id, "25.90")

    assert atualizado.id == pedido.id
    assert atualizado.valor == 25.90


def test_delete_por_id(
    repository: PedidoRepository,
    test_session: Session,
) -> None:
    cliente = criar_cliente(test_session)
    pedido = repository.insert(criar_pedido(cliente.id))

    repository.delete_por_id(pedido.id)

    assert repository.listar_todos() == []


def test_alterar_pedido_inexistente(
    repository: PedidoRepository,
) -> None:
    with pytest.raises(PedidoNaoEncontradoError):
        repository.alterar_valor_por_id(999999, 10.0)


def test_excluir_pedido_inexistente(
    repository: PedidoRepository,
) -> None:
    with pytest.raises(PedidoNaoEncontradoError):
        repository.delete_por_id(999999)


@pytest.mark.parametrize(
    "valor",
    [-0.01, -10, "-25.90"],
)
def test_cadastro_com_valor_negativo(
    repository: PedidoRepository,
    test_session: Session,
    valor: object,
) -> None:
    cliente = criar_cliente(test_session)
    pedido = criar_pedido(cliente.id, valor=valor)

    with pytest.raises(PedidoDadosInvalidosError):
        repository.insert(pedido)


@pytest.mark.parametrize(
    "valor",
    [True, None, "texto", float("nan"), float("inf")],
)
def test_cadastro_com_valor_invalido(
    repository: PedidoRepository,
    test_session: Session,
    valor: object,
) -> None:
    cliente = criar_cliente(test_session)
    pedido = criar_pedido(cliente.id, valor=valor)

    with pytest.raises(PedidoDadosInvalidosError):
        repository.insert(pedido)


@pytest.mark.parametrize(
    "valor",
    [-0.01, -10, "-25.90", True, None, "texto"],
)
def test_alteracao_com_valor_invalido(
    repository: PedidoRepository,
    test_session: Session,
    valor: object,
) -> None:
    cliente = criar_cliente(test_session)
    pedido = repository.insert(criar_pedido(cliente.id))

    with pytest.raises(PedidoDadosInvalidosError):
        repository.alterar_valor_por_id(pedido.id, valor)