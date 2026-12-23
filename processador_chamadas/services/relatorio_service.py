import csv
import json

from pathlib import Path


class RelatorioService:

    def carregar_chamadas(self, caminho):

        chamadas = []

        with open(caminho, "r", encoding="utf-8") as arquivo:

            leitor = csv.DictReader(arquivo)

            for linha in leitor:

                chamada = {
                    "id": int(linha["id"]),
                    "cliente": linha["cliente"],
                    "duracao": int(linha["duracao"]),
                    "status": linha["status"]
                }

                chamadas.append(chamada)

        return chamadas

    def gerar_indicadores(self, chamadas):

        total = len(chamadas)

        atendidas = [
            c for c in chamadas
            if c["status"] == "Atendida"
        ]

        nao_atendidas = total - len(atendidas)

        tempo_total = sum(
            c["duracao"] for c in atendidas
        )

        tempo_medio = (
            tempo_total / len(atendidas)
            if atendidas else 0
        )

        return {
            "total_chamadas": total,
            "atendidas": len(atendidas),
            "nao_atendidas": nao_atendidas,
            "tempo_total": tempo_total,
            "tempo_medio": round(tempo_medio, 2)
        }

    def salvar_relatorio(self, indicadores, caminho):

        caminho = Path(caminho)

        caminho.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(caminho, "w", encoding="utf-8") as arquivo:

            json.dump(
                indicadores,
                arquivo,
                indent=4,
                ensure_ascii=False
            )