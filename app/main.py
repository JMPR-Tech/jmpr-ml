
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, field_validator

from app.api.routes.risk import router as risk_router
from app.ml.model_loader import carregar_modelo
from app.ml.predictor import (
    ErroValidacaoTransacao,
    normalizar_texto,
    prever
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    modelo, colunas = carregar_modelo()

    app.state.modelo = modelo
    app.state.colunas = colunas

    yield


app = FastAPI(
    title="Jumper Guard - API de Machine Learning",
    description="API para análise de risco de transações Pix",
    version="1.0.0",
    lifespan=lifespan
)


app.include_router(risk_router)


class Transacao(BaseModel):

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

    idade_cliente: int

    tipo_conta: Literal["corrente", "poupanca"]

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

    valor: float
    saldo_antes: float
    destino_novo: Literal["nao", "sim"]
    idade_conta_destino_dias: float | None = None
    transacoes_24h: int


@app.get("/health")
def health_check():
    return {
        "status": "UP",
        "service": "jumper-guard-ml"
    }


@app.post("/predict")
def predict_endpoint(
    transacao: Transacao,
    request: Request
):
    try:
        return prever(
            transacao.model_dump(),
            request.app.state.modelo,
            request.app.state.colunas
        )

    except ErroValidacaoTransacao as erro:
        raise HTTPException(
            status_code=422,
            detail=str(erro)
        ) from erro