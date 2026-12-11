from typing import Literal

from pydantic import BaseModel


class ErroAPI(BaseModel):
    detail: str


class CampoInvalido(BaseModel):
    loc: list[str | int]
    type: str
    msg: str


class ErroValidacaoAPI(BaseModel):
    detail: list[CampoInvalido] | str


class RespostaHealth(BaseModel):
    status: Literal["UP", "DOWN"]
    service: str