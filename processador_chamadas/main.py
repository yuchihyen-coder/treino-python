from pathlib import Path

from services.relatorio_service import RelatorioService


def main():

    base_dir = Path(__file__).resolve().parent

    arquivo_csv = base_dir / "dados" / "chamadas.csv"

    arquivo_json = base_dir / "relatorios" / "relatorio.json"

    service = RelatorioService()

    chamadas = service.carregar_chamadas(arquivo_csv)

    indicadores = service.gerar_indicadores(chamadas)

    service.salvar_relatorio(indicadores, arquivo_json)

    print("Relatório gerado com sucesso!")

    print(indicadores)


if __name__ == "__main__":
    main()