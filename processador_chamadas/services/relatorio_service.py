import csv
import json
import tempfile

from collections.abc import Mapping, Sequence
from os import PathLike
from pathlib import Path
from typing import TypedDict, cast


STATUS_ATENDIDA = "Atendida"
STATUS_NAO_ATENDIDA = "Não atendida"
STATUS_CHAMADA_VALIDOS = {STATUS_ATENDIDA, STATUS_NAO_ATENDIDA}
CAMPOS_CSV_OBRIGATORIOS = {"id", "cliente", "duracao", "status"}


class Chamada(TypedDict):
    id: int
    cliente: str
    duracao: int
    status: str


class Indicadores(TypedDict):
    total_chamadas: int
    atendidas: int
    nao_atendidas: int
    tempo_total: int
    tempo_medio: float


class RelatorioError(Exception):
    """Erro base para operações do serviço de relatórios."""


class ArquivoChamadasError(RelatorioError):
    """Indica que o arquivo de chamadas não pode ser lido ou validado."""


class ErroSalvarRelatorioError(RelatorioError):
    """Indica que o relatório não pode ser salvo."""


class RelatorioService:

    def carregar_chamadas(
        self,
        caminho: str | PathLike[str],
    ) -> list[Chamada]:
        caminho_arquivo = Path(caminho)

        try:
            with caminho_arquivo.open(
                "r",
                encoding="utf-8",
                newline="",
            ) as arquivo:
                leitor = csv.DictReader(arquivo)
                campos = set(leitor.fieldnames or [])
                campos_ausentes = CAMPOS_CSV_OBRIGATORIOS - campos

                if campos_ausentes:
                    campos_formatados = ", ".join(sorted(campos_ausentes))
                    raise ArquivoChamadasError(
                        f"O arquivo {caminho_arquivo} não possui os campos "
                        f"obrigatórios: {campos_formatados}"
                    )

                chamadas: list[Chamada] = []
                for numero_linha, linha in enumerate(leitor, start=2):
                    chamadas.append(
                        self._converter_linha(
                            linha,
                            caminho_arquivo,
                            numero_linha,
                        )
                    )

                return chamadas
        except ArquivoChamadasError:
            raise
        except (OSError, UnicodeError, csv.Error) as exc:
            raise ArquivoChamadasError(
                f"Não foi possível ler o arquivo de chamadas "
                f"{caminho_arquivo}: {exc}"
            ) from exc

    def gerar_indicadores(
        self,
        chamadas: Sequence[Chamada],
    ) -> Indicadores:
        total = len(chamadas)
        atendidas = [
            chamada
            for chamada in chamadas
            if chamada["status"] == STATUS_ATENDIDA
        ]
        tempo_total = sum(chamada["duracao"] for chamada in atendidas)
        tempo_medio = tempo_total / len(atendidas) if atendidas else 0

        return {
            "total_chamadas": total,
            "atendidas": len(atendidas),
            "nao_atendidas": total - len(atendidas),
            "tempo_total": tempo_total,
            "tempo_medio": round(tempo_medio, 2),
        }

    def salvar_relatorio(
        self,
        indicadores: Mapping[str, object],
        caminho: str | PathLike[str],
    ) -> None:
        caminho_relatorio = Path(caminho)
        arquivo_temporario: Path | None = None

        try:
            caminho_relatorio.parent.mkdir(parents=True, exist_ok=True)

            with tempfile.NamedTemporaryFile(
                "w",
                encoding="utf-8",
                dir=caminho_relatorio.parent,
                prefix=f".{caminho_relatorio.name}.",
                suffix=".tmp",
                delete=False,
            ) as arquivo:
                arquivo_temporario = Path(arquivo.name)
                json.dump(
                    dict(indicadores),
                    arquivo,
                    indent=4,
                    ensure_ascii=False,
                )
                arquivo.flush()

            arquivo_temporario.replace(caminho_relatorio)
        except (OSError, TypeError, ValueError) as exc:
            if arquivo_temporario is not None:
                try:
                    arquivo_temporario.unlink(missing_ok=True)
                except OSError:
                    pass

            raise ErroSalvarRelatorioError(
                f"Não foi possível salvar o relatório "
                f"{caminho_relatorio}: {exc}"
            ) from exc

    @staticmethod
    def _converter_linha(
        linha: Mapping[str, str | None],
        caminho_arquivo: Path,
        numero_linha: int,
    ) -> Chamada:
        valores_ausentes = [
            campo
            for campo in CAMPOS_CSV_OBRIGATORIOS
            if (valor := linha.get(campo)) is None or not valor.strip()
        ]
        if valores_ausentes:
            campos_formatados = ", ".join(sorted(valores_ausentes))
            raise ArquivoChamadasError(
                f"O arquivo {caminho_arquivo}, linha {numero_linha}, "
                f"possui campos vazios ou ausentes: {campos_formatados}"
            )

        try:
            identificador = int(cast(str, linha["id"]))
            duracao = int(cast(str, linha["duracao"]))
        except (TypeError, ValueError) as exc:
            raise ArquivoChamadasError(
                f"O arquivo {caminho_arquivo}, linha {numero_linha}, "
                "possui id ou duração inválidos"
            ) from exc

        if identificador < 0:
            raise ArquivoChamadasError(
                f"O arquivo {caminho_arquivo}, linha {numero_linha}, "
                "possui id negativo"
            )

        if duracao < 0:
            raise ArquivoChamadasError(
                f"O arquivo {caminho_arquivo}, linha {numero_linha}, "
                "possui duração negativa"
            )

        status = cast(str, linha["status"]).strip()
        if status not in STATUS_CHAMADA_VALIDOS:
            raise ArquivoChamadasError(
                f"O arquivo {caminho_arquivo}, linha {numero_linha}, "
                f"possui status inválido: {status}"
            )

        return {
            "id": identificador,
            "cliente": cast(str, linha["cliente"]).strip(),
            "duracao": duracao,
            "status": status,
        }
