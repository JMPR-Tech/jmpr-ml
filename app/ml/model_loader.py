from pathlib import Path

import joblib


# Localiza os arquivos do modelo
PASTA_PROJETO = Path(__file__).resolve().parents[2]
PASTA_ARTIFATOS = PASTA_PROJETO / "artifacts"

ARQUIVO_MODELO = PASTA_ARTIFATOS / "modelo_fraude.joblib"
ARQUIVO_COLUNAS = PASTA_ARTIFATOS / "colunas.joblib"


def carregar_modelo():

    # Verifica se os arquivos necessários existem
    if not ARQUIVO_MODELO.is_file():
        raise FileNotFoundError(
            f"Modelo não encontrado: {ARQUIVO_MODELO}"
        )

    if not ARQUIVO_COLUNAS.is_file():
        raise FileNotFoundError(
            f"Colunas não encontradas: {ARQUIVO_COLUNAS}"
        )

    # Carrega o modelo e as colunas
    try:
        modelo = joblib.load(ARQUIVO_MODELO)
        colunas = joblib.load(ARQUIVO_COLUNAS)

    except Exception as erro:
        raise RuntimeError(
            "Falha ao carregar os arquivos do modelo."
        ) from erro

    # Verifica se as colunas são compatíveis com o modelo
    if hasattr(modelo, "feature_names_in_"):
        if list(modelo.feature_names_in_) != list(colunas):
            raise ValueError(
                "As colunas salvas não correspondem às features do modelo."
            )

    elif hasattr(modelo, "n_features_in_"):
        if modelo.n_features_in_ != len(colunas):
            raise ValueError(
                "A quantidade de colunas não corresponde ao modelo."
            )

    else:
        raise ValueError(
            "Não foi possível validar as features do modelo."
        )

    return modelo, list(colunas)
