from models.campanha import Campanha
from services.base_service import BaseService


class CampanhaService(BaseService[Campanha]):

    def __init__(self):
        super().__init__()
        self.campanhas = self._itens

    def listar_ativas(self) -> list[Campanha]:

        return [campanha for campanha in self.campanhas if campanha.ativa]