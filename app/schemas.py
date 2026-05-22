from datetime import date, datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class TipoTransacao(str, Enum):
    receita = "receita"
    despesa = "despesa"


class TransacaoCreate(BaseModel):
    descricao: str = Field(min_length=3, max_length=120)
    valor: float = Field(gt=0)
    tipo: TipoTransacao
    categoria: Optional[str] = Field(default=None, max_length=60)
    data: Optional[date] = None


class TransacaoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    descricao: str
    valor: float
    tipo: TipoTransacao
    categoria: Optional[str] = None
    data: Optional[date] = None
    criado_em: datetime


class MetaCreate(BaseModel):
    categoria: str = Field(min_length=1, max_length=60)
    valor_limite: float = Field(gt=0)


class MetaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    categoria: str
    valor_limite: float
    criado_em: datetime


class UsuarioCreate(BaseModel):
    nome: str = Field(min_length=2, max_length=100)
    email: EmailStr
    senha: str = Field(min_length=8, max_length=128)


class UsuarioResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr


class Token(BaseModel):
    access_token: str
    token_type: str
