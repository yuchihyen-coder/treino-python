from contatos import (
    alterar_contato_dados,
    adicionar_contato,
    excluir_contato,
    listar_contatos,
    pesquisar_contatos,
)


def mostrar_menu() -> None:
    print("\n=== GERENCIADOR DE CONTATOS ===")
    print("1 - Adicionar contato")
    print("2 - Listar contatos")
    print("3 - Buscar contato")
    print("4 - Alterar contato")
    print("5 - Excluir contato")
    print("0 - Sair")


def main() -> None:
    while True:
        mostrar_menu()
        opcao = input("\nEscolha uma opção: ").strip()

        if opcao == "1":
            nome = input("Nome: ")
            telefone = input("Telefone: ")
            email = input("Email: ")
            adicionar_contato(nome, telefone, email)

        elif opcao == "2":
            listar_contatos()

        elif opcao == "3":
            termo = input("Nome para pesquisar: ")
            contatos = pesquisar_contatos(termo)
            if not contatos:
                print("Contato não encontrado.")
            else:
                for contato in contatos:
                    print(
                        f"\nID: {contato.id}\n"
                        f"Nome: {contato.nome}\n"
                        f"Telefone: {contato.telefone}\n"
                        f"Email: {contato.email}"
                    )

        elif opcao == "4":
            nome = input("Nome do contato: ")
            telefone = input("Novo telefone (vazio mantém): ")
            email = input("Novo email (vazio mantém): ")
            alterar_contato_dados(nome, telefone or None, email or None)

        elif opcao == "5":
            nome = input("Nome para excluir: ")
            if excluir_contato(nome):
                print("Contato excluído.")
            else:
                print("Contato não encontrado.")

        elif opcao == "0":
            print("Encerrando aplicação.")
            break

        else:
            print("Opção inválida.")


if __name__ == "__main__":
    main()
