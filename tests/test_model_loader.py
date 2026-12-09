
from unittest.mock import patch

import pytest

from app.ml import model_loader


def test_modelo_nao_encontrado():
    with patch.object(
        model_loader,
        "ARQUIVO_MODELO",
        model_loader.Path("/caminho/inexistente/modelo.joblib")
    ):
        with pytest.raises(FileNotFoundError, match="Modelo não encontrado"):
            model_loader.carregar_modelo()


def test_colunas_nao_encontradas():
    with patch.object(
        model_loader,
        "ARQUIVO_COLUNAS",
        model_loader.Path("/caminho/inexistente/colunas.joblib")
    ):
        with pytest.raises(FileNotFoundError, match="Colunas não encontradas"):
            model_loader.carregar_modelo()


def test_falha_ao_carregar_arquivos():
    with patch.object(
        model_loader.Path,
        "is_file",
        return_value=True
    ), patch.object(
        model_loader.joblib,
        "load",
        side_effect=OSError("Arquivo corrompido")
    ):
        with pytest.raises(RuntimeError, match="Falha ao carregar"):
            model_loader.carregar_modelo()


def test_quantidade_de_colunas_incompativel():
    modelo_falso = type(
        "ModeloFalso",
        (),
        {"n_features_in_": 3}
    )()

    with patch.object(
        model_loader.Path,
        "is_file",
        return_value=True
    ), patch.object(
        model_loader.joblib,
        "load",
        side_effect=[modelo_falso, ["coluna_a", "coluna_b"]]
    ):
        with pytest.raises(ValueError, match="quantidade de colunas"):
            model_loader.carregar_modelo()

def test_nomes_das_colunas_incompativeis():
    modelo_falso = type(
        "ModeloFalso",
        (),
        {"feature_names_in_": ["coluna_a", "coluna_b"]}
    )()

    with patch.object(
        model_loader.Path,
        "is_file",
        return_value=True
    ), patch.object(
        model_loader.joblib,
        "load",
        side_effect=[modelo_falso, ["coluna_a", "coluna_c"]]
    ):
        with pytest.raises(ValueError, match="não correspondem"):
            model_loader.carregar_modelo()
