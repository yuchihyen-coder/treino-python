from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from schemas import ClienteCreate, ClienteResponse
from repositories import listar, obter_por_id, cadastrar

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Customer API",
    version="1.0.0"
)


@app.get(
    "/clientes",
    response_model=list[ClienteResponse]
)
def listar_clientes(
    db: Session = Depends(get_db)
):

    return listar(db)


@app.get(
    "/clientes/{cliente_id}",
    response_model=ClienteResponse
)
def obter_cliente(
    cliente_id: int,
    db: Session = Depends(get_db)
):

    cliente = obter_por_id(db, cliente_id)

    if cliente is None:

        raise HTTPException(
            status_code=404,
            detail="Cliente não encontrado"
        )

    return cliente


@app.post(
    "/clientes",
    response_model=ClienteResponse,
    status_code=status.HTTP_201_CREATED
)
def cadastrar_cliente(
    dados: ClienteCreate,
    db: Session = Depends(get_db)
):

    return cadastrar(db, dados)