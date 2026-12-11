from typing import Literal

from pydantic import BaseModel, Field, field_validator

from app.ml.predictor import normalizar_texto


class RiskRequest(BaseModel):

    @field_validator(
        "tipo_conta",
        "tipo_transacao",
        "modalidade",
        "categoria",
        "destino_novo",
        mode="before"
    )
    @classmethod
    def normalizar_categorias(cls, valor):
        return normalizar_texto(valor)

    idade_cliente: int = Field(ge=0)

    tipo_conta: Literal[
        "corrente",
        "poupanca"
    ]

    tipo_transacao: Literal[
        "deposito",
        "saque",
        "transferencia"
    ]

    modalidade: Literal[
        "nao_se_aplica",
        "pix",
        "ted"
    ]

    categoria: Literal[
        "contas",
        "deposito",
        "educacao",
        "familia",
        "lazer",
        "mercado",
        "nao_informada",
        "outros",
        "salario",
        "saude",
        "transporte"
    ] | None = None

    valor: float = Field(gt=0, allow_inf_nan=False)

    saldo_antes: float = Field(allow_inf_nan=False)

    destino_novo: Literal["nao", "sim"]

    idade_conta_destino_dias: int | None = Field(
        default=None,
        ge=0,
        le=9223372036854775807
    )

    transacoes_24h: int = Field(ge=0)


class RiskResponse(BaseModel):
    classificacao: Literal["NORMAL", "SUSPEITA"]
    nivel_risco: Literal["BAIXO", "ALTO"]
    pontuacao_risco: float = Field(ge=0, le=1)
    modelo: str