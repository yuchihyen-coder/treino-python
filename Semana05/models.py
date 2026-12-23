from sqlalchemy import Float, ForeignKey, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Cliente(Base):
    __tablename__ = "clientes"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String)
    email: Mapped[str] = mapped_column(String)
    telefone: Mapped[str] = mapped_column(String)

    pedidos: Mapped[list["Pedido"]] = relationship(
        back_populates="cliente",
        cascade="all, delete-orphan",
    )


class Pedido(Base):
    __tablename__ = "pedidos"

    id: Mapped[int] = mapped_column(primary_key=True)
    cliente_id: Mapped[int] = mapped_column(ForeignKey("clientes.id"))
    descricao: Mapped[str] = mapped_column(String)
    valor: Mapped[float] = mapped_column(Float)

    cliente: Mapped["Cliente"] = relationship(back_populates="pedidos")
