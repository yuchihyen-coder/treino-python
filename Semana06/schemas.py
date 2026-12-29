from pydantic import BaseModel, EmailStr, Field


class ClienteCreate(BaseModel):

    nome: str = Field(
        min_length=3,
        max_length=100
    )

    email: EmailStr

    telefone: str = Field(
        min_length=8,
        max_length=20
    )


class ClienteUpdate(BaseModel):

    nome: str | None = Field(
        min_length=3,
        max_length=100,
        default=None
    )

    email: EmailStr | None = Field(
        default=None
    )

    telefone: str | None = Field(
        min_length=8,
        max_length=20,
        default=None
    )


class ClienteResponse(BaseModel):

    id: int

    nome: str

    email: EmailStr

    telefone: str