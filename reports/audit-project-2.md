================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      JavaScript
Framework:     Express 4.18.2
Dependencies:  sqlite3
Domain:        LMS API com checkout (users, courses, enrollments, payments)
Architecture:  Monolítica — God Class AppManager concentra banco, rotas e regra de negócio
Source files:  3 files analyzed
DB tables:     users, courses, enrollments, payments, audit_logs
================================

================================
ARCHITECTURE AUDIT REPORT
================================
Project: ecommerce-api-legacy
Stack:   JavaScript + Express
Files:   3 analyzed | ~180 lines of code

## Summary
CRITICAL: 3 | HIGH: 3 | MEDIUM: 4 | LOW: 3

## Findings

### [CRITICAL] God Class
File: src/AppManager.js:4-139
Description: AppManager abre SQLite, cria schema, faz seed, registra rotas e implementa checkout, relatório e exclusão.
Impact: Separação de responsabilidades inexistente; MVC impossível de testar por camada.
Recommendation: Extrair models, controllers e routes (T-01).

### [CRITICAL] Hardcoded Credentials and Card Logging
File: src/utils.js:1-7
Description: dbPass e paymentGatewayKey de produção estão no código; checkout registra cartão e chave do gateway em src/AppManager.js:45.
Impact: Vazamento de segredos e dados de pagamento.
Recommendation: Extrair config para ambiente e remover logs sensíveis (T-02, T-12).

### [CRITICAL] Reversible Password Hash
File: src/utils.js:17-23
Description: badCrypto concatena Base64 da senha e trunca em 10 caracteres; AppManager.js:68 usa senha default "123456".
Impact: Credenciais recuperáveis.
Recommendation: Substituir por scrypt/bcrypt com salt e nunca serializar senha (T-04).

### [HIGH] Global Mutable State
File: src/utils.js:9-15
Description: globalCache e totalRevenue são estado global mutável exportado para toda a aplicação.
Impact: Acoplamento e efeitos colaterais entre requests.
Recommendation: Encapsular cache no composition root (T-06).

### [HIGH] Fat Route Handlers
File: src/AppManager.js:28-78
Description: Checkout aninha criação de usuário, pagamento e matrícula dentro do handler HTTP; relatório financeiro também vive na rota (src/AppManager.js:80-128).
Impact: Controllers/routes gordos; regra de negócio presa ao HTTP.
Recommendation: Routes delegam a controllers; models persistem (T-05).

### [HIGH] Unauthenticated Admin Endpoints
File: src/AppManager.js:80
Description: GET /api/admin/financial-report e DELETE /api/users/:id (src/AppManager.js:131-136) não exigem autenticação.
Impact: Qualquer cliente lê faturamento e apaga usuários.
Recommendation: Preservar paths; organizar em controller e reduzir exposição (AP-13).

### [MEDIUM] N+1 Queries in Financial Report
File: src/AppManager.js:83-127
Description: Para cada curso busca matrículas; para cada matrícula busca usuário e pagamento em callbacks aninhados.
Impact: Latência cresce com cursos e alunos; risco de corrida nos contadores Pending.
Recommendation: JOIN/agregação única (T-08).

### [MEDIUM] Missing Checkout Validation
File: src/AppManager.js:29-35
Description: Não valida email, senha nem formato de cartão; pagamento é apenas cc.startsWith("4") (src/AppManager.js:46).
Impact: Entrada inválida entra no fluxo de matrícula.
Recommendation: Validar na borda mantendo status/body originais quando possível (T-09).

### [MEDIUM] Incomplete User Deletion
File: src/AppManager.js:131-136
Description: DELETE remove só users; enrollments e payments ficam órfãos.
Impact: Integridade do banco quebrada.
Recommendation: Exclusão em transação com cascade (T-11).

### [MEDIUM] Deprecated Callback-only sqlite3 Usage
File: src/AppManager.js:37-76
Description: Driver sqlite3 usado apenas com callbacks aninhados; equivalente moderno é API promisificada / async nos models.
Impact: Fluxo frágil e difícil de manter.
Recommendation: Encapsular sqlite3 em models com Promise (T-07).

### [LOW] Cryptic Variable Names
File: src/AppManager.js:29-33
Description: Variáveis u, e, p, cid, cc no checkout.
Impact: Legibilidade.
Recommendation: Renomear para username, email, password, courseId, cardNumber (T-12).

### [LOW] Magic Number in Pseudo-hash
File: src/utils.js:19
Description: Loop `10000` sem constante nomeada.
Impact: Intenção opaca.
Recommendation: Remover junto com badCrypto e usar KDF real (T-04, T-12).

### [LOW] Inconsistent HTTP Responses
File: src/AppManager.js:35
Description: Mistura res.send("Bad Request"), res.status(404).send(...) e res.json(...).
Impact: Contrato irregular.
Recommendation: Padronizar JSON sem quebrar bodies que clientes já usam (AP-18).

================================
Total: 13 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
