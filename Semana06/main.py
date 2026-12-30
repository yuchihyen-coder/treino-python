from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from repositories import cadastrar, excluir, listar, obter_por_id, atualizar
from schemas import ClienteCreate, ClienteResponse, ClienteUpdate


Base.metadata.create_all(bind=engine)

app = FastAPI(title="Customer API", version="1.0.0")


@app.get("/clientes", response_model=list[ClienteResponse])
def listar_clientes(db: Session = Depends(get_db)):

    return listar(db)


@app.get("/clientes/{cliente_id}", response_model=ClienteResponse)
def obter_cliente(cliente_id: int, db: Session = Depends(get_db)):

    cliente = obter_por_id(db, cliente_id)

    if cliente is None:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")

    return cliente


@app.post(
    "/clientes", response_model=ClienteResponse, status_code=status.HTTP_201_CREATED
)
def cadastrar_cliente(dados: ClienteCreate, db: Session = Depends(get_db)):

    return cadastrar(db, dados)


@app.put(
    "/clientes/{cliente_id}", response_model=ClienteResponse
)
def atualizar_cliente(cliente_id: int, dados: ClienteCreate, db: Session = Depends(get_db)):

    cliente = obter_por_id(db, cliente_id)

    if cliente is None:
        raise HTTPException(
            status_code=404,
            detail="Cliente não encontrado"
        )

    return atualizar(db, cliente, dados.model_dump())


@app.patch(
    "/clientes/{cliente_id}", response_model=ClienteResponse
    )
def atualizar_cliente_parcial(cliente_id: int, dados: ClienteUpdate, db: Session = Depends(get_db)):

    cliente = obter_por_id(db, cliente_id)

    if cliente is None:
        raise HTTPException(
            status_code=404,
            detail="Cliente não encontrado"
        )

    alteracoes = dados.model_dump(exclude_unset=True)

    if not alteracoes:
        raise HTTPException(
            status_code=400,
            detail="Nenhuma alteração informada"
        )

    return atualizar(db, cliente, alteracoes)


@app.delete(
    "/clientes/{cliente_id}", status_code=204
)
def excluir_cliente(cliente_id: int, db: Session = Depends(get_db)):

    cliente = obter_por_id(db, cliente_id)

    if cliente is None:
        raise HTTPException(
            status_code=404,
            detail="Cliente não encontrado"
        )

    excluir(db, cliente)

    return None