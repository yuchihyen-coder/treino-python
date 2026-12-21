import re
import sqlite3
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Contato:
    id: int
    nome: str
    telefone: str
    email: str


class ContatosManager:
    def __init__(self, database_path: str | Path | None = None) -> None:
        self.database_path = (
            Path(database_path)
            if database_path is not None
            else Path(__file__).with_name("contatos.db")
        )
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._criar_tabela()

    def _conectar(self) -> sqlite3.Connection:
        conexao = sqlite3.connect(self.database_path)
        conexao.row_factory = sqlite3.Row
        return conexao

    def _criar_tabela(self) -> None:
        with self._conectar() as conexao:
            conexao.execute(
                """
                CREATE TABLE IF NOT EXISTS contatos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome TEXT NOT NULL,
                    telefone TEXT NOT NULL DEFAULT '',
                    email TEXT NOT NULL DEFAULT '',
                    nome_normalizado TEXT NOT NULL UNIQUE
                )
                """
            )

    @staticmethod
    def _normalizar(texto: str) -> str:
        return texto.strip().casefold()

    @staticmethod
    def _validar_email(email: str) -> bool:
        return not email or re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) is not None

    def adicionar(self, nome: str, telefone: str = "", email: str = "") -> Contato:
        nome = nome.strip()
        telefone = telefone.strip()
        email = email.strip()

        if not nome:
            raise ValueError("O nome é obrigatório.")
        if not self._validar_email(email):
            raise ValueError("O email informado é inválido.")

        nome_normalizado = self._normalizar(nome)
        with self._conectar() as conexao:
            existente = conexao.execute(
                "SELECT 1 FROM contatos WHERE nome_normalizado = ?",
                (nome_normalizado,),
            ).fetchone()
            if existente is not None:
                raise ValueError("Contato já existe!")

            cursor = conexao.execute(
                """
                INSERT INTO contatos (nome, telefone, email, nome_normalizado)
                VALUES (?, ?, ?, ?)
                """,
                (nome, telefone, email, nome_normalizado),
            )
            contato_id = cursor.lastrowid

        if contato_id is None:
            raise RuntimeError("Não foi possível cadastrar o contato.")
        return Contato(contato_id, nome, telefone, email)

    def listar(self) -> list[Contato]:
        with self._conectar() as conexao:
            linhas = conexao.execute(
                "SELECT id, nome, telefone, email FROM contatos "
                "ORDER BY nome COLLATE NOCASE"
            ).fetchall()
        return [Contato(**dict(linha)) for linha in linhas]

    def buscar(self, nome: str) -> Contato | None:
        nome_normalizado = self._normalizar(nome)
        if not nome_normalizado:
            return None

        with self._conectar() as conexao:
            linha = conexao.execute(
                "SELECT id, nome, telefone, email FROM contatos "
                "WHERE nome_normalizado = ?",
                (nome_normalizado,),
            ).fetchone()
        return Contato(**dict(linha)) if linha is not None else None

    def pesquisar(self, termo: str) -> list[Contato]:
        termo_normalizado = self._normalizar(termo)
        if not termo_normalizado:
            return self.listar()

        with self._conectar() as conexao:
            linhas = conexao.execute(
                "SELECT id, nome, telefone, email FROM contatos "
                "WHERE nome_normalizado LIKE ? "
                "ORDER BY nome COLLATE NOCASE",
                (f"%{termo_normalizado}%",),
            ).fetchall()
        return [Contato(**dict(linha)) for linha in linhas]

    def buscar_por_id(self, contato_id: int) -> Contato | None:
        with self._conectar() as conexao:
            linha = conexao.execute(
                "SELECT id, nome, telefone, email FROM contatos WHERE id = ?",
                (contato_id,),
            ).fetchone()
        return Contato(**dict(linha)) if linha is not None else None

    def excluir(self, nome: str) -> bool:
        contato = self.buscar(nome)
        if contato is None:
            return False

        with self._conectar() as conexao:
            conexao.execute("DELETE FROM contatos WHERE id = ?", (contato.id,))
        return True

    def excluir_por_id(self, contato_id: int) -> bool:
        with self._conectar() as conexao:
            cursor = conexao.execute("DELETE FROM contatos WHERE id = ?", (contato_id,))
        return cursor.rowcount > 0

    def alterar(
        self,
        nome: str,
        telefone: str | None = None,
        email: str | None = None,
    ) -> bool:
        contato = self.buscar(nome)
        if contato is None:
            return False

        novo_telefone = (
            contato.telefone if telefone is None or not telefone.strip() else telefone.strip()
        )
        novo_email = contato.email if email is None or not email.strip() else email.strip()
        if not self._validar_email(novo_email):
            raise ValueError("O email informado é inválido.")

        with self._conectar() as conexao:
            conexao.execute(
                "UPDATE contatos SET telefone = ?, email = ? WHERE id = ?",
                (novo_telefone, novo_email, contato.id),
            )
        return True


_gerenciador_padrao = ContatosManager()


def adicionar_contato(nome: str, telefone: str = "", email: str = "") -> bool:
    try:
        _gerenciador_padrao.adicionar(nome, telefone, email)
        print("Contato cadastrado com sucesso!")
        return True
    except ValueError as erro:
        print(erro)
        return False


def listar_contatos() -> None:
    contatos = _gerenciador_padrao.listar()
    if not contatos:
        print("Nenhum contato cadastrado.")
        return

    for contato in contatos:
        print(
            f"\nID: {contato.id}\n"
            f"Nome: {contato.nome}\n"
            f"Telefone: {contato.telefone}\n"
            f"Email: {contato.email}"
        )


def buscar_contato(nome: str) -> Contato | None:
    return _gerenciador_padrao.buscar(nome)


def pesquisar_contatos(termo: str) -> list[Contato]:
    return _gerenciador_padrao.pesquisar(termo)


def excluir_contato(nome: str) -> bool:
    return _gerenciador_padrao.excluir(nome)


def alterar_contato_dados(
    nome: str,
    telefone: str | None = None,
    email: str | None = None,
) -> bool:
    try:
        if not _gerenciador_padrao.alterar(nome, telefone, email):
            print("Contato não encontrado!")
            return False
        print("Contato atualizado com sucesso!")
        return True
    except ValueError as erro:
        print(erro)
        return False


def ordenar_contatos_por_nome() -> None:
    # Compatibilidade com versões anteriores. A listagem já é ordenada no banco.
    pass
