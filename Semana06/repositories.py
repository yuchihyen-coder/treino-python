from sqlalchemy import select
from sqlalchemy.orm import Session

from models import Cliente
from schemas import ClienteCreate


def listar(db: Session):

    return db.scalars(
        select(Cliente).order_by(Cliente.nome)
    ).all()


def obter_por_id(db: Session, cliente_id: int):

    return db.get(Cliente, cliente_id)


def cadastrar(db: Session, dados: ClienteCreate):

    cliente = Cliente(
        nome=dados.nome,
        email=str(dados.email),
        telefone=dados.telefone
    )

    db.add(cliente)
    db.commit()
    db.refresh(cliente)

    return cliente