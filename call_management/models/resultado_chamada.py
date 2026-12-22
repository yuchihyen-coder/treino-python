from dataclasses import dataclass, field
from models.campanha import Campanha


@dataclass(init=False)
class ResultadoChamada:

    id: int
    telefone: str
    resultado: str
    _duracao: int = field(repr=False)
    campanha: Campanha

    def __init__(
        self,
        id: int,
        telefone: str,
        resultado: str,
        duracao: int,
        campanha: Campanha,
    ):
        self.id = id
        self.telefone = telefone
        self.resultado = resultado
        self.duracao = duracao
        self.campanha = campanha

    @property
    def duracao(self) -> int:
        return self._duracao

    @duracao.setter
    def duracao(self, valor: int):
        if valor < 0:
            raise ValueError("A duração não pode ser negativa.")
        self._duracao = valor

    def chamada_atendida(self) -> bool:

        return self.resultado == "ATENDIDA"

    def exibir(self):

        print(f"ID: {self.id}")
        print(f"Telefone: {self.telefone}")
        print(f"Resultado: {self.resultado}")
        print(f"Duração: {self.duracao} segundos")
        print(f"Campanha: {self.campanha.descricao}")