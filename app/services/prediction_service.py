from app.schemas.risk import RiskRequest, RiskResponse


class ModelUnavailableError(Exception):
    pass


def analisar_risco(transacao: RiskRequest) -> RiskResponse:
    try:
        from app.ml.predictor import prever
    except (ImportError, FileNotFoundError, RuntimeError) as erro:
        raise ModelUnavailableError(
            "Modelo de Machine Learning indisponivel."
        ) from erro

    dados = transacao.model_dump()

    resultado = prever(dados)

    suspeita = resultado["suspeita"]

    classificacao = "SUSPEITA" if suspeita else "NORMAL"
    nivel_risco = "ALTO" if suspeita else "BAIXO"

    return RiskResponse(
        classificacao=classificacao,
        nivel_risco=nivel_risco,
        pontuacao_risco=resultado["probabilidade"],
        modelo="RandomForest"
    )