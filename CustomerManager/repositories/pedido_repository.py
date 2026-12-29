from __future__ import annotations

from collections.abc import Callable
from contextlib import contextmanager
from typing import Iterator

from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from database.connection import SessionLocal
from models.pedido import Pedido
from services.pedido_service import PedidoService


class PedidoNaoEncontradoError(LookupError):
    pass


class PedidoRepositoryError(RuntimeError):
    pass


class PedidoRepository:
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

    def insert(self, pedido: Pedido) -> Pedido:
        pedido.valor = PedidoService.validar_valor(pedido.valor)

        with self._session_scope() as session:
            try:
                session.add(pedido)
                session.commit()
                session.refresh(pedido)
                return pedido
            except SQLAlchemyError as exc:
                session.rollback()
                raise PedidoRepositoryError(
                    "Nao foi possivel inserir o pedido."
                ) from exc

    def listar_todos(self) -> list[Pedido]:
        with self._session_scope() as session:
            try:
                statement = select(Pedido).order_by(Pedido.descricao)
                return list(session.scalars(statement).all())
            except SQLAlchemyError as exc:
                raise PedidoRepositoryError(
                    "Nao foi possivel listar os pedidos."
                ) from exc

    def pesquisar_por_descricao(self, descricao: str) -> list[Pedido]:
        with self._session_scope() as session:
            try:
                statement = (
                    select(Pedido)
                    .where(Pedido.descricao.ilike(f"%{descricao}%"))
                    .order_by(Pedido.descricao)
                )
                return list(session.scalars(statement).all())
            except SQLAlchemyError as exc:
                raise PedidoRepositoryError(
                    "Nao foi possivel pesquisar os pedidos."
                ) from exc

    def pesquisar_por_id_cliente(self, cliente_id: int) -> list[Pedido]:
        with self._session_scope() as session:
            try:
                statement = (
                    select(Pedido)
                    .where(Pedido.cliente_id == cliente_id)
                    .order_by(Pedido.descricao)
                )
                return list(session.scalars(statement).all())
            except SQLAlchemyError as exc:
                raise PedidoRepositoryError(
                    "Nao foi possivel pesquisar os pedidos do cliente."
                ) from exc

    def calcular_valor_total_por_id_cliente(self, cliente_id: int) -> float:
        with self._session_scope() as session:
            try:
                statement = select(func.sum(Pedido.valor)).where(
                    Pedido.cliente_id == cliente_id
                )
                total = session.scalar(statement)
                return float(total) if total is not None else 0.0
            except SQLAlchemyError as exc:
                raise PedidoRepositoryError(
                    "Nao foi possivel calcular o valor total dos pedidos."
                ) from exc

    def alterar_valor_por_id(self, id: int, valor: object) -> Pedido:
        valor_validado = PedidoService.validar_valor(valor)

        with self._session_scope() as session:
            try:
                pedido = session.get(Pedido, id)
                if pedido is None:
                    raise PedidoNaoEncontradoError(
                        f"Pedido com id {id} nao encontrado."
                    )

                pedido.valor = valor_validado
                session.commit()
                session.refresh(pedido)
                return pedido
            except PedidoNaoEncontradoError:
                raise
            except SQLAlchemyError as exc:
                session.rollback()
                raise PedidoRepositoryError(
                    "Nao foi possivel alterar o valor do pedido."
                ) from exc

    def delete_por_id(self, id: int) -> None:
        with self._session_scope() as session:
            try:
                pedido = session.get(Pedido, id)
                if pedido is None:
                    raise PedidoNaoEncontradoError(
                        f"Pedido com id {id} nao encontrado."
                    )

                session.delete(pedido)
                session.commit()
            except PedidoNaoEncontradoError:
                raise
            except SQLAlchemyError as exc:
                session.rollback()
                raise PedidoRepositoryError(
                    "Nao foi possivel excluir o pedido."
                ) from exc