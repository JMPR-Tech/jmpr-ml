
from pathlib import Path
import unicodedata

import joblib
import pandas as pd


# Localiza a pasta do projeto e os arquivos do modelo
PASTA_PROJETO = Path(__file__).resolve().parents[2]
PASTA_ARTIFATOS = PASTA_PROJETO / "artifacts"

ARQUIVO_MODELO = PASTA_ARTIFATOS / "modelo_fraude.joblib"
ARQUIVO_COLUNAS = PASTA_ARTIFATOS / "colunas.joblib"


# Verifica se os arquivos necessários existem
if not ARQUIVO_MODELO.exists():
    raise FileNotFoundError(
        f"Modelo não encontrado: {ARQUIVO_MODELO}"
    )

if not ARQUIVO_COLUNAS.exists():
    raise FileNotFoundError(
        f"Colunas não encontradas: {ARQUIVO_COLUNAS}"
    )


# Carrega o modelo e as colunas uma única vez
try:
    modelo = joblib.load(ARQUIVO_MODELO)
    colunas = joblib.load(ARQUIVO_COLUNAS)

except Exception as erro:
    raise RuntimeError(
        "Falha ao carregar os arquivos do modelo."
    ) from erro


# Verifica a compatibilidade entre o modelo e as colunas
if hasattr(modelo, "feature_names_in_"):
    if list(modelo.feature_names_in_) != list(colunas):
        raise ValueError(
            "As colunas salvas não correspondem às features do modelo."
        )

elif modelo.n_features_in_ != len(colunas):
    raise ValueError(
        "A quantidade de colunas não corresponde ao modelo."
    )


# Campos que precisam ser padronizados
CAMPOS_CATEGORICOS = [
    "tipo_conta",
    "tipo_transacao",
    "modalidade",
    "categoria",
    "destino_novo"
]


def normalizar_texto(valor):

    # Mantém valores ausentes
    if valor is None:
        return None

    if not isinstance(valor, str):
        raise ValueError(
            "Os campos categóricos devem conter textos válidos."
        )

    # Remove acentos, espaços extras e converte para minúsculas
    texto = unicodedata.normalize("NFKD", valor)

    texto = "".join(
        caractere
        for caractere in texto
        if not unicodedata.combining(caractere)
    )

    return texto.strip().lower()


def preparar_transacao(transacao: dict):

    # Verifica se os dados recebidos são um dicionário
    if not isinstance(transacao, dict):
        raise ValueError(
            "Os dados da transação devem estar em formato de dicionário."
        )

    # Verifica se os campos obrigatórios estão presentes
    campos_obrigatorios = [
        "tipo_transacao",
        "categoria",
        "valor",
        "idade_conta_destino_dias"
    ]

    for campo in campos_obrigatorios:
        if campo not in transacao:
            raise ValueError(
                f"Campo obrigatório ausente: {campo}"
            )

    # Cria uma cópia para não alterar os dados originais
    transacao = transacao.copy()

    # Padroniza todos os campos categóricos
    for campo in CAMPOS_CATEGORICOS:
        if campo in transacao and transacao[campo] is not None:
            transacao[campo] = normalizar_texto(
                transacao[campo]
            )

    # Verifica se o tipo de transação é válido
    if not transacao["tipo_transacao"]:
        raise ValueError(
            "tipo_transacao deve conter um texto válido."
        )

    # Cria uma tabela com a transação recebida
    df = pd.DataFrame([transacao])

    # Preenche categorias ausentes
    df["categoria"] = df["categoria"].fillna("nao_informada")

    # Identifica valores redondos
    df["valor_redondo"] = (df["valor"] % 500 == 0).astype(int)

    # Preenche a idade da conta de destino
    df["idade_conta_destino_dias"] = (
        df["idade_conta_destino_dias"].fillna(-1).astype(float)
    )

    # Remove identificadores e data
    df = df.drop(
        columns=[
            "id_transacao",
            "data_hora",
            "conta_origem",
            "conta_destino"
        ],
        errors="ignore"
    )

    # Converte textos em números e alinha as colunas
    df = pd.get_dummies(df, dtype=int).reindex(
        columns=colunas,
        fill_value=0
    )

    return df


def prever(transacao: dict) -> dict:

    # Prepara os dados para o modelo
    X_nova = preparar_transacao(transacao)

    # Identifica a posição da classe de fraude
    classes = list(modelo.classes_)

    if 1 not in classes:
        raise ValueError(
            "O modelo não possui a classe 1 (fraude)."
        )

    indice_fraude = classes.index(1)

    # Calcula a probabilidade estimada de fraude
    prob = float(
        modelo.predict_proba(X_nova)[0, indice_fraude]
    )

    # Retorna o resultado da análise
    return {
        "suspeita": prob >= 0.5,
        "probabilidade": round(prob, 3)
    }
