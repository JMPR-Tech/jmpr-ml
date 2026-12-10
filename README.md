# Jumper Guard — API de Machine Learning

API desenvolvida em Python com FastAPI para análise de risco de transações Pix, utilizando um modelo de Machine Learning para identificar possíveis fraudes.

## Objetivo

Disponibilizar um serviço de previsão que recebe dados de uma transação Pix e retorna a classificação de suspeita de fraude, acompanhada da probabilidade calculada pelo modelo.

## Tecnologias utilizadas

- Python
- FastAPI
- Pandas
- Scikit-learn
- Joblib
- Pydantic
- Pytest
- Uvicorn

## Estrutura do projeto

```text
jmpr-ml/
├── app/
│   ├── __init__.py
│   ├── main.py
│   └── ml/
│       ├── __init__.py
│       ├── model_loader.py
│       └── predictor.py
├── artifacts/
│   ├── modelo_fraude.joblib
│   └── colunas.joblib
├── tests/
│   ├── test_model_loader.py
│   └── test_predictor.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Instalação e execução

### 1. Clonar o repositório

```bash
git clone <URL_DO_REPOSITORIO>
cd jmpr-ml
```

### 2. Criar ambiente virtual

```bash
python -m venv .venv
```

### 3. Ativar o ambiente virtual

Linux/macOS:

```bash
source .venv/bin/activate
```

Windows:

```bash
.venv\Scripts\activate
```

### 4. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 5. Executar a API

```bash
uvicorn app.main:app --reload
```

A API estará disponível em:

```text
http://127.0.0.1:8000
```

Documentação interativa (Swagger):

```text
http://127.0.0.1:8000/docs
```

## Endpoints

### GET /health

Verifica se a API está funcionando.

Resposta:

```json
{
  "status": "UP",
  "service": "jumper-guard-ml"
}
```

### POST /predict

Recebe os dados de uma transação Pix e retorna a análise de risco.

Exemplo de requisição:

```json
{
  "idade_cliente": 35,
  "tipo_conta": "corrente",
  "tipo_transacao": "transferencia",
  "modalidade": "pix",
  "categoria": "outros",
  "valor": 1000.0,
  "saldo_antes": 5000.0,
  "destino_novo": "sim",
  "idade_conta_destino_dias": 30,
  "transacoes_24h": 3
}
```

Exemplo de resposta:

```json
{
  "suspeita": true,
  "probabilidade": 0.57
}
```

_Os valores apresentados são ilustrativos._

## Validação e tratamento de erros

O endpoint `/predict` valida os dados recebidos e aceita apenas as categorias previstas pelo modelo.

- **HTTP 422 (Unprocessable Entity):** retornado quando os dados enviados apresentam erros de validação, como campos inválidos ou valores fora das categorias permitidas.
- **HTTP 500 (Internal Server Error):** utilizado para falhas internas durante o processamento da previsão.

A API utiliza a exceção personalizada `ErroValidacaoTransacao` para diferenciar erros de entrada de falhas internas do modelo.

## Testes automatizados

O projeto utiliza Pytest para validar o carregamento do modelo e o processamento das transações.

Para executar os testes:

```bash
python -m pytest -v
```

Os testes verificam:

- Ausência dos arquivos do modelo e das colunas.
- Falhas no carregamento dos arquivos.
- Incompatibilidade na quantidade e nos nomes das colunas.
- Normalização e preparação dos dados da transação.
- Rejeição de dados inválidos.
- Cálculo da probabilidade de fraude.
- Comportamento diante de modelos sem a classe de fraude.
- Propagação de falhas internas do modelo.
- Retorno HTTP 500 quando ocorre uma falha interna durante a previsão.

**Resultado da execução:** 11 testes aprovados.

## Projeto

**Jumper Guard — Análise de risco de transações Pix com Machine Learning.**

---

## API-ML-03 — Endpoint de análise de risco

### Objetivo

Disponibilizar a análise de risco de transações para integração
com o Backend Java do Jumper Guard, utilizando o modelo
Random Forest treinado no Projeto 3.

### Execução local

```bash
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

### Endpoints disponíveis

| Método | Endpoint              | Finalidade                           |
| ------ | --------------------- | ------------------------------------ |
| GET    | /health               | Verificar disponibilidade do modelo  |
| POST   | /api/v1/analise-risco | Análise de risco para o Backend Java |
| POST   | /predict              | Previsão no formato legado           |
| GET    | /docs                 | Documentação Swagger                 |
| GET    | /openapi.json         | Especificação OpenAPI                |

### Contrato de entrada

| Campo                    | Tipo            | Obrigatório |
| ------------------------ | --------------- | ----------- |
| idade_cliente            | inteiro         | Sim         |
| tipo_conta               | string          | Sim         |
| tipo_transacao           | string          | Sim         |
| modalidade               | string          | Sim         |
| categoria                | string ou null  | Não         |
| valor                    | decimal         | Sim         |
| saldo_antes              | decimal         | Sim         |
| destino_novo             | string          | Sim         |
| idade_conta_destino_dias | decimal ou null | Não         |
| transacoes_24h           | inteiro         | Sim         |

### Exemplo de requisição

POST /api/v1/analise-risco

