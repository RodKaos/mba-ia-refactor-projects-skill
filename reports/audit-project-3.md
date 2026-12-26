================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python
Framework:     Flask 3.0.0
Dependencies:  flask-sqlalchemy, flask-cors, marshmallow, requests, python-dotenv
Domain:        Task Manager API (tasks, users, categories, reports)
Architecture:  Parcialmente organizada — models/, routes/, services/, utils/, mas rotas concentram regra de negócio
Source files:  15 files analyzed
DB tables:     users, tasks, categories
================================

================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api
Stack:   Python + Flask
Files:   15 analyzed | ~700 lines of code

## Summary
CRITICAL: 2 | HIGH: 3 | MEDIUM: 4 | LOW: 3

## Findings

### [CRITICAL] Hardcoded Credentials
File: app.py:13
Description: SECRET_KEY fixa como 'super-secret-key-123'; SMTP user/password no construtor de services/notification_service.py:7-10.
Impact: Credenciais versionadas e configuração imutável por ambiente.
Recommendation: Extrair config para módulo lendo variáveis de ambiente (T-02).

### [CRITICAL] Weak Password Hash and Password Leak
File: models/user.py:16-32
Description: set_password usa hashlib.md5; to_dict() inclui password; login devolve o hash e token falso em routes/user_routes.py:207-211.
Impact: Senhas quebráveis e material de autenticação exposto na API.
Recommendation: Hash forte com salt e omitir password na serialização (T-04).

### [HIGH] Fat Routes
File: routes/task_routes.py:11-299
Description: Blueprints validam, consultam o ORM, calculam overdue e montam relatórios; o mesmo padrão aparece em routes/user_routes.py:10-211 e routes/report_routes.py:12-220.
Impact: MVC incompleto; regra de negócio presa à camada HTTP.
Recommendation: Introduzir controllers; routes só delegam (T-05).

### [HIGH] Missing Dependency Injection
File: routes/task_routes.py:2-5
Description: Rotas importam db e models concretos; NotificationService não participa do fluxo HTTP.
Impact: Alto acoplamento; services e utils viram código paralelo.
Recommendation: Composition root injeta dependências; controllers usam models/services (T-06).

### [HIGH] Deprecated ORM and Datetime APIs
File: routes/user_routes.py:29
Description: Uso de Model.query.get() (user_routes.py:29, 94; task_routes.py:42, 67) e datetime.utcnow() (models/user.py:14, models/task.py:15-17, routes/task_routes.py:31).
Impact: APIs legadas no SQLAlchemy 2.x e no datetime.
Recommendation: db.session.get(Model, id) e datetime.now(timezone.utc) (T-07, AP-08).

### [MEDIUM] N+1 Queries
File: routes/task_routes.py:11-58
Description: Para cada task busca user e category; para cada user conta tasks; para cada category conta tasks (report_routes.py:157-164, user_routes.py:10-16).
Impact: Latência cresce com o volume de registros.
Recommendation: joinedload / selectinload (T-08).

### [MEDIUM] Duplicated Validation Helpers
File: utils/helpers.py:19-108
Description: process_task_data, validate_email e constantes existem, mas as rotas reimplementam as regras (task_routes.py:90-154, user_routes.py:61-72).
Impact: Correções divergentes.
Recommendation: Controllers passam a usar os helpers (T-09, AP-14).

### [MEDIUM] Bare Except
File: routes/task_routes.py:60-62
Description: except: captura qualquer erro e devolve 500 genérico; parse de data também usa bare except (task_routes.py:136-138, user_routes.py:130-132, report_routes.py:186-188).
Impact: Falhas silenciosas e diagnóstico difícil.
Recommendation: Error handler centralizado e exceções específicas (T-10).

### [MEDIUM] Missing Centralized Error Handling
File: app.py:1-35
Description: Não há middleware de erro; cada rota trata falha de forma diferente.
Impact: Respostas inconsistentes.
Recommendation: Registrar error handler no composition root (T-10).

### [LOW] Unused Imports
File: app.py:7
Description: os, sys, json importados sem uso; o mesmo ocorre em routes/task_routes.py:7, routes/user_routes.py:6 e utils/helpers.py:3-7.
Impact: Ruído de leitura.
Recommendation: Remover imports mortos (T-12).

### [LOW] Magic Numbers
File: routes/task_routes.py:113-114
Description: Limites 1/5/3/200/4 repetidos; type(tags) == list em vez de isinstance (task_routes.py:140).
Impact: Legibilidade.
Recommendation: Constantes nomeadas em helpers/config (T-12).

### [LOW] Duplicated Overdue Calculation
File: models/task.py:50-61
Description: A regra de atraso existe no model e é reescrita em task_routes.py:30-39, user_routes.py:171-182 e report_routes.py:33-44.
Impact: Duplicação de baixa severidade.
Recommendation: Usar Task.is_overdue() em todos os fluxos (T-12, AP-14).

================================
Total: 12 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
