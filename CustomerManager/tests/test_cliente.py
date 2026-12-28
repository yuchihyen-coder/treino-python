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
from repositories.cliente_repository import (
    ClienteNaoEncontradoError,
    ClienteRepository,
)
from services.cliente_service import ClienteDadosInvalidosError


@pytest.fixture()
def test_session(tmp_path: Path) -> Iterator[Session]:
    database_path = tmp_path / "cliente_tests.db"
    engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={"check_same_thread": False},
    )

    # Importar Pedido registra os relacionamentos antes da criação das tabelas.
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
def repository(test_session: Session) -> ClienteRepository:
    return ClienteRepository(session=test_session)


def criar_cliente(
    nome: str = "Ana Silva",
    email: str = "ana@example.com",
) -> Cliente:
    return Cliente(
        nome=nome,
        email=email,
        telefone="11999999999",
    )


def test_cadastrar_cliente(repository: ClienteRepository) -> None:
    cliente = repository.cadastrar(criar_cliente())

    assert cliente.id is not None
    assert cliente.nome == "Ana Silva"
    assert repository.obter_por_id(cliente.id).email == "ana@example.com"


def test_consultar_cliente_por_id(repository: ClienteRepository) -> None:
    cadastrado = repository.cadastrar(criar_cliente())

    consultado = repository.obter_por_id(cadastrado.id)

    assert consultado.id == cadastrado.id
    assert consultado.nome == "Ana Silva"


def test_listar_clientes(repository: ClienteRepository) -> None:
    repository.cadastrar(criar_cliente())
    repository.cadastrar(
        criar_cliente(nome="Bruno Souza", email="bruno@example.com")
    )

    clientes = repository.listar_todos()

    assert [cliente.nome for cliente in clientes] == ["Ana Silva", "Bruno Souza"]


def test_pesquisar_por_nome(repository: ClienteRepository) -> None:
    repository.cadastrar(criar_cliente())
    repository.cadastrar(
        criar_cliente(nome="Bruno Silva", email="bruno@example.com")
    )
    repository.cadastrar(
        criar_cliente(nome="Carla Souza", email="carla@example.com")
    )

    resultado = repository.pesquisar_por_nome("silva")

    assert {cliente.nome for cliente in resultado} == {
        "Ana Silva",
        "Bruno Silva",
    }


def test_atualizar_cliente(repository: ClienteRepository) -> None:
    cliente = repository.cadastrar(criar_cliente())

    atualizado = repository.atualizar(
        cliente.id,
        {"nome": "Ana Atualizada", "telefone": "11888888888"},
    )

    assert atualizado.nome == "Ana Atualizada"
    assert atualizado.telefone == "11888888888"


def test_excluir_cliente(repository: ClienteRepository) -> None:
    cliente = repository.cadastrar(criar_cliente())

    repository.excluir(cliente.id)

    with pytest.raises(ClienteNaoEncontradoError):
        repository.obter_por_id(cliente.id)


def test_consultar_cliente_inexistente(repository: ClienteRepository) -> None:
    with pytest.raises(ClienteNaoEncontradoError):
        repository.obter_por_id(999999)


@pytest.mark.parametrize(
    "dados",
    [
        {"campo_inexistente": "valor"},
        {"id": 123},
    ],
)
def test_atualizar_com_dados_invalidos(
    repository: ClienteRepository,
    dados: dict[str, object],
) -> None:
    cliente = repository.cadastrar(criar_cliente())

    with pytest.raises(ValueError):
        repository.atualizar(cliente.id, dados)


@pytest.mark.parametrize(
    ("nome", "email"),
    [
        ("", "valido@example.com"),
        ("   ", "valido@example.com"),
        ("Ana Silva", "email-invalido"),
    ],
)
def test_cadastro_com_dados_invalidos(
    repository: ClienteRepository,
    nome: str,
    email: str,
) -> None:
    cliente = Cliente(nome=nome, email=email, telefone="11999999999")

    with pytest.raises(ClienteDadosInvalidosError):
        repository.cadastrar(cliente)


@pytest.mark.parametrize(
    "dados",
    [
        {"nome": ""},
        {"nome": "   "},
        {"email": "email-invalido"},
    ],
)
def test_atualizacao_com_dados_invalidos(
    repository: ClienteRepository,
    dados: dict[str, object],
) -> None:
    cliente = repository.cadastrar(criar_cliente())

    with pytest.raises(ClienteDadosInvalidosError):
        repository.atualizar(cliente.id, dados)