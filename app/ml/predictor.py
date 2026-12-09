
import unicodedata

import pandas as pd


# Exceção específica para erros de validação da transação
class ErroValidacaoTransacao(ValueError):
    pass


# Campos categóricos que precisam ser padronizados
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


def preparar_transacao(transacao: dict, colunas: list):

    # Verifica se os dados recebidos são um dicionário
    if not isinstance(transacao, dict):
        raise ErroValidacaoTransacao(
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
            raise ErroValidacaoTransacao(
                f"Campo obrigatório ausente: {campo}"
            )

    # Cria uma cópia para não alterar os dados originais
    transacao = transacao.copy()

    # Padroniza todos os campos categóricos
    for campo in CAMPOS_CATEGORICOS:
        if campo in transacao and transacao[campo] is not None:
            try:
                transacao[campo] = normalizar_texto(
                    transacao[campo]
                )
            except ValueError as erro:
                raise ErroValidacaoTransacao(
                    str(erro)
                ) from erro

    # Verifica se o tipo de transação é válido
    if not transacao["tipo_transacao"]:
        raise ErroValidacaoTransacao(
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


def prever(transacao: dict, modelo, colunas: list) -> dict:

    # Prepara os dados usando as colunas do modelo
    X_nova = preparar_transacao(transacao, colunas)

    # Identifica a posição da classe de fraude
    classes = list(modelo.classes_)

    if 1 not in classes:
        raise RuntimeError(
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
