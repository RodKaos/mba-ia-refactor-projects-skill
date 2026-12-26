================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python
Framework:     Flask 3.1.1
Dependencies:  flask-cors
Domain:        E-commerce API (produtos, pedidos, usuários)
Architecture:  Monolítica — tudo em 4 arquivos, sem separação de camadas
Source files:  4 files analyzed
DB tables:     produtos, usuarios, pedidos, itens_pedido
================================

================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask
Files:   4 analyzed | ~780 lines of code

## Summary
CRITICAL: 5 | HIGH: 4 | MEDIUM: 4 | LOW: 3

## Findings

### [CRITICAL] God Class / God Module
File: models.py:1-315
Description: Arquivo único contém SQL, regra de negócio, validação de estoque, relatório e serialização para produtos, usuários e pedidos.
Impact: Impossível testar em isolamento; qualquer mudança afeta todos os domínios.
Recommendation: Separar em models e controllers por domínio (T-01).

### [CRITICAL] Hardcoded Credentials
File: app.py:7-8
Description: SECRET_KEY hardcoded como 'minha-chave-super-secreta-123' e DEBUG=True fixo no código.
Impact: Segredo versionado; configuração não muda por ambiente.
Recommendation: Extrair config para módulo lendo variáveis de ambiente (T-02).

### [CRITICAL] Sensitive Data Exposure
File: controllers.py:285-289
Description: GET /health devolve secret_key, debug e db_path na resposta.
Impact: Qualquer cliente obtém o segredo da aplicação.
Recommendation: Remover campos sensíveis do health e ler config de ambiente (T-02).

### [CRITICAL] SQL Injection
File: models.py:28
Description: Queries concatenam input em SQL (`"WHERE id = " + str(id)`), repetido em criar/atualizar/buscar produtos, usuários, login e pedidos (models.py:47-50, 57-61, 68, 91-92, 109-111, 127-129, 140, 148-166, 172, 188, 192, 206, 220, 224, 279-281, 289-298).
Impact: Leitura ou alteração não autorizada do banco.
Recommendation: Parametrizar todas as queries com placeholders (T-03).

### [CRITICAL] Arbitrary SQL Execution
File: app.py:59-78
Description: POST /admin/query executa SQL livre enviado pelo cliente, sem autenticação.
Impact: Destruição ou vazamento completo do banco.
Recommendation: Manter o path; não executar string SQL arbitrária do cliente (T-03).

### [HIGH] Plaintext Passwords Returned by API
File: models.py:72-103
Description: Senhas gravadas e devolvidas em texto puro em listagem e busca de usuários; seeds em database.py:76-78 também estão em texto puro.
Impact: Vazamento de credenciais.
Recommendation: Hash forte e omitir senha na serialização (T-04).

### [HIGH] Fat Controllers
File: controllers.py:24-62
Description: Controllers concentram validação longa, criação de pedido e efeitos de notificação (controllers.py:188-216, 237-252), além de SQL no health_check (controllers.py:264-290).
Impact: MVC violado; regra de negócio presa à camada HTTP.
Recommendation: Routes delegam; controllers orquestram; models persistem (T-05).

### [HIGH] Global Mutable State
File: database.py:4-10
Description: Conexão SQLite global mutável (`db_connection`) compartilhada por toda a aplicação, com check_same_thread=False.
Impact: Acoplamento forte, testes frágeis e risco em concorrência.
Recommendation: Encapsular conexão e injetar no composition root (T-06).

### [HIGH] Missing Authentication on Admin Endpoints
File: app.py:47-57
Description: POST /admin/reset-db apaga todas as tabelas sem autenticação.
Impact: Qualquer cliente zera o banco.
Recommendation: Preservar o path; restringir operação destrutiva e não expor SQL livre (T-03, AP-13).

### [MEDIUM] N+1 Queries
File: models.py:171-201
Description: Listagem de pedidos busca itens por pedido e nome do produto por item; o mesmo padrão se repete em models.py:203-233.
Impact: Latência cresce com o número de pedidos e itens.
Recommendation: JOIN único ou consulta agregada (T-08).

### [MEDIUM] Duplicated Error Handling
File: controllers.py:5-12
Description: Cada handler repete try/except genérico; não há middleware central de erro.
Impact: Respostas inconsistentes e manutenção cara.
Recommendation: Error handler centralizado (T-10).

### [MEDIUM] Missing Input Validation
File: controllers.py:111-126
Description: /produtos/busca converte preco_min/preco_max com float() sem tratamento; criar_usuario não valida formato de email (controllers.py:146-164).
Impact: Entrada inválida gera 500 ou dado inconsistente.
Recommendation: Validar na borda antes de chamar o model (T-09).

### [MEDIUM] Deprecated / Unsafe sqlite Access Pattern
File: models.py:1-5
Description: Camada de dados acoplada a sqlite3 procedural com SQL montado à mão, sem API parametrizada consistente; o equivalente moderno no próprio projeto já aparece no seed (`executemany` com `?` em database.py:70-72).
Impact: Superfície de injection e código difícil de evoluir.
Recommendation: Padronizar sqlite3 com queries parametrizadas em models (T-03, T-07).

### [LOW] Magic Numbers
File: models.py:256-262
Description: Faixas 10000/5000/1000 e taxas 0.1/0.05/0.02 soltas no relatório de vendas.
Impact: Regra de desconto difícil de ler e manter.
Recommendation: Extrair constantes nomeadas (T-12).

### [LOW] Dead Imports and Print Logging
File: models.py:2
Description: `sqlite3` importado e não usado; `os` não usado em database.py:2; fluxo e erros usam print (controllers.py:8, app.py:56).
Impact: Ruído de leitura.
Recommendation: Remover imports mortos e evitar print de fluxo (T-12).

### [LOW] Poor Naming
File: models.py:24
Description: Parâmetro `id` sombreia builtin; mensagem "Usuario ID é obrigatório" em controllers.py:198.
Impact: Legibilidade.
Recommendation: Renomear para `produto_id` e padronizar mensagens (T-12).

================================
Total: 16 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
