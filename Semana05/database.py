import sqlite3
from pathlib import Path


CAMINHO_BD = Path(__file__).with_name("clientes.db")


def conectar() -> sqlite3.Connection:
    connection = sqlite3.connect(CAMINHO_BD)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def desconectar(connection: sqlite3.Connection) -> None:
    connection.close()


def criar_tabelas() -> None:
    connection = conectar()
    try:
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys = ON")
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
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS pedidos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente_id INTEGER NOT NULL,
                descricao TEXT NOT NULL,
                valor REAL NOT NULL,

                FOREIGN KEY (cliente_id)
                    REFERENCES clientes(id)
            )
            """
        )
        connection.commit()
    except Exception as e:
        print(e)
    finally:
        desconectar(connection)


def inserir_cliente(
    nome: str,
    email: str,
    telefone: str,
) -> int | None:
    connection = conectar()
    try:
        cursor = connection.cursor()
        cursor.execute(
            """
            INSERT INTO clientes
            (nome, email, telefone)
            VALUES (?, ?, ?)
            """,
            (nome, email, telefone),
        )
        connection.commit()
        cliente = cursor.lastrowid
    except Exception as e:
        print(e)
        cliente = None
    else:
        print("Cliente cadastrado!")
    finally:
        desconectar(connection)
    return cliente

def listar_clientes() -> list | None:   
    connection = conectar()
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT id, nome, email, telefone FROM clientes")
        lista_cliente = cursor.fetchall()
    except Exception as e:
        print(e)
        lista_cliente = None
    finally:
        desconectar(connection)
    return lista_cliente

def alterar_cliente(id: int, nome: str, email: str, telefone: str) -> bool:
    connection = conectar()
    try:
        cursor = connection.cursor()
        cursor.execute(
            "UPDATE clientes SET nome=?, email=?, telefone=? WHERE id=?",
            (nome, email, telefone, id)
        )
        connection.commit()      
        if cursor.rowcount > 0:            
            print("Cliente alterado!")  
            return True
        else:
            print("Cliente não encontrado")
            return False
    except Exception as e:
        print(e)
        return False
    finally:
        desconectar(connection)

def deletar_cliente(id: int) -> bool:
    connection = conectar()
    try:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM clientes WHERE id=?", (id,))
        connection.commit()
        return cursor.rowcount > 0
    except Exception as e:
        print(e)
        return False
    finally:
        desconectar(connection)

def deletar_tudo_cliente() -> int:
    connection = conectar()
    try:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM clientes")
        connection.commit()
        print(f"Deletou {cursor.rowcount} clientes")
        return cursor.rowcount
    except Exception as e:
        print(e)
    finally:
        desconectar(connection)
    return 0

def pesquisar_cliente(nome: str) -> list | None:
    connection = conectar()
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT id, nome, email, telefone FROM clientes WHERE nome LIKE ?", (f"%{nome}%",))
        return cursor.fetchall()
    except Exception as e:
        print(e)
    finally:
        desconectar(connection)
    return None

def inserir_pedido(
    cliente_id: int,
    descricao: str,
    valor: float,
) -> int | None:
    connection = conectar()
    try:
        cursor = connection.cursor()
        cursor.execute(
            """
            INSERT INTO pedidos (cliente_id, descricao, valor)
            VALUES (?, ?, ?)
            """,
            (cliente_id, descricao, valor),
        )
        connection.commit()
        pedido = cursor.lastrowid
    except Exception as e:
        print(e)
        pedido = None
    else:
        print("Pedido cadastrado!")
    finally:
        desconectar(connection)
    return pedido


def alterar_pedido(
    id: int,
    cliente_id: int,
    descricao: str,
    valor: float,
) -> bool:
    connection = conectar()
    try:
        cursor = connection.cursor()
        cursor.execute(
            """
            UPDATE pedidos
            SET cliente_id=?, descricao=?, valor=?
            WHERE id=?
            """,
            (cliente_id, descricao, valor, id),
        )
        connection.commit()
        if cursor.rowcount > 0:
            print("Pedido alterado!")
            return True

        print("Pedido não encontrado")
        return False
    except Exception as e:
        print(e)
        return False
    finally:
        desconectar(connection)


def listar_pedidos(cliente_id: int) -> list | None:
    connection = conectar()
    try:
        cursor = connection.cursor()
        if cliente_id == 0:
            cursor.execute(
                """
                SELECT
                    p.id,
                    c.nome,
                    p.descricao,
                    p.valor
                FROM clientes c
                INNER JOIN pedidos p
                    ON c.id = p.cliente_id
                """
            )
        else:
            cursor.execute(
                """
                SELECT
                    p.id,
                    c.nome,
                    p.descricao,
                    p.valor
                FROM clientes c
                INNER JOIN pedidos p
                    ON c.id = p.cliente_id
                WHERE c.id = ?
                """,
                (cliente_id,),
            )
        return cursor.fetchall()
    except Exception as e:
        print(e)
    finally:
        desconectar(connection)
    return None

if __name__ == "__main__":
    criar_tabelas()
    print("Tabela criada com sucesso!")