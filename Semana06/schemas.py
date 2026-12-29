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