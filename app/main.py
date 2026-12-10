import logging

from app.schemas.errors import ErroAPI, ErroValidacaoAPI, RespostaHealth
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api.routes.risk import router as risk_router
from app.schemas.risk import RiskRequest
from app.ml.model_loader import carregar_modelo
from app.ml.predictor import (
    ErroValidacaoTransacao,
    prever
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):

    app.state.modelo = None
    app.state.colunas = None

    try:
        modelo, colunas = carregar_modelo()

        app.state.modelo = modelo
        app.state.colunas = colunas

        logger.info("Modelo carregado com sucesso.")

    except Exception:
        logger.exception(
            "Falha no carregamento do modelo."
        )

    yield

    app.state.modelo = None
    app.state.colunas = None


app = FastAPI(
    title="Jumper Guard - API de Machine Learning",
    description="API para análise de risco de transações Pix",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(risk_router)


# Preserva a referência ao schema legado.
Transacao = RiskRequest


@app.exception_handler(RequestValidationError)
async def tratar_erro_validacao(
    request: Request,
    erro: RequestValidationError
):
    return JSONResponse(
        status_code=422,
        content={
            "detail": [
                {
                    "loc": item["loc"],
                    "type": item["type"],
                    "msg": "Campo ausente ou invalido."
                }
                for item in erro.errors()
            ]
        }
    )


@app.get(
    "/health",
    responses={
        200: {
            "model": RespostaHealth,
            "description": "Modelo disponivel."
        },
        503: {
            "model": RespostaHealth,
            "description": "Modelo indisponivel."
        }
    }
)
def health_check(request: Request):

    modelo = getattr(
        request.app.state, "modelo", None
    )

    colunas = getattr(
        request.app.state, "colunas", None
    )

    if modelo is None or colunas is None:
        return JSONResponse(
            status_code=503,
            content={
                "status": "DOWN",
                "service": "jumper-guard-ml"
            }
        )

    return {
        "status": "UP",
        "service": "jumper-guard-ml"
    }


@app.post(
    "/predict",
    responses={
        422: {"model": ErroValidacaoAPI},
        500: {"model": ErroAPI},
        503: {"model": ErroAPI}
    }
)
def predict_endpoint(
    transacao: Transacao,
    request: Request
):

    modelo = getattr(
        request.app.state, "modelo", None
    )

    colunas = getattr(
        request.app.state, "colunas", None
    )

    if modelo is None or colunas is None:
        raise HTTPException(
            status_code=503,
            detail="Modelo de Machine Learning indisponivel."
        )

    try:
        return prever(
            transacao.model_dump(),
            modelo,
            colunas
        )

    except ErroValidacaoTransacao as erro:
        raise HTTPException(
            status_code=422,
            detail="Dados da transacao invalidos."
        ) from erro

    except Exception as erro:
        logger.exception(
            "Falha interna durante a previsao."
        )

        raise HTTPException(
            status_code=500,
            detail="Erro ao executar a analise de risco."
        ) from erro


# Preserva a precisao do limite inteiro de 64 bits no OpenAPI.
_openapi_original = app.openapi


def openapi_com_limite_long():
    schema = _openapi_original()

    campo = schema["components"]["schemas"]["RiskRequest"][
        "properties"
    ]["idade_conta_destino_dias"]

    for tipo in campo["anyOf"]:
        if tipo.get("type") == "integer":
            tipo["maximum"] = 9223372036854775807
            tipo["minimum"] = 0
            tipo["format"] = "int64"

    return schema


app.openapi = openapi_com_limite_long
