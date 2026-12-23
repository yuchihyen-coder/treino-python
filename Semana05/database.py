import sqlite3
from pathlib import Path


CAMINHO_BD = Path(__file__).with_name("clientes.db")


def conectar() -> sqlite3.Connection:
    connection = sqlite3.connect(CAMINHO_BD)
    return connection


def desconectar(connection: sqlite3.Connection) -> None:
    connection.close()


def criar_tabela() -> None:
    connection = conectar()
    try:
        cursor = connection.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS clientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                email TEXT NOT NULL,
                telefone TEXT
            )
            """
        )
        connection.commit()
    finally:
        desconectar(connection)


if __name__ == "__main__":
    criar_tabela()
    print("Tabela criada com sucesso!")