from fastapi import FastAPI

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