import pytest

from fastapi.testclient import TestClient
from unittest.mock import patch

from app.main import app
from app.ml.predictor import (
    ErroValidacaoTransacao,
    preparar_transacao
)


ENDPOINT = "/api/v1/analise-risco"

TRANSACAO_NORMAL = {
    "idade_cliente": 30,
    "tipo_conta": "corrente",
    "tipo_transacao": "transferencia",
    "modalidade": "pix",
    "categoria": None,
    "valor": 150.00,
    "saldo_antes": 3500.00,
    "destino_novo": "nao",
    "idade_conta_destino_dias": 365,
    "transacoes_24h": 2
}

TRANSACAO_SUSPEITA = {
    "idade_cliente": 72,
    "tipo_conta": "corrente",
    "tipo_transacao": "transferencia",
    "modalidade": "pix",
    "categoria": None,
    "valor": 15000.00,
    "saldo_antes": 16000.00,
    "destino_novo": "sim",
    "idade_conta_destino_dias": 1,
    "transacoes_24h": 25
}


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as cliente:
        yield cliente


def test_health(client):
    resposta = client.get("/health")

    assert resposta.status_code == 200
    assert resposta.json() == {
        "status": "UP",
        "service": "jumper-guard-ml"
    }


@pytest.mark.parametrize(
    "transacao, classificacao, nivel, pontuacao",
    [
        (TRANSACAO_NORMAL, "NORMAL", "BAIXO", 0),
        (TRANSACAO_SUSPEITA, "SUSPEITA", "ALTO", 0.78)
    ]
)
def test_analise_risco(
    client, transacao, classificacao, nivel, pontuacao
):
    resposta = client.post(
        ENDPOINT, json=transacao
    )

    assert resposta.status_code == 200

    dados = resposta.json()

    assert dados["classificacao"] == classificacao
    assert dados["nivel_risco"] == nivel
    assert dados["pontuacao_risco"] == pytest.approx(
        pontuacao
    )
    assert dados["modelo"] == "RandomForest"


@pytest.mark.parametrize("campo", [
    "idade_cliente",
    "tipo_conta",
    "tipo_transacao",
    "modalidade",
    "valor",
    "saldo_antes",
    "destino_novo",
    "transacoes_24h"
])
def test_campo_obrigatorio_ausente(client, campo):

    dados = TRANSACAO_NORMAL.copy()
    dados.pop(campo)

    resposta = client.post(ENDPOINT, json=dados)

    assert resposta.status_code == 422


@pytest.mark.parametrize("campo, valor", [
    ("idade_cliente", "invalido"),
    ("valor", "invalido"),
    ("saldo_antes", "invalido"),
    ("transacoes_24h", "invalido"),
    ("tipo_conta", ["corrente"]),
    ("tipo_conta", "desconhecida"),
    ("tipo_transacao", "invalida"),
    ("modalidade", "invalida"),
    ("categoria", "invalida"),
    ("destino_novo", "talvez"),
    ("idade_cliente", -1),
    ("valor", -100),
    ("valor", 0),
    ("transacoes_24h", -1),
    ("idade_conta_destino_dias", -1)
])
def test_dados_invalidos(client, campo, valor):

    dados = TRANSACAO_NORMAL.copy()
    dados[campo] = valor

    resposta = client.post(ENDPOINT, json=dados)

    assert resposta.status_code == 422


def test_campos_opcionais(client):

    dados = TRANSACAO_NORMAL.copy()

    dados.pop("categoria")
    dados.pop("idade_conta_destino_dias")

    resposta = client.post(ENDPOINT, json=dados)

    assert resposta.status_code == 200


def test_normalizacao(client):

    dados = TRANSACAO_NORMAL.copy()

    dados["tipo_conta"] = " CORRENTE "
    dados["tipo_transacao"] = "Transferência"
    dados["modalidade"] = "PIX"
    dados["destino_novo"] = "Não"

    resposta = client.post(ENDPOINT, json=dados)

    assert resposta.status_code == 200
    assert resposta.json()["classificacao"] == "NORMAL"


def test_estrutura_da_resposta(client):

    resposta = client.post(
        ENDPOINT, json=TRANSACAO_NORMAL
    )

    assert resposta.status_code == 200

    dados = resposta.json()

    assert set(dados.keys()) == {
        "classificacao",
        "nivel_risco",
        "pontuacao_risco",
        "modelo"
    }

    assert 0 <= dados["pontuacao_risco"] <= 1


def test_compatibilidade_features(client):

    modelo = app.state.modelo
    colunas = app.state.colunas

    dados = preparar_transacao(
        TRANSACAO_NORMAL, colunas
    )

    assert dados.shape == (1, 27)
    assert len(colunas) == 27
    assert modelo.n_features_in_ == 27
    assert list(dados.columns) == list(colunas)
    assert not dados.isna().any().any()

    if hasattr(modelo, "feature_names_in_"):
        assert list(modelo.feature_names_in_) == colunas


@pytest.mark.parametrize("erro", [
    ValueError("Informacao interna confidencial"),
    RuntimeError("Informacao interna confidencial")
])
def test_falha_interna(client, erro):

    with patch(
        "app.services.prediction_service.prever",
        side_effect=erro
    ):
        resposta = client.post(
            ENDPOINT, json=TRANSACAO_NORMAL
        )

    assert resposta.status_code == 500
    assert resposta.json() == {
        "detail": "Erro ao executar a analise de risco."
    }

    assert "Informacao interna confidencial" not in resposta.text


def test_erro_validacao_predictor(client):

    with patch(
        "app.services.prediction_service.prever",
        side_effect=ErroValidacaoTransacao(
            "Detalhe interno"
        )
    ):
        resposta = client.post(
            ENDPOINT, json=TRANSACAO_NORMAL
        )

    assert resposta.status_code == 422
    assert resposta.json() == {
        "detail": "Dados da transacao invalidos."
    }


def test_validacao_sem_expor_dados(client):

    dados = TRANSACAO_NORMAL.copy()

    dados["valor"] = "INFORMACAO_CONFIDENCIAL"

    resposta = client.post(ENDPOINT, json=dados)

    assert resposta.status_code == 422

    assert "INFORMACAO_CONFIDENCIAL" not in resposta.text

    erros = resposta.json()["detail"]

    assert isinstance(erros, list)
    assert erros

    for erro in erros:
        assert set(erro.keys()) == {"loc", "type", "msg"}



def test_endpoint_legado(client):

    resposta = client.post(
        "/predict", json=TRANSACAO_NORMAL
    )

    assert resposta.status_code == 200

    assert resposta.json() == {
        "suspeita": False,
        "probabilidade": 0
    }


def test_falha_endpoint_legado(client):

    with patch(
        "app.main.prever",
        side_effect=ValueError("Detalhe interno")
    ):
        resposta = client.post(
            "/predict", json=TRANSACAO_NORMAL
        )

    assert resposta.status_code == 500
    assert "Detalhe interno" not in resposta.text


def test_openapi_disponivel(client):

    resposta = client.get("/openapi.json")

    assert resposta.status_code == 200
    assert ENDPOINT in resposta.json()["paths"]


@pytest.mark.parametrize("erro", [
    FileNotFoundError("Artefato ausente"),
    ValueError("Features incompativeis"),
    RuntimeError("Falha de carregamento")
])
def test_falha_carregamento_modelo(erro):

    with patch(
        "app.main.carregar_modelo",
        side_effect=erro
    ):
        with TestClient(app) as cliente:

            health = cliente.get("/health")

            assert health.status_code == 503
            assert health.json()["status"] == "DOWN"

            for endpoint in [ENDPOINT, "/predict"]:

                resposta = cliente.post(
                    endpoint,
                    json=TRANSACAO_NORMAL
                )

                assert resposta.status_code == 503

                assert resposta.json() == {
                    "detail":
                    "Modelo de Machine Learning indisponivel."
                }

                assert str(erro) not in resposta.text