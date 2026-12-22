from dataclasses import dataclass


@dataclass
class Cliente:

    id: int
    nome: str
    email: str
    ativo: bool = True

    def desativar(self):
        self.ativo = False

    def ativar(self):
        self.ativo = True