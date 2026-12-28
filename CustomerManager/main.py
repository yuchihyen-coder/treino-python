from database.connection import init_db


def main() -> None:
    init_db()
    print("Banco de dados inicializado.")


if __name__ == "__main__":
    main()