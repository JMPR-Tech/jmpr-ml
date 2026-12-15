# Jumper Guard — API de Machine Learning

Serviço de análise de risco de transações Pix, desenvolvido em Python com FastAPI pela Equipe 7 do ElasTech. O modelo Random Forest estima o risco de fraude; o Backend Java/Spring Boot aplica as regras de negócio e decide sobre a execução da transferência. Este é um projeto acadêmico com dados simulados, não um sistema financeiro homologado para operações reais.

## Sumário

- [Origem dos dados](#origem-dos-dados)
- [Limpeza e preparação](#limpeza-e-preparação)
- [Variáveis do modelo](#variáveis-do-modelo)
- [Algoritmo e avaliação](#algoritmo-e-avaliação)
- [Limitações](#limitações)
- [Arquitetura](#arquitetura)
- [Instalação e execução](#instalação-e-execução)
- [Contrato da API](#contrato-da-api)
- [Integração com Java](#integração-com-java)
- [Testes](#testes)
- [Referências e equipe](#referências-e-equipe)

## Origem dos dados

O modelo foi desenvolvido no Projeto 3 — O detector de fraudes do Banco Elas, da Trilha de Dados e IA. A base `transacoes_equipe_04.csv` contém transações bancárias simuladas. O notebook registra o carregamento original do XLSX e sua exportação para CSV sem alteração dos dados.

| Indicador | Original | Após limpeza |
| --- | ---: | ---: |
| Registros | 1.300 | 1.281 |
| Colunas | 15 | 15 |
| Classe normal (0) | 1.248 | 1.229 |
| Classe fraude (1) | 52 | 52 |
| Proporção de fraudes | 4,00% | 4,06% |

A base é desbalanceada: classificar todas as transações como normais produziria aproximadamente 95,94% de acurácia na base limpa, mas recall de fraude igual a zero. Por isso, a avaliação priorizou recall e precisão da classe positiva.

## Limpeza e preparação

No notebook original, a função `limpar(df)` preserva a base de origem e reúne os tratamentos:

| Problema | Tratamento |
| --- | --- |
| 3 idades acima de 100 anos | Substituição pela mediana das idades válidas (41 anos) |
| 2 valores negativos | Exclusão dos registros |
| 9 valores de transação ausentes | Exclusão dos registros |
| 9 categorias ausentes | Preenchimento com `nao_informada` |
| Grafias inconsistentes de transferência | Padronização para `transferencia` |
| 8 duplicatas completas | Remoção, preservando a primeira ocorrência |
| 467 contas de destino ausentes após limpeza | Preservadas por corresponderem a depósitos e saques; idade do destino preenchida com `-1` |

Foram removidos 19 registros, preservando as 52 fraudes. A engenharia de atributos acrescentou `valor_redondo`, passando a base para 16 colunas. A variável-alvo `suspeita` foi separada de X; identificadores (`id_transacao`, `conta_origem`, `conta_destino`) e `data_hora` foram excluídos das características. As categorias foram convertidas com `pd.get_dummies`, resultando em 27 features numéricas, sem valores ausentes em X.

### Pré-processamento na API

A API não realiza novamente a limpeza histórica do dataset nem treina o modelo a cada requisição. O predictor normaliza textos (acentos, espaços e maiúsculas), preenche categoria ausente com `nao_informada`, calcula `valor_redondo` (múltiplo de 500), representa idade ausente por `-1` internamente, remove identificadores e alinha o one-hot encoding à ordem de `colunas.joblib`. A idade do destino é recebida como inteiro ou null e convertida internamente para float, conforme o treinamento. O schema rejeita idade negativa explícita e valor de transação não positivo.

## Variáveis do modelo

A API recebe dez campos; o modelo utiliza 27 características após transformação, na ordem preservada pelo artefato:

| Grupo | Features na ordem do treinamento | Quantidade |
| --- | --- | ---: |
| Numéricas | `idade_cliente`, `valor`, `saldo_antes`, `idade_conta_destino_dias`, `transacoes_24h` | 5 |
| Derivada | `valor_redondo` | 1 |
| Tipo de conta | `tipo_conta_corrente`, `tipo_conta_poupanca` | 2 |
| Tipo de transação | `tipo_transacao_deposito`, `tipo_transacao_saque`, `tipo_transacao_transferencia` | 3 |
| Modalidade | `modalidade_nao_se_aplica`, `modalidade_pix`, `modalidade_ted` | 3 |
| Categoria | `categoria_contas`, `categoria_deposito`, `categoria_educacao`, `categoria_familia`, `categoria_lazer`, `categoria_mercado`, `categoria_nao_informada`, `categoria_outros`, `categoria_salario`, `categoria_saude`, `categoria_transporte` | 11 |
| Novidade do destinatário | `destino_novo_nao`, `destino_novo_sim` | 2 |
| **Total** | | **27** |

A idade da conta de destino (37,10%) e o valor (15,98%) apresentaram as maiores importâncias individuais no atributo `feature_importances_` do artefato. Essas importâncias medem redução de impureza no modelo, não causalidade nem contribuição exata para cada previsão.

## Algoritmo e avaliação

O modelo oficial é `RandomForestClassifier`, um conjunto de árvores de decisão que agrega as estimativas das árvores. A escolha foi baseada na comparação experimental, não apenas na acurácia.

| Parâmetro do artefato | Valor |
| --- | --- |
| `n_estimators` | 100 |
| `random_state` | 42 |
| `criterion` | gini |
| `max_features` | sqrt |
| `max_depth` | None |
| `bootstrap` | True |
| `class_weight` | None |
| Classes | 0 (normal), 1 (fraude) |
| scikit-learn usado na API | 1.6.1 |

### Metodologia e métricas

A comparação inicial utilizou divisão estratificada de 70%/30%, com `random_state=42` (896 registros de treino, 385 de teste). O DummyClassifier obteve 95,84% de acurácia e zero recall de fraude; a árvore de decisão detectou 15 das 16 fraudes de teste. Em seguida, os algoritmos foram comparados por `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)`.

| Modelo | Precisão média (fraude) | Recall médio (fraude) |
| --- | ---: | ---: |
| **Random Forest original** | **98,18%** | **88,55%** |
| Árvore de decisão | 88,55% | 86,55% |
| Random Forest balanceada | 96,36% | 75,09% |
| Regressão logística | 89,33% | 40,55% |

Precisão é a proporção de alertas corretos entre os positivos previstos; recall é a proporção de fraudes identificadas entre as fraudes existentes. A equipe priorizou recall devido ao custo de fraudes não detectadas, sem desconsiderar falsos positivos. O Random Forest original apresentou o melhor resultado em ambas as métricas comparadas.

A avaliação de limiares 0,5, 0,3 e 0,1 no conjunto de teste de 385 transações não aumentou o número de fraudes detectadas ao reduzir o limiar (15 de 16 em todos os casos), mas aumentou os falsos positivos (3, 5 e 21). Por isso, manteve-se 0,5.

Após a seleção, o modelo oficial foi treinado com os 1.281 registros limpos e salvo via Joblib. As métricas acima pertencem à validação cruzada dos experimentos, não à avaliação independente do artefato final nem ao ambiente publicado.

### Artefatos e rastreabilidade

Os arquivos em `ml/` são idênticos aos do Projeto 3 no commit de referência `db5ea6ecfe555f64a02e8b1febb51cbe70967b2e`, conforme comparação SHA-256 local:

| Arquivo | SHA-256 |
| --- | --- |
| `modelo_fraude.joblib` | `deea234aa9627eec4cf2914ad94ec62c83fa7b8a92a5a22a2796021cd854fb23` |
| `colunas.joblib` | `a30cd7b4fa58df0bbc12ddbd040d302c82e7e2e89faf3408df2a700e605aaac5` |

Carregue somente artefatos Joblib de origem confiável. Não é necessário baixar o dataset ou retreinar para executar a API.

## Limitações

- Base pequena, simulada e desbalanceada (52 fraudes); resultados não podem ser generalizados para o sistema bancário real.
- A validação cruzada foi realizada na base preparada; não houve validação externa, temporal ou por grupos de contas documentada. O pré-processamento anterior à divisão e a seleção de modelos na mesma base podem produzir estimativas otimistas.
- O score é uma estimativa do modelo, não confirmação de fraude nem probabilidade calibrada comprovada. Risco baixo não garante ausência de fraude.
- Valores fora da distribuição de treinamento, dados incompletos, novos padrões de fraude e mudanças no comportamento podem reduzir o desempenho. A API aceita intervalos mais amplos que os observados na base.
- A idade do cliente é uma característica usada pelo modelo; avaliação de equidade entre grupos e impacto de decisões é necessária antes de qualquer uso real.
- A convenção operacional de contagem em 24h foi definida pela equipe; o dataset não explicita os mesmos critérios.
- A API não movimenta dinheiro. Timeout, contingência, Pausa Preventiva no fluxo completo e homologação no ambiente publicado devem ser validados pelo Backend e pela equipe.

## Arquitetura

```mermaid
flowchart TD
    A[Backend Java] -->|POST /api/v1/analise-risco| B[FastAPI / RiskRequest]
    B -->|Entrada inválida| E[HTTP 422]
    B -->|Entrada válida| C[Serviço de previsão]
    C -->|Modelo indisponível| F[HTTP 503]
    C --> D[Pré-processamento e 27 features]
    D --> G[Random Forest]
    D -->|Dados inválidos| E
    D -->|Falha interna| H[HTTP 500]
    G -->|Falha interna| H
    G --> I[Score e classificação]
    I -->|HTTP 200| J[Backend aplica regras de negócio]
```

O modelo e as colunas são carregados no lifespan da aplicação e armazenados em `app.state`. Se os artefatos estiverem ausentes ou incompatíveis, a aplicação permanece degradada. O loader verifica a compatibilidade das features. O endpoint `/health` informa a disponibilidade do modelo.

### Estrutura do repositório

```text
jmpr-ml/
├── app/
│   ├── api/routes/risk.py
│   ├── main.py
│   ├── ml/model_loader.py
│   ├── ml/predictor.py
│   ├── schemas/errors.py
│   ├── schemas/risk.py
│   └── services/prediction_service.py
├── ml/
│   ├── colunas.joblib
│   └── modelo_fraude.joblib
├── docs/contrato-java-python.md
├── tests/
│   ├── test_model_loader.py
│   ├── test_openapi_contract.py
│   ├── test_predictor.py
│   ├── test_risk_api.py
│   └── test_risk_api_erros.py
├── requirements.txt
├── .gitignore
└── README.md
```

Tecnologias: Python, FastAPI, Uvicorn, Pydantic, Pandas, NumPy, scikit-learn, Joblib e Pytest.

## Instalação e execução

Ambiente local validado: Python 3.11.4 e scikit-learn 1.6.1. Use o `requirements.txt` da branch escolhida como referência das dependências.

```bash
git clone https://github.com/JMPR-Tech/jmpr-ml.git
cd jmpr-ml
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Instale e execute:

```bash
python -m pip install -r requirements.txt
python -m pip check
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Para desenvolvimento, pode-se adicionar `--reload`. Acesse [Swagger](http://127.0.0.1:8000/docs), [OpenAPI](http://127.0.0.1:8000/openapi.json) ou [Health](http://127.0.0.1:8000/health). Se a porta estiver ocupada, escolha outra e ajuste a URL do Backend.

### Ambiente publicado

A API está publicada no Render:

| Recurso | URL |
| --- | --- |
| Swagger | https://jumperguard-ml.onrender.com/docs |
| Health | https://jumperguard-ml.onrender.com/health |

No plano gratuito, o serviço dorme sem uso e a primeira requisição pode levar cerca de 1 minuto. O endereço sem caminho responde 404; use `/health` ou `/docs` para conferir.

## Contrato da API

| Método | Endpoint | Finalidade | HTTP documentados |
| --- | --- | --- | --- |
| GET | `/health` | Disponibilidade do modelo | 200, 503 |
| POST | `/api/v1/analise-risco` | Análise oficial para o Backend | 200, 422, 500, 503 |
| POST | `/predict` | Compatibilidade legada | 200, 422, 500, 503 |
| GET | `/docs` | Swagger | |
| GET | `/openapi.json` | Especificação OpenAPI | |

### Entrada — JSON

`POST /api/v1/analise-risco` com `Content-Type: application/json`.

| Campo | Python / Java | Obrigatório | Validação |
| --- | --- | --- | --- |
| `idade_cliente` | int / Integer | Sim | Inteiro não negativo |
| `tipo_conta` | str / String | Sim | corrente, poupanca |
| `tipo_transacao` | str / String | Sim | deposito, saque, transferencia |
| `modalidade` | str / String | Sim | nao_se_aplica, pix, ted |
| `categoria` | str ou null / String | Não | Categoria reconhecida ou null |
| `valor` | float / BigDecimal | Sim | Finito e maior que zero |
| `saldo_antes` | float / BigDecimal | Sim | Finito |
| `destino_novo` | str / String | Sim | sim, nao |
| `idade_conta_destino_dias` | int ou null / Long | Não | 0 a 9223372036854775807 ou null |
| `transacoes_24h` | int / Integer | Sim | Inteiro não negativo |

Categorias: `contas`, `deposito`, `educacao`, `familia`, `lazer`, `mercado`, `nao_informada`, `outros`, `salario`, `saude`, `transporte`. Campos categóricos são normalizados antes da validação. Categoria e idade do destino podem ser omitidas. Para Pix, use `transferencia` e `pix`; a categoria pode ser null. A contagem de transações em 24h inclui as tentativas da conta de origem, independentemente do status, e a tentativa atual uma única vez, conforme convenção acordada; o cálculo cabe ao Backend.

Exemplo validado de risco baixo:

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

### Saída — JSON

HTTP 200 para o exemplo anterior:

```json
{
  "classificacao": "NORMAL",
  "nivel_risco": "BAIXO",
  "pontuacao_risco": 0.0,
  "modelo": "RandomForest"
}
```

Exemplo validado de resposta de risco alto (requisição completa no [contrato Java/Python](docs/contrato-java-python.md#exemplo-de-risco-alto)):

```json
{
  "classificacao": "SUSPEITA",
  "nivel_risco": "ALTO",
  "pontuacao_risco": 0.78,
  "modelo": "RandomForest"
}
```

| Campo | Significado |
| --- | --- |
| `classificacao` | NORMAL ou SUSPEITA |
| `nivel_risco` | BAIXO ou ALTO |
| `pontuacao_risco` | Número de 0 a 1, arredondado a três casas decimais |
| `modelo` | Identificador RandomForest, não versão numérica |

A classe positiva é identificada em `modelo.classes_`; o score vem de `predict_proba`. Probabilidade original inferior a 0,5 resulta em NORMAL/BAIXO; maior ou igual a 0,5 resulta em SUSPEITA/ALTO. A classificação ocorre **antes** do arredondamento. O valor 0,78 não representa certeza de fraude. O endpoint legado `/predict` retorna `suspeita` (booleano) e `probabilidade` (número), por exemplo `{"suspeita": false, "probabilidade": 0.0}`.

### Erros e disponibilidade

| HTTP | Significado |
| --- | --- |
| 200 | Requisição processada |
| 422 | Dados ausentes ou inválidos |
| 500 | Falha interna de previsão |
| 503 | Modelo indisponível |

O health retorna `{"status":"UP","service":"jumper-guard-ml"}` com 200, ou `{"status":"DOWN","service":"jumper-guard-ml"}` com 503. Erros de validação podem retornar `detail` como lista de objetos `loc`, `type`, `msg`, ou string para erros do predictor. Os tratamentos implementados não retornam detalhes internos das exceções.

## Integração com Java

O Backend utiliza `MlClient`, `MlRequestDTO`, `MlResponseDTO` e `ClassificadorRiscoMl`. Consulte o [contrato completo Java/Python](docs/contrato-java-python.md).

Por padrão, o Backend já usa o modelo real e chama a API publicada (`https://jumperguard-ml.onrender.com`). Para apontar para a API rodando na máquina, defina no ambiente de execução do **Backend Java**:

```powershell
$env:ML_API_URL = "http://127.0.0.1:8000"
$env:ML_CLASSIFICADOR = "real"
```

Linux/macOS:

```bash
export ML_API_URL=http://127.0.0.1:8000
export ML_CLASSIFICADOR=real
```

Informe apenas a URL base, sem o caminho do endpoint. Não inclua credenciais no repositório. O Java interpreta o nível de risco e decide o fluxo da transação. Falhas HTTP ou de comunicação são encapsuladas em `MlIntegracaoException` pelo cliente Java e não devem ser interpretadas automaticamente como risco baixo. Nesse caso, o Backend responde 503 na criação do Pix em vez de seguir sem análise. Para rodar o Backend sem a API de ML, use `ML_CLASSIFICADOR=mock` (classificador simulado).

## Testes

Com as dependências instaladas:

```bash
python -m pytest -v --tb=short
```

| Arquivo | Finalidade |
| --- | --- |
| `tests/test_model_loader.py` | Carregamento e integridade dos artefatos |
| `tests/test_predictor.py` | Pré-processamento e previsão |
| `tests/test_risk_api.py` | Endpoints, validações e contrato HTTP |
| `tests/test_risk_api_erros.py` | Erros e recuperação |
| `tests/test_openapi_contract.py` | Contrato OpenAPI |

A suíte cobre disponibilidade do modelo, entradas inválidas, normalização, campos opcionais, respostas, compatibilidade legada e tratamento de erros. A validação local da API-ML-06 registrou 83 testes Python, oito testes específicos de comunicação Java/Python e dois cenários completos de Pix fictício (confirmação com débito/crédito e cancelamento), sem falhas nas verificações realizadas. Risco alto foi validado no cliente Java; ambos os cenários completos de Pix receberam risco baixo. Esses resultados não equivalem à suíte completa do Backend nem à homologação em produção. Consulte o [PR #6](https://github.com/JMPR-Tech/jmpr-ml/pull/6). Resultados de novas execuções devem ser registrados nos respectivos PRs.

## Referências e equipe

Materiais originais do Projeto 3, no commit de referência:

- [Repositório SDF-ElasTech](https://github.com/raffashefc/SDF-ElasTech).
- [Notebook ProjetoFinal_Equipe7.ipynb](https://github.com/raffashefc/SDF-ElasTech/blob/db5ea6ecfe555f64a02e8b1febb51cbe70967b2e/ml/ProjetoFinal_Equipe7.ipynb).
- [Abrir notebook no Google Colab](https://colab.research.google.com/github/raffashefc/SDF-ElasTech/blob/db5ea6ecfe555f64a02e8b1febb51cbe70967b2e/ml/ProjetoFinal_Equipe7.ipynb).
- [Dataset transacoes_equipe_04.csv](https://github.com/raffashefc/SDF-ElasTech/blob/db5ea6ecfe555f64a02e8b1febb51cbe70967b2e/ml/transacoes_equipe_04.csv).
- [README original](https://github.com/raffashefc/SDF-ElasTech/blob/db5ea6ecfe555f64a02e8b1febb51cbe70967b2e/README.md).

O notebook contém limpeza, análise exploratória, engenharia de atributos, treinamento, avaliação e exportação. A abertura pode depender das permissões do repositório. Para reproduzir o estudo, execute o notebook no Colab com o CSV original; não substitua os artefatos da API sem revisão e nova validação.

| Integrante | Contribuição no Projeto 3 |
| --- | --- |
| Camila Morena | Limpeza dos dados |
| Maria Eduarda Paulino da Silva | Análise exploratória |
| Maria Douracy Freire Carneiro | Hipóteses e engenharia de atributos |
| Jamily Alves | Primeiro modelo e avaliação |
| Pâmela Raiane | Comparação e seleção de modelos |
| Rafaela Freitas | Treinamento final, exportação e função de previsão |

**Jumper Guard — Projeto Final ElasTech.**
