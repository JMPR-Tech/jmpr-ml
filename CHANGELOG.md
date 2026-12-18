# Changelog

Todas as mudanças relevantes da API de ML do Jumper Guard ficam registradas aqui.
O projeto segue o [Versionamento Semântico](https://semver.org/lang/pt-BR/):
correção sobe o último número, funcionalidade nova sobe o do meio e mudança que quebra o contrato com o backend sobe o primeiro.

## [1.0.0] - 2026-12-18

Primeira versão publicada.

### Adicionado
- Carregamento do modelo de fraude (RandomForest).
- Endpoint de análise de risco do Pix, usado pelo backend.
- Endpoint de saúde (`/health`) e documentação OpenAPI.
- Validação da entrada e tratamento de erros da API.
- Contrato documentado entre o backend (Java) e a API (Python).
- Testes do carregamento, da predição e da API.

### Problemas conhecidos
- No plano gratuito do Render a API dorme sem uso; a primeira chamada depois disso pode passar do tempo limite do backend.
