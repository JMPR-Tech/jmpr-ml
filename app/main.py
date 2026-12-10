from fastapi import FastAPI
from pydantic import BaseModel

from app.ml.predictor import prever


app = FastAPI(
    title="Jumper Guard - API de Machine Learning",
    description="API para análise de risco de transações Pix",
    version="1.0.0"
)


class Transacao(BaseModel):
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


@app.get("/health")
def health_check():
    return {
        "status": "UP",
        "service": "jumper-guard-ml"
    }


@app.post("/predict")
def predict(transacao: Transacao):
    resultado = prever(transacao.model_dump())

    return resultado