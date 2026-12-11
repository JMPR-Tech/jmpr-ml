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
│   ├── main.py
│   ├── api/routes/risk.py              # rotas /api/v1/analise-risco e /predict
│   ├── schemas/risk.py                 # validação de entrada e saída (Pydantic)
│   ├── schemas/errors.py               # formato padronizado dos erros
│   ├── services/prediction_service.py  # monta a resposta a partir da previsão
│   └── ml/
│       ├── model_loader.py             # carrega o modelo e as colunas
│       └── predictor.py                # pré-processamento e previsão
├── artifacts/
│   ├── modelo_fraude.joblib
│   └── colunas.joblib
├── docs/
│   └── contrato-java-python.md
├── tests/
├── requirements.txt
├── .gitignore
└── README.md
```

## Instalação e execução

### 1. Clonar o repositório

```bash
git clone https://github.com/JMPR-Tech/jmpr-ml.git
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

## Projeto

**Jumper Guard — Análise de risco de transações Pix com Machine Learning.**

---

## Endpoint de análise de risco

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
| idade_conta_destino_dias | inteiro ou null | Não         |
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

### Limitações

A pontuação representa uma estimativa de risco, não uma
confirmação de fraude.

O teste integrado com o Backend Java deverá complementar
a validação local da API Python.

## Testes automatizados

A API utiliza Pytest para validar o carregamento do modelo,
o processamento das transações, os contratos HTTP e o
tratamento seguro de erros.

### Organização dos testes

| Arquivo | Finalidade |
| --- | --- |
| `tests/test_model_loader.py` | Carregamento e integridade dos artefatos |
| `tests/test_predictor.py` | Pré-processamento e previsão |
| `tests/test_risk_api.py` | Endpoints, validações e contratos HTTP |
| `tests/test_risk_api_erros.py` | Cenários complementares de erros e recuperação |
| `tests/test_openapi_contract.py` | Contrato e documentação OpenAPI |

### Execução

Instale as dependências:

    python -m pip install -r requirements.txt

Execute a suíte completa:

    python -m pytest -v --tb=short

### Cenários cobertos

- Carregamento e compatibilidade do modelo.
- Preparação e normalização dos dados.
- Compatibilidade das features.
- Classificação de transações normais e suspeitas.
- Validação de campos obrigatórios e opcionais.
- Rejeição de tipos e valores inválidos.
- Rejeição de requisições com JSON malformado.
- Disponibilidade e indisponibilidade parcial do modelo.
- Falhas internas durante a previsão.
- Recuperação após falhas.
- Compatibilidade do endpoint legado.
- Estrutura e tipos das respostas.
- Disponibilidade da documentação OpenAPI.
- Proteção de informações internas nas respostas de erro.

### Códigos HTTP validados

| Código | Significado |
| --- | --- |
| 200 | Requisição processada com sucesso |
| 422 | Dados ausentes ou inválidos |
| 500 | Falha interna durante a previsão |
| 503 | Modelo indisponível |

Os testes de recuperação verificam o restabelecimento
da API sem exigir uma classificação específica do modelo.

As fixtures de escopo por função utilizadas nos testes
complementares garantem ciclos de vida independentes
da aplicação.

Os resultados de cada execução são registrados nos
respectivos Pull Requests.

A validação automatizada local não substitui a homologação
e os testes de segurança em produção.

## Integração com Java e Spring Boot

O Backend Java consome a API de Machine Learning
por meio do endpoint:

    POST /api/v1/analise-risco

O contrato completo está disponível em:

[Contrato de integração Java e Python](docs/contrato-java-python.md)

O documento apresenta os campos obrigatórios e
opcionais, tipos de dados, regras de validação,
exemplos de requisições e respostas, tratamento
de erros e instruções de execução.

### Configuração do serviço

A URL base do serviço é configurável pela variável
de ambiente ML_API_URL no Backend Java.

No Windows PowerShell:

    $env:ML_API_URL = "http://127.0.0.1:8000"
    $env:ML_CLASSIFICADOR = "real"

No Linux:

    export ML_API_URL=http://127.0.0.1:8000
    export ML_CLASSIFICADOR=real

Essas variáveis devem ser definidas no ambiente
em que o Backend Java será executado.

### Documentação automática

A especificação OpenAPI descreve os contratos
de entrada, saída e respostas de erro da API.

| Endpoint | Códigos HTTP documentados |
| --- | --- |
| GET /health | 200, 503 |
| POST /api/v1/analise-risco | 200, 422, 500, 503 |
| POST /predict | 200, 422, 500, 503 |

A documentação interativa está disponível em:

- Swagger: http://127.0.0.1:8000/docs
- OpenAPI: http://127.0.0.1:8000/openapi.json

### Responsabilidades da integração

A API fornece uma estimativa de risco da transação.

O Backend Java é responsável pelas regras de negócio,
pela contingência e pela decisão sobre a execução do Pix.

Falhas de comunicação não devem ser interpretadas
automaticamente como risco baixo.

A validação local não substitui a homologação
e os testes de segurança em produção.
