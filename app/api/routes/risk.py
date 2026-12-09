
import logging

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
    response_model=RiskResponse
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