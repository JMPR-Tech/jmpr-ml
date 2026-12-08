
from typing import Literal
from pydantic import BaseModel, Field


class RiskRequest(BaseModel):
    idade_cliente: int
    tipo_conta: str
    tipo_transacao: str
    modalidade: str
    categoria: str | None = None
    valor: float
    saldo_antes: float
    destino_novo: str
    idade_conta_destino_dias: float | None = None
    transacoes_24h: int


class RiskResponse(BaseModel):
    classificacao: Literal["NORMAL", "SUSPEITA"]
    nivel_risco: Literal["BAIXO", "ALTO"]
    pontuacao_risco: float = Field(ge=0, le=1)
    modelo: str 
