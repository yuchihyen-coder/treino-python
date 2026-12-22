from models.cliente import Cliente
from models.campanha import Campanha
from models.resultado_chamada import ResultadoChamada

from services.campanha_service import CampanhaService


def main():

    # Criando cliente
    cliente = Cliente(
        id=1,
        nome="Empresa ABC",
        email="contato@empresa.com"
    )

    # Criando campanhas
    campanha1 = Campanha(
        id=100,
        descricao="Campanha de Vendas",
        cliente=cliente
    )

    campanha2 = Campanha(
        id=200,
        descricao="Campanha de Cobrança",
        cliente=cliente
    )

    # Criando serviço
    service = CampanhaService()

    service.adicionar(campanha1)
    service.adicionar(campanha2)

    # Listando campanhas
    for campanha in service.listar():
        campanha.exibir()
        print("--------------------")

    # Criando resultado de chamada
    resultado = ResultadoChamada(
        id=1,
        telefone="14999999999",
        resultado="ATENDIDA",
        duracao=120
    )

    print("Resultado da chamada:")
    resultado.exibir()


if __name__ == "__main__":
    main()