from sqlalchemy import ForeignKey, REAL, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Cliente(Base):
    __tablename__ = "clientes"
    __table_args__ = {"sqlite_autoincrement": True}

    id: Mapped[int] = mapped_column(primary_key=True, nullable=True)
    nome: Mapped[str] = mapped_column(Text)
    email: Mapped[str] = mapped_column(Text)
    telefone: Mapped[str | None] = mapped_column(Text)

    pedidos: Mapped[list["Pedido"]] = relationship(
        back_populates="cliente",
        cascade="all, delete-orphan",
    )


class Pedido(Base):
    __tablename__ = "pedidos"
    __table_args__ = {"sqlite_autoincrement": True}

    id: Mapped[int] = mapped_column(primary_key=True, nullable=True)
    cliente_id: Mapped[int] = mapped_column(ForeignKey("clientes.id"))
    descricao: Mapped[str] = mapped_column(Text)
    valor: Mapped[float] = mapped_column(REAL)

    cliente: Mapped["Cliente"] = relationship(back_populates="pedidos")
