from dataclasses import dataclass, field

from models.cliente import Cliente


@dataclass
class Campanha:

    id: int
    descricao: str
    cliente: Cliente

    ativa: bool = True

    def desativar(self):
        self.ativa = False

    def ativar(self):
        self.ativa = True

    def exibir(self):

        print(f"Campanha: {self.descricao}")
        print(f"Cliente: {self.cliente.nome}")
        print(f"Ativa: {self.ativa}")