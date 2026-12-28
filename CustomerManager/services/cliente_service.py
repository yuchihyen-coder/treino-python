from __future__ import annotations

import re
from collections.abc import Mapping


class ClienteDadosInvalidosError(ValueError):
    pass


class ClienteService:
    _EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    @classmethod
    def validar_cadastro(
        cls,
        nome: object,
        email: object,
    ) -> tuple[str, str]:
        nome_normalizado = cls.validar_nome(nome)
        email_normalizado = cls.validar_email(email)
        return nome_normalizado, email_normalizado

    @classmethod
    def validar_nome(cls, nome: object) -> str:
        if not isinstance(nome, str) or not nome.strip():
            raise ClienteDadosInvalidosError("O nome do cliente nao pode ser vazio.")
        return nome.strip()

    @classmethod
    def validar_email(cls, email: object) -> str:
        if not isinstance(email, str) or not cls._EMAIL_PATTERN.fullmatch(email.strip()):
            raise ClienteDadosInvalidosError("O e-mail informado e invalido.")
        return email.strip()

    @classmethod
    def validar_atualizacao(
        cls,
        dados: Mapping[str, object],
        nome_atual: object,
        email_atual: object,
    ) -> tuple[str, str]:
        nome = dados["nome"] if "nome" in dados else nome_atual
        email = dados["email"] if "email" in dados else email_atual
        return cls.validar_cadastro(nome, email)