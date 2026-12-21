import pytest

from contact_manager import contatos


@pytest.fixture
def manager(tmp_path):
    return contatos.ContatosManager(tmp_path / "contatos.db")


@pytest.fixture
def gerenciador_temporario(tmp_path, monkeypatch):
    gerenciador = contatos.ContatosManager(tmp_path / "contatos.db")
    monkeypatch.setattr(contatos, "_gerenciador_padrao", gerenciador)
    return gerenciador


def test_adicionar_normaliza_e_retorna_contato(manager):
    contato = manager.adicionar("  Ana Silva  ", " 11999999999 ", " ana@example.com ")

    assert contato.nome == "Ana Silva"
    assert contato.telefone == "11999999999"
    assert contato.email == "ana@example.com"


def test_adicionar_nome_obrigatorio(manager):
    with pytest.raises(ValueError, match="O nome é obrigatório"):
        manager.adicionar("   ")


def test_adicionar_email_invalido(manager):
    with pytest.raises(ValueError, match="email informado é inválido"):
        manager.adicionar("Ana", email="email-invalido")


def test_adicionar_contato_duplicado_com_normalizacao(manager):
    manager.adicionar("Ana Silva")

    with pytest.raises(ValueError, match="Contato já existe"):
        manager.adicionar("  ANA SILVA ")


def test_listar_retorna_contatos_em_ordem(manager):
    manager.adicionar("Zeca")
    manager.adicionar("Ana")

    assert [contato.nome for contato in manager.listar()] == ["Ana", "Zeca"]


def test_buscar_e_pesquisar(manager):
    manager.adicionar("Ana Silva")

    assert manager.buscar("ana silva").nome == "Ana Silva"
    assert manager.buscar("Nao Existe") is None
    assert [contato.nome for contato in manager.pesquisar("sil")] == ["Ana Silva"]


def test_pesquisar_termo_vazio_retorna_todos(manager):
    manager.adicionar("Ana")
    manager.adicionar("Bruno")

    assert [contato.nome for contato in manager.pesquisar("  ")] == ["Ana", "Bruno"]


def test_buscar_por_id(manager):
    contato = manager.adicionar("Ana")

    assert manager.buscar_por_id(contato.id) == contato
    assert manager.buscar_por_id(999) is None


def test_excluir_por_nome_e_por_id(manager):
    contato = manager.adicionar("Ana")

    assert manager.excluir_por_id(contato.id)
    assert not manager.excluir_por_id(contato.id)

    manager.adicionar("Bruno")
    assert manager.excluir("bruno")
    assert not manager.excluir("Bruno")


def test_alterar_mantem_campos_vazios_e_atualiza_informados(manager):
    manager.adicionar("Ana", "111", "ana@example.com")

    assert manager.alterar("Ana", "", "")
    contato = manager.buscar("Ana")
    assert contato.telefone == "111"
    assert contato.email == "ana@example.com"

    assert manager.alterar("Ana", "222", "novo@example.com")
    contato = manager.buscar("Ana")
    assert contato.telefone == "222"
    assert contato.email == "novo@example.com"


def test_alterar_contato_inexistente_e_email_invalido(manager):
    assert not manager.alterar("Inexistente", "123")

    manager.adicionar("Ana", email="ana@example.com")
    with pytest.raises(ValueError, match="email informado é inválido"):
        manager.alterar("Ana", email="email-invalido")


def test_funcoes_de_alto_nivel_adicionar_buscar_pesquisar_e_excluir(
    gerenciador_temporario, capsys
):
    assert contatos.adicionar_contato("Ana", "111", "ana@example.com")
    assert "Contato cadastrado com sucesso!" in capsys.readouterr().out

    assert contatos.buscar_contato("ana").nome == "Ana"
    assert [contato.nome for contato in contatos.pesquisar_contatos("an")] == ["Ana"]
    assert contatos.excluir_contato("ANA")
    assert contatos.buscar_contato("Ana") is None


def test_adicionar_alto_nivel_rejeita_erro(gerenciador_temporario, capsys):
    assert not contatos.adicionar_contato("Ana", email="email-invalido")
    assert "O email informado é inválido." in capsys.readouterr().out


def test_alterar_alto_nivel(gerenciador_temporario, capsys):
    gerenciador_temporario.adicionar("Ana", "111", "ana@example.com")

    assert contatos.alterar_contato_dados("Ana", "222", "novo@example.com")
    assert "Contato atualizado com sucesso!" in capsys.readouterr().out
    assert gerenciador_temporario.buscar("Ana").telefone == "222"


def test_alterar_alto_nivel_contato_inexistente(gerenciador_temporario, capsys):
    assert not contatos.alterar_contato_dados("Inexistente")
    assert "Contato não encontrado!" in capsys.readouterr().out


def test_listar_alto_nivel(gerenciador_temporario, capsys):
    contatos.listar_contatos()
    assert "Nenhum contato cadastrado." in capsys.readouterr().out

    gerenciador_temporario.adicionar("Ana", "111", "ana@example.com")
    contatos.listar_contatos()
    saida = capsys.readouterr().out
    assert "Nome: Ana" in saida
    assert "Telefone: 111" in saida


def test_ordenar_por_nome_eh_compatibilidade():
    assert contatos.ordenar_contatos_por_nome() is None