```json
{
  "idade_cliente": 30,
  "tipo_conta": "corrente",
  "tipo_transacao": "transferencia",
  "modalidade": "pix",
  "categoria": null,
  "valor": 150.0,
  "saldo_antes": 3500.0,
  "destino_novo": "nao",
  "idade_conta_destino_dias": 365,
  "transacoes_24h": 2
}
```

### Exemplo de resposta — risco baixo

```json
{
  "classificacao": "NORMAL",
  "nivel_risco": "BAIXO",
  "pontuacao_risco": 0.0,
  "modelo": "RandomForest"
}
```

### Exemplo de resposta — risco alto

```json
{
  "classificacao": "SUSPEITA",
  "nivel_risco": "ALTO",
  "pontuacao_risco": 0.78,
  "modelo": "RandomForest"
}
```

### Regra de classificação

- Probabilidade original inferior a 0,5: NORMAL / BAIXO.
- Probabilidade original maior ou igual a 0,5: SUSPEITA / ALTO.
- A pontuação retornada está entre 0 e 1.
- A classificação é realizada antes do arredondamento da pontuação.
- A decisão sobre a execução da transação pertence ao Backend Java.

### Regras de integração

Para transferências Pix:

- tipo_transacao: transferencia.
- modalidade: pix.
- categoria: pode ser null.
- tipo_conta: corrente ou poupanca.
- destino_novo: sim ou nao.

O campo transacoes_24h segue a convenção acordada para
a integração: contabilizar as tentativas da conta de origem
nas últimas 24 horas corridas, independentemente do status,
incluindo a transação atual e sem duplicidades.

Essa convenção operacional foi definida pela equipe, pois
o dataset original não explicita esses critérios de contagem.

O cálculo é de responsabilidade do Backend Java.

### Tratamento de erros

| HTTP | Significado                        |
| ---- | ---------------------------------- |
| 200  | Solicitação processada com sucesso |
| 422  | Dados de entrada inválidos         |
| 500  | Falha interna durante a previsão   |
| 503  | Modelo indisponível                |

Detalhes internos das exceções não são retornados ao consumidor
nos tratamentos implementados.

### Carregamento do modelo

O modelo e as colunas são carregados durante o lifespan da API
e armazenados em app.state.

Se os artefatos estiverem ausentes ou incompatíveis, a API
permanece em estado degradado, retornando HTTP 503 nas
consultas de disponibilidade e previsão.

Os artefatos originais e as 27 features foram preservados.

### Compatibilidade com o endpoint legado

O endpoint POST /predict continua retornando:

```json
{
  "suspeita": false,
  "probabilidade": 0.0
}
```

O Backend Java deve consumir o endpoint:

POST /api/v1/analise-risco

### Testes automatizados

Execute:

```bash
python -m pytest -v
```

Resultado da validação local em 09/12/2026:

- 51 testes aprovados.
- Nenhuma falha.
- 1 aviso de descontinuação de dependência.
- 27 features validadas.

Os testes contemplam o carregamento do modelo, pré-processamento,
classificação de risco, validação de entrada, normalização,
tratamento de falhas, compatibilidade do endpoint legado
e proteção de informações internas nas respostas testadas.

### Limitações

A pontuação representa uma estimativa de risco, não uma
confirmação de fraude.

O teste integrado com o Backend Java deverá complementar
a validação local da API Python.

## API-ML-06 - Documentacao e Integracao com Java

### Contrato oficial

A documentacao completa da integracao esta disponivel em:

[Contrato Java e Python](docs/contrato-java-python.md)

O documento apresenta:

- Finalidade da API.
- Endpoints disponiveis.
- Campos obrigatorios e opcionais.
- Tipos de dados Python e Java.
- Regras de validacao.
- Exemplos de requisicoes e respostas.
- Codigos HTTP e tratamento de erros.
- Configuracao da URL do servico.
- Instalacao e execucao local.
- Limitacoes e responsabilidades das aplicacoes.

### Configuracao da integracao

O Backend Java utiliza a propriedade ml.api.url,
configuravel pela variavel de ambiente ML_API_URL.

Exemplo para PowerShell:

    $env:ML_API_URL = "http://127.0.0.1:8000"
    $env:ML_CLASSIFICADOR = "real"

Exemplo para Linux:

    export ML_API_URL=http://127.0.0.1:8000
    export ML_CLASSIFICADOR=real

A configuracao deve ser aplicada no ambiente
em que o Backend Java sera executado.

### Documentacao automatica

Swagger:

    http://127.0.0.1:8000/docs

OpenAPI:

    http://127.0.0.1:8000/openapi.json

Codigos HTTP documentados:

| Endpoint | Codigos HTTP |
| --- | --- |
| GET /health | 200, 503 |
| POST /api/v1/analise-risco | 200, 422, 500, 503 |
| POST /predict | 200, 422, 500, 503 |

### Evidencias de validacao local

- Health Check: HTTP 200.
- Swagger: HTTP 200.
- OpenAPI: disponivel.
- Transacao normal: NORMAL / BAIXO / 0.0.
- Transacao suspeita: SUSPEITA / ALTO / 0.78.
- Campo obrigatorio ausente: HTTP 422.
- Contrato validado utilizando FastAPI TestClient.
- Codigo de saida da validacao: 0.

### Responsabilidades

O Machine Learning fornece a estimativa de risco.

O Backend Java permanece responsavel pelas
regras de negocio e pela decisao sobre o Pix.

A validacao local nao substitui a homologacao
e os testes de seguranca em producao.
