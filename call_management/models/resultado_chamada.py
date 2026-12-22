from dataclasses import dataclass
from models.campanha import Campanha


@dataclass
class ResultadoChamada:

    id: int
    telefone: str
    resultado: str
    duracao: int
    campanha: Campanha

    def chamada_atendida(self) -> bool:

        return self.resultado == "ATENDIDA"

    def exibir(self):

        print(f"ID: {self.id}")
        print(f"Telefone: {self.telefone}")
        print(f"Resultado: {self.resultado}")
        print(f"Duração: {self.duracao} segundos")
        print(f"Campanha: {self.campanha.descricao}")