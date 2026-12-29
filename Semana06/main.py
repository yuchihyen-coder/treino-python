from fastapi import FastAPI, status

from schemas import ClienteCreate

app = FastAPI(
    title="Minha primeira API",
    description="API desenvolvida durante o treinamento Python",
    version="1.0.0"
)


@app.get("/")
def inicio():

    return {
        "mensagem": "Minha primeira API Python!"
    }


@app.get("/sobre")
def sobre():

    return {
        "linguagem": "Python",
        "framework": "FastAPI",
        "objetivo": "Aprender desenvolvimento de APIs"
    }


@app.post(
    "/clientes",
    status_code=status.HTTP_201_CREATED
)
def cadastrar_cliente(cliente: ClienteCreate):

    return {
        "mensagem": "Cliente recebido com sucesso",
        "nome": cliente.nome,
        "email": cliente.email,
        "telefone": cliente.telefone
    }