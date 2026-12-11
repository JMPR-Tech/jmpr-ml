
import logging

from app.schemas.errors import ErroAPI, ErroValidacaoAPI

from fastapi import APIRouter, HTTPException, Request

from app.schemas.risk import RiskRequest, RiskResponse
from app.ml.predictor import ErroValidacaoTransacao

from app.services.prediction_service import (
    analisar_risco,
    ModelUnavailableError,
    PredictionError
)


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/v1",
    tags=["Analise de Risco"]
)


@router.post(
    "/analise-risco",
    response_model=RiskResponse,
    summary="Analisar risco de uma transacao",
    description="Executa a previsao de risco para o Backend Java.",
    responses={
        422: {
            "model": ErroValidacaoAPI,
            "description": "Dados ausentes ou invalidos."
        },
        500: {
            "model": ErroAPI,
            "description": "Falha interna durante a previsao."
        },
        503: {
            "model": ErroAPI,
            "description": "Modelo indisponivel."
        }
    }
)
def analisar_transacao(
    transacao: RiskRequest,
    request: Request
):
    try:
        modelo = getattr(
            request.app.state,
            "modelo",
            None
        )

        colunas = getattr(
            request.app.state,
            "colunas",
            None
        )

        return analisar_risco(
            transacao,
            modelo,
            colunas
        )

    except ErroValidacaoTransacao as erro:
        raise HTTPException(
            status_code=422,
            detail="Dados da transacao invalidos."
        ) from erro

    except ModelUnavailableError as erro:
        raise HTTPException(
            status_code=503,
            detail="Modelo de Machine Learning indisponivel."
        ) from erro

    except PredictionError as erro:
        raise HTTPException(
            status_code=500,
            detail="Erro ao executar a analise de risco."
        ) from erro

    except Exception as erro:
        logger.exception(
            "Falha na analise de risco."
        )

        raise HTTPException(
            status_code=500,
            detail="Erro ao executar a analise de risco."
        ) from erro