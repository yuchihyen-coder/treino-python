from __future__ import annotations

from collections.abc import Callable, Mapping
from contextlib import contextmanager
from typing import Iterator

from sqlalchemy import inspect, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from database.connection import SessionLocal
from models.cliente import Cliente
from models.pedido import Pedido
from services.cliente_service import ClienteDadosInvalidosError, ClienteService


class ClienteNaoEncontradoError(LookupError):
    pass


class ClienteRepositoryError(RuntimeError):
    pass


class ClienteRepository:
    def __init__(
        self,
        session: Session | None = None,
        session_factory: Callable[[], Session] = SessionLocal,
    ) -> None:
        self._session = session
        self._session_factory = session_factory

    @contextmanager
    def _session_scope(self) -> Iterator[Session]:
        session = self._session or self._session_factory()
        try:
            yield session
        except BaseException:
            session.rollback()
            raise
        finally:
            if self._session is None:
                session.close()

    def cadastrar(self, cliente: Cliente) -> Cliente:
        nome, email = ClienteService.validar_cadastro(cliente.nome, cliente.email)
        cliente.nome = nome
        cliente.email = email

        with self._session_scope() as session:
            try:
                session.add(cliente)
                session.commit()
                session.refresh(cliente)
                return cliente
            except SQLAlchemyError as exc:
                session.rollback()
                raise ClienteRepositoryError(
                    "Nao foi possivel cadastrar o cliente."
                ) from exc

    def obter_por_id(self, id: int) -> Cliente:
        with self._session_scope() as session:
            try:
                cliente = session.get(Cliente, id)
            except SQLAlchemyError as exc:
                raise ClienteRepositoryError(
                    "Nao foi possivel consultar o cliente."
                ) from exc

            if cliente is None:
                raise ClienteNaoEncontradoError(
                    f"Cliente com id {id} nao encontrado."
                )
            return cliente

    def listar_todos(self) -> list[Cliente]:
        with self._session_scope() as session:
            try:
                statement = select(Cliente).order_by(Cliente.id)
                return list(session.scalars(statement).all())
            except SQLAlchemyError as exc:
                raise ClienteRepositoryError(
                    "Nao foi possivel listar os clientes."
                ) from exc

    def listar_sem_pedidos(self) -> list[Cliente]:
        with self._session_scope() as session:
            try:
                statement = (
                    select(Cliente)
                    .where(~Cliente.pedidos.any())
                    .order_by(Cliente.id)
                )
                return list(session.scalars(statement).all())
            except SQLAlchemyError as exc:
                raise ClienteRepositoryError(
                    "Nao foi possivel listar os clientes sem pedidos."
                ) from exc

    def pesquisar_por_nome(self, nome: str) -> list[Cliente]:
        with self._session_scope() as session:
            try:
                statement = (
                    select(Cliente)
                    .where(Cliente.nome.ilike(f"%{nome}%"))
                    .order_by(Cliente.id)
                )
                return list(session.scalars(statement).all())
            except SQLAlchemyError as exc:
                raise ClienteRepositoryError(
                    "Nao foi possivel pesquisar os clientes."
                ) from exc

    def atualizar(
        self,
        id: int,
        dados: Mapping[str, object],
    ) -> Cliente:
        mapper = inspect(Cliente)
        allowed_fields = {
            prop.key
            for prop in mapper.column_attrs
            if not any(column.primary_key for column in prop.columns)
        }
        unknown_fields = set(dados) - allowed_fields
        if unknown_fields:
            fields = ", ".join(sorted(unknown_fields))
            raise ValueError(f"Campos invalidos para atualizacao: {fields}")

        with self._session_scope() as session:
            try:
                cliente = session.get(Cliente, id)
                if cliente is None:
                    raise ClienteNaoEncontradoError(
                        f"Cliente com id {id} nao encontrado."
                    )

                nome, email = ClienteService.validar_atualizacao(
                    dados,
                    cliente.nome,
                    cliente.email,
                )
                for field, value in dados.items():
                    if field == "nome":
                        value = nome
                    elif field == "email":
                        value = email
                    setattr(cliente, field, value)

                if "nome" not in dados:
                    cliente.nome = nome
                if "email" not in dados:
                    cliente.email = email

                session.commit()
                session.refresh(cliente)
                return cliente
            except ClienteNaoEncontradoError:
                raise
            except SQLAlchemyError as exc:
                session.rollback()
                raise ClienteRepositoryError(
                    "Nao foi possivel atualizar o cliente."
                ) from exc

    def excluir(self, id: int) -> None:
        with self._session_scope() as session:
            try:
                cliente = session.get(Cliente, id)
                if cliente is None:
                    raise ClienteNaoEncontradoError(
                        f"Cliente com id {id} nao encontrado."
                    )

                pedidos = list(
                    session.scalars(
                        select(Pedido).where(Pedido.cliente_id == id)
                    ).all()
                )
                for pedido in pedidos:
                    session.delete(pedido)
                session.flush()

                session.delete(cliente)
                session.commit()
            except ClienteNaoEncontradoError:
                raise
            except SQLAlchemyError as exc:
                session.rollback()
                raise ClienteRepositoryError(
                    "Nao foi possivel excluir o cliente."
                ) from exc