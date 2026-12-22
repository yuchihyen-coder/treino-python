from models.resultado_chamada import ResultadoChamada
from services.base_service import BaseService


class ResultadoChamadaService(BaseService[ResultadoChamada]):

    def __init__(self):
        super().__init__()
        self.resultados = self._itens

    def percentual_atendidas(self) -> float:

        if not self.resultados:
            return 0.0

        atendidas = sum(
            1 for resultado in self.resultados
            if resultado.chamada_atendida()
        )
        return (atendidas / len(self.resultados)) * 100
