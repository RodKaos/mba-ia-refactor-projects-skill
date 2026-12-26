# Criação de Skills — Refatoração Arquitetural Automatizada

Ao longo do curso você aprendeu o que são Skills e como elas permitem que um agente de IA atue como um especialista em tarefas específicas. Agora imagine o seguinte cenário: você herdou 3 projetos legados com problemas de arquitetura, segurança e qualidade de código. Revisar e corrigir tudo manualmente levaria dias.

Neste desafio, você vai criar uma Skill que automatiza esse processo — analisando, auditando e refatorando qualquer projeto para o padrão MVC, independente da tecnologia.

## Objetivo

Você deve entregar uma Skill capaz de:

- Analisar uma codebase detectando linguagem, framework e arquitetura atual
- Identificar anti-patterns e code smells, classificando por severidade com arquivo e linha exatos
- Gerar um relatório de auditoria estruturado com todos os achados
- Refatorar o projeto para o padrão MVC (Model-View-Controller), eliminando os problemas encontrados
- Validar o resultado garantindo que a aplicação continua funcionando após as mudanças

A skill deve ser agnóstica de tecnologia, funcionando com diferentes linguagens e frameworks.

## Contexto

### Definição de Severidades

Para padronizar a sua auditoria e os relatórios gerados pela IA, utilize a seguinte escala de classificação baseada em problemas de MVC e SOLID:

- **CRITICAL:** Falhas graves de arquitetura ou segurança que impedem o funcionamento correto, expõem dados sensíveis (ex: credenciais hardcoded, SQL Injection) ou violam completamente a separação de responsabilidades (ex: "God Class" contendo banco de dados, lógicas complexas e roteamento no mesmo arquivo).
- **HIGH:** Fortes violações do padrão MVC ou princípios SOLID que dificultam muito a manutenção e testes (ex: lógicas de negócio pesadas presas dentro de Controllers, forte acoplamento sem Injeção de Dependência, ou uso de estado global mutável em toda a aplicação).
- **MEDIUM:** Problemas de padronização, duplicação de código ou gargalos de performance moderada (ex: Queries N+1 no banco de dados, uso inadequado de middlewares, validações ausentes nas rotas).
- **LOW:** Melhorias de legibilidade, nomenclatura de variáveis ruins, ou "magic numbers" soltos pelo código.

### Exemplo de Uso no CLI

```bash
# Executar a skill no projeto com problemas
cd code-smells-project
claude "/refactor-arch"
```

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python
Framework:      Flask 3.1.1
Dependencies:  flask-cors
Domain:        E-commerce API (produtos, pedidos, usuários)
Architecture:  Monolítica — tudo em 4 arquivos, sem separação de camadas
Source files:  4 files analyzed
DB tables:     produtos, usuarios, pedidos, itens_pedido
================================
```

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask
Files:   4 analyzed | ~800 lines of code

## Summary
CRITICAL: 4 | HIGH: 5 | MEDIUM: 2 | LOW: 3

## Findings

### [CRITICAL] God Class / God Method
File: models.py:1-350
Description: Arquivo único contém toda lógica de negócio, queries SQL, validação e formatação para 4 domínios diferentes.
Impact: Impossível testar em isolamento, qualquer mudança afeta tudo.
Recommendation: Separar em models e controllers por domínio.

### [CRITICAL] Hardcoded Credentials
File: app.py:8
Description: SECRET_KEY hardcoded como 'minha-chave-super-secreta-123'
...

================================
Total: 14 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
> y
```

```
[... refatoração executada ...]

================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
src/
├── config/settings.py
├── models/
│   ├── produto_model.py
│   └── usuario_model.py
├── views/
│   └── routes.py
├── controllers/
│   ├── produto_controller.py
│   └── pedido_controller.py
├── middlewares/error_handler.py
└── app.py (composition root)

## Validation
  ✓ Application boots without errors
  ✓ All endpoints respond correctly
  ✓ Zero anti-patterns remaining
================================
```

## Tecnologias obrigatórias

- **Ferramenta:** uma das três opções abaixo (não são aceitas outras ferramentas):
  - Claude Code
  - Gemini CLI
  - OpenAI Codex
- **Recurso:** Custom Skills (ou o equivalente na ferramenta escolhida)
- **Formato dos arquivos de referência:** Markdown
- **Projetos-alvo:** Python/Flask (2 projetos) e Node.js/Express (1 projeto) (fornecidos no repositório base)

> **Nota sobre a ferramenta:** Os exemplos deste documento usam o Claude Code (`.claude/skills/`) como referência, pois é a ferramenta utilizada no curso. Se você optar por Gemini CLI ou Codex, adapte o nome da pasta e o comando de invocação conforme a convenção dela — o conceito de skill e a estrutura interna (SKILL.md + arquivos de referência) permanecem os mesmos.

## Requisitos

### 1. Análise Manual dos Projetos

Antes de criar a skill, você deve entender os problemas que ela vai resolver.

**Tarefas:**

- Analisar o projeto `code-smells-project/` (Python/Flask — API de E-commerce)
- Analisar o projeto `ecommerce-api-legacy/` (Node.js/Express — LMS API com fluxo de checkout)
- Analisar o projeto `task-manager-api/` (Python/Flask — API de Task Manager)

Para cada projeto, identificar e documentar no mínimo 5 problemas, incluindo pelo menos:

- 1 de severidade CRITICAL ou HIGH
- 2 de severidade MEDIUM
- 2 de severidade LOW

Documentar os achados na seção "Análise Manual" do seu `README.md`

> **Dica:** Não precisa encontrar todos os problemas — foque nos que têm maior impacto arquitetural. Use os projetos como insumo para entender quais padrões sua skill precisa detectar.

> **Por que 3 projetos?** Dois são Python/Flask (com níveis de organização diferentes) e um é Node.js/Express. Sua skill precisa funcionar nos 3 para provar que é verdadeiramente agnóstica de tecnologia — lidando tanto com código completamente desestruturado quanto com projetos que já possuem alguma separação de camadas.

### 2. Criação da Skill

Agora que você conhece os problemas, crie uma skill que os detecte, gere um relatório de auditoria e corrija automaticamente.

**Tarefas:**

Criar a skill dentro do projeto `code-smells-project/` e implementar o SKILL.md com 3 fases sequenciais:

- **Fase 1 — Análise:** Detectar stack, mapear arquitetura atual, imprimir resumo
- **Fase 2 — Auditoria:** Cruzar código contra catálogo de anti-patterns, gerar relatório, pedir confirmação
- **Fase 3 — Refatoração:** Reestruturar para o padrão MVC, validar que funciona

Criar arquivos de referência em Markdown que forneçam à skill o conhecimento necessário para executar as 3 fases. Os arquivos devem cobrir **obrigatoriamente** as seguintes áreas de conhecimento:

| Área de conhecimento | O que deve conter |
|---|---|
| Análise de projeto | Heurísticas para detecção de linguagem, framework, banco de dados e mapeamento de arquitetura |
| Catálogo de anti-patterns | Anti-patterns com sinais de detecção e classificação de severidade |
| Template de relatório | Formato padronizado do relatório de auditoria (Fase 2) |
| Guidelines de arquitetura | Regras do padrão MVC alvo (camadas Models, Views/Routes e Controllers, responsabilidades de cada uma) |
| Playbook de refatoração | Padrões concretos de transformação para cada anti-pattern (com exemplos de código) |

> **Nota:** Você tem liberdade para organizar os arquivos de referência como preferir — pode usar os nomes e a quantidade de arquivos que fizer sentido para sua skill. O importante é que todas as 5 áreas de conhecimento estejam cobertas. O nome da skill (`refactor-arch`) e o arquivo `SKILL.md` são obrigatórios e não devem ser alterados. O path da skill segue a convenção da ferramenta escolhida (no Claude Code, por exemplo, é `.claude/skills/refactor-arch/`).

**Requisitos da skill:**

- Deve ser agnóstica de tecnologia — deve funcionar corretamente nos 3 projetos fornecidos, independente da stack ou nível de organização
- O catálogo de anti-patterns deve conter no mínimo 8 anti-patterns com severidade distribuída (CRITICAL, HIGH, MEDIUM, LOW)
- O catálogo deve incluir detecção de APIs deprecated — identificar uso de APIs obsoletas e recomendar o equivalente moderno
- O playbook deve ter no mínimo 8 padrões de transformação com exemplos de código antes/depois
- A Fase 2 deve pausar e pedir confirmação antes de modificar qualquer arquivo
- A Fase 3 deve validar o resultado (boot da aplicação + endpoints funcionando)

### 3. Execução da Skill

Execute sua skill nos 3 projetos e valide que ela funciona em todas as stacks.

#### Projeto 1 — code-smells-project (Python/Flask)

Invocar a skill no Claude Code:

```bash
claude "/refactor-arch"
```

> **Nota:** O comando acima é o exemplo com Claude Code. Se você estiver usando Gemini CLI ou Codex, utilize o comando equivalente para invocar uma skill na sua ferramenta.

- Verificar que a Fase 1 detecta corretamente a stack e imprime o resumo
- Verificar que a Fase 2 encontra no mínimo 5 dos problemas documentados na sua análise manual
- Confirmar a execução da Fase 3
- Verificar que a Fase 3:
  - Cria a estrutura de diretórios baseada em MVC
  - A aplicação inicia sem erros
  - Os endpoints originais continuam respondendo
- Salvar o relatório de auditoria (output da Fase 2) em `reports/audit-project-1.md`
- Commitar o código refatorado do projeto no repositório

#### Projeto 2 — ecommerce-api-legacy (Node.js/Express)

Prove que sua skill é reutilizável em outro projeto de backend, mas com stack diferente.

- Copiar a pasta `.claude/skills/refactor-arch/` para dentro de `ecommerce-api-legacy/`
- Invocar a skill:

```bash
cd ../ecommerce-api-legacy
claude "/refactor-arch"
```

- Verificar que as 3 fases executam corretamente neste projeto
- Salvar o relatório em `reports/audit-project-2.md`
- Commitar o código refatorado do projeto no repositório

#### Projeto 3 — task-manager-api (Python/Flask)

Agora o teste com um projeto Python/Flask que já possui alguma organização de camadas (models, routes, services, utils).

- Copiar a pasta `.claude/skills/refactor-arch/` para dentro de `task-manager-api/`
- Invocar a skill:

```bash
cd ../task-manager-api
claude "/refactor-arch"
```

- Verificar que:
  - A Fase 1 detecta corretamente Python/Flask como stack e identifica o domínio de Task Manager
  - A Fase 2 identifica problemas mesmo em um projeto parcialmente organizado
  - A Fase 3 melhora a estrutura sem quebrar a aplicação (todos os endpoints devem continuar respondendo)
- Salvar o relatório em `reports/audit-project-3.md`
- Commitar o código refatorado do projeto no repositório

> **Nota:** Este projeto já possui alguma separação de camadas, mas isso não significa que a arquitetura está adequada. A skill deve identificar tanto problemas de código (segurança, performance, qualidade) quanto oportunidades de melhoria arquitetural. Se houver mudanças estruturais necessárias, a skill deve propô-las e executá-las.

#### Validação

Para cada projeto refatorado, valide o seguinte checklist:

```markdown
## Checklist de Validação

### Fase 1 — Análise
- [ ] Linguagem detectada corretamente
- [ ] Framework detectado corretamente
- [ ] Domínio da aplicação descrito corretamente
- [ ] Número de arquivos analisados condiz com a realidade

### Fase 2 — Auditoria
- [ ] Relatório segue o template definido nos arquivos de referência
- [ ] Cada finding tem arquivo e linhas exatos
- [ ] Findings ordenados por severidade (CRITICAL → LOW)
- [ ] Mínimo de 5 findings identificados
- [ ] Detecção de APIs deprecated incluída (se aplicável)
- [ ] Skill pausa e pede confirmação antes da Fase 3

### Fase 3 — Refatoração
- [ ] Estrutura de diretórios segue padrão MVC
- [ ] Configuração extraída para módulo de config (sem hardcoded)
- [ ] Models criados para abstrair dados
- [ ] Views/Routes separadas para visualização ou roteamento
- [ ] Controllers concentram o fluxo da aplicação
- [ ] Error handling centralizado
- [ ] Entry point claro
- [ ] Aplicação inicia sem erros
- [ ] Endpoints originais respondem corretamente
```

> **Dica:** Se a skill não detectou problemas suficientes ou a refatoração falhou, ajuste os arquivos de referência e execute novamente. É normal precisar de 2-4 iterações.

## Entregável

Repositório público no GitHub (fork do repositório base) contendo:

- Skill completa em `.claude/skills/refactor-arch/` (dentro dos 3 projetos)
- Código refatorado dos 3 projetos (resultado da execução da Fase 3, commitado no repositório)
- Relatórios de auditoria em `reports/` (3 arquivos)
- `README.md` atualizado

### Estrutura do repositório

Faça um fork do repositório base contendo os três projetos com code smells.

> **Nota:** A estrutura abaixo usa Claude Code como exemplo (`.claude/skills/`). Se estiver usando outra ferramenta, adapte os caminhos conforme a convenção dela.

```
desafio-skills/
├── README.md                              # Sua documentação
│
├── code-smells-project/                   # Projeto 1 — Python/Flask (API de E-commerce)
│   ├── .claude/
│   │   └── skills/
│   │       └── refactor-arch/             # ← SUA SKILL AQUI
│   │           ├── SKILL.md
│   │           └── (arquivos de referência)
│   ├── app.py
│   ├── controllers.py
│   ├── models.py
│   ├── database.py
│   └── requirements.txt
│
├── ecommerce-api-legacy/                  # Projeto 2 — Node.js/Express (LMS API com checkout)
│   ├── .claude/
│   │   └── skills/
│   │       └── refactor-arch/             # ← CÓPIA DA SKILL
│   │           └── ...
│   ├── src/
│   │   ├── app.js
│   │   ├── AppManager.js
│   │   └── utils.js
│   ├── api.http
│   └── package.json
│
├── task-manager-api/                      # Projeto 3 — Python/Flask (API de Task Manager)
│   ├── .claude/
│   │   └── skills/
│   │       └── refactor-arch/             # ← CÓPIA DA SKILL
│   │           └── ...
│   ├── app.py
│   ├── database.py
│   ├── seed.py
│   ├── requirements.txt
│   ├── models/
│   ├── routes/
│   ├── services/
│   └── utils/
│
└── reports/                               # Relatórios gerados
    ├── audit-project-1.md                 # Saída da Fase 2 no projeto 1
    ├── audit-project-2.md                 # Saída da Fase 2 no projeto 2
    └── audit-project-3.md                 # Saída da Fase 2 no projeto 3
```

**O que você vai criar:**

- `.claude/skills/refactor-arch/` — A skill completa (SKILL.md + arquivos de referência)
- Código refatorado dos 3 projetos — resultado da execução da Fase 3, commitado no repositório
- `reports/audit-project-{1,2,3}.md` — Relatório de auditoria de cada projeto
- `README.md` — Documentação do seu processo

**O que já vem pronto:**

- `code-smells-project/` — API de E-commerce Python/Flask com code smells intencionais
- `ecommerce-api-legacy/` — LMS API Node.js/Express (com fluxo de checkout) e problemas de implementação
- `task-manager-api/` — API de Task Manager Python/Flask com organização parcial e problemas de segurança/qualidade

> **Dica:** Cada projeto contém problemas intencionais de diferentes severidades (CRITICAL, HIGH, MEDIUM, LOW), incluindo falhas de segurança, violações arquiteturais e problemas de qualidade de código. Parte do desafio é identificá-los por conta própria através da análise manual do código.

### README.md deve conter

**A) Seção "Análise Manual":**

- Lista dos problemas identificados manualmente em cada projeto
- Classificação por severidade
- Justificativa de por que cada problema é relevante

**B) Seção "Construção da Skill":**

- Decisões de design: como estruturou o SKILL.md e os arquivos de referência
- Quais anti-patterns incluiu no catálogo e por quê
- Como garantiu que a skill é agnóstica de tecnologia
- Desafios encontrados e como resolveu

**C) Seção "Resultados":**

- Resumo dos relatórios de auditoria dos 3 projetos (quantos findings por severidade em cada)
- Comparação antes/depois da estrutura de cada projeto
- Checklist de validação preenchido para cada projeto
- Screenshots ou logs mostrando as aplicações rodando após refatoração
- Observações sobre como a skill se comportou em stacks diferentes

**D) Seção "Como Executar":**

- Pré-requisitos (a ferramenta escolhida — Claude Code, Gemini CLI ou Codex — instalada e configurada)
- Comandos para executar a skill em cada projeto
- Como validar que a refatoração funcionou

### Ordem de execução sugerida

**1. Analisar os projetos manualmente**

Leia o código dos três projetos e documente os problemas encontrados.

**2. Criar a skill**

Escreva o SKILL.md e os arquivos de referência.

**3. Executar nos 3 projetos**

```bash
# Projeto 1
cd code-smells-project
claude "/refactor-arch"

# Projeto 2
cd ../ecommerce-api-legacy
claude "/refactor-arch"

# Projeto 3
cd ../task-manager-api
claude "/refactor-arch"
```

Salve a saída da Fase 2 de cada projeto em `reports/audit-project-{1,2,3}.md`.

**4. Iterar**

Se a skill não detectou problemas suficientes ou a refatoração falhou, ajuste os arquivos de referência e execute novamente. É normal precisar de 2-4 iterações.

## Critérios de Aceite

A skill deve atingir os seguintes mínimos em **todos os 3 projetos**:

| Critério | Requisito |
|---|---|
| Fase 1 detecta stack corretamente | OBRIGATÓRIO (3/3 projetos) |
| Fase 2 encontra >= 5 findings | OBRIGATÓRIO (3/3 projetos) |
| Fase 2 inclui pelo menos 1 CRITICAL ou HIGH | OBRIGATÓRIO (3/3 projetos) |
| Fase 3 aplicação funciona após refatoração | OBRIGATÓRIO (3/3 projetos) |

**IMPORTANTE:** Todos os critérios devem ser atingidos nos 3 projetos, não apenas em um!

> **Sobre o projeto 3 (task-manager-api):** Este projeto já possui alguma organização. "aplicação funciona" significa que a API inicia sem erros e todos os endpoints continuam respondendo corretamente.

## Referências

- [Claude Code: Skills](https://docs.anthropic.com/en/docs/claude-code/skills) — Documentação oficial sobre como criar e estruturar Skills
- [Claude Code: Overview](https://docs.anthropic.com/en/docs/claude-code/overview) — Visão geral do Claude Code e suas capacidades
- [The Complete Guide to Building Skills for Claude (PDF)](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf) — Guia completo da Anthropic sobre construção de Skills
- [Equipping Agents for the Real World with Agent Skills](https://claude.com/blog/equipping-agents-for-the-real-world-with-agent-skills) — Blog oficial da Anthropic sobre Agent Skills

---

## Dicas Finais

- **Comece pela análise manual** — entender os problemas profundamente é essencial para criar uma skill que os detecte.
- **O SKILL.md é um prompt** — ele instrui o agente sobre o que fazer, enquanto os arquivos de referência fornecem o conhecimento de domínio.
- **Seja específico nos sinais de detecção** — "código ruim" não ajuda; "query SQL dentro de loop for" é acionável.
- **Teste incrementalmente** — não tente criar a skill perfeita de primeira.
- **A skill deve ser copiável** — se ela só funciona em um projeto específico, está acoplada demais. Teste nos 3 projetos para validar.
- **Projetos diferentes exigem adaptação** — a Fase 3 de um projeto já parcialmente organizado não vai ter as mesmas transformações de um monolito. Sua skill deve se adaptar ao contexto.
- **Pedir confirmação na Fase 2 é obrigatório** — o humano deve revisar o relatório antes de qualquer modificação.
- **Consulte as referências do curso** — revise a documentação oficial da ferramenta escolhida e os materiais das aulas para relembrar a estrutura e anatomia de uma skill.

---

## A) Análise Manual

Análise feita antes da criação da skill `refactor-arch`. Os findings abaixo usam a escala CRITICAL / HIGH / MEDIUM / LOW do enunciado.

### Projeto 1 — `code-smells-project` (Python/Flask — API de E-commerce)

Arquitetura atual: monólito em 4 arquivos (`app.py`, `controllers.py`, `models.py`, `database.py`), sem camadas MVC reais. `models.py` concentra SQL, regra de negócio e formatação de 4 domínios.

#### [CRITICAL] SQL Injection por concatenação de SQL
- Projeto: `code-smells-project`
- Arquivo: `models.py:28`, `models.py:47-50`, `models.py:57-61`, `models.py:68`, `models.py:91-92`, `models.py:109-111`, `models.py:127-129`, `models.py:140`, `models.py:148-166`, `models.py:172`, `models.py:188`, `models.py:192`, `models.py:206`, `models.py:220`, `models.py:224`, `models.py:279-281`, `models.py:289-298`
- Descrição: Queries montadas com concatenação de strings (`"WHERE id = " + str(id)`, `LIKE '%" + termo + "%'`), inclusive com dados vindos de request.
- Justificativa: Permite SQL Injection, vaza ou altera dados e viola o mínimo de segurança de uma camada Model.

#### [CRITICAL] Credenciais hardcoded e exposição de segredo
- Projeto: `code-smells-project`
- Arquivo: `app.py:7-8`, `controllers.py:285-289`, `database.py:76-78`
- Descrição: `SECRET_KEY` fixa no código; `/health` devolve `secret_key`, `debug` e `db_path`; senhas de seed em texto puro.
- Justificativa: Expõe dados sensíveis e impede configuração por ambiente.

#### [CRITICAL] Endpoint administrativo executa SQL arbitrário
- Projeto: `code-smells-project`
- Arquivo: `app.py:59-78`
- Descrição: `POST /admin/query` recebe SQL do cliente e executa no banco, sem autenticação.
- Justificativa: Falha grave de segurança; qualquer cliente pode ler ou destruir o banco.

#### [CRITICAL] God Module / quebra total de MVC
- Projeto: `code-smells-project`
- Arquivo: `models.py:1-315`, `app.py:47-78`, `controllers.py:264-290`
- Descrição: `models.py` mistura persistência, regra de pedido, relatório e serialização. `app.py` registra rotas e ainda implementa reset/query admin. `health_check` abre cursor SQL no “controller”.
- Justificativa: Impossível testar em isolamento; qualquer mudança atravessa todos os domínios.

#### [HIGH] Senhas em texto puro e devolvidas na API
- Projeto: `code-smells-project`
- Arquivo: `models.py:72-103`, `models.py:122-131`, `database.py:76-82`
- Descrição: Senhas gravadas e listadas em texto puro (`"senha": row["senha"]`); login compara senha em SQL concatenado.
- Justificativa: Vaza credenciais e acopla autenticação à query insegura.

#### [HIGH] Estado global mutável e ausência de injeção de dependência
- Projeto: `code-smells-project`
- Arquivo: `database.py:4-10`, `models.py:1-5`, `controllers.py:1-3`
- Descrição: Conexão SQLite global (`db_connection`); models e controllers importam `get_db` diretamente.
- Justificativa: Forte acoplamento, dificulta testes e viola DIP/SOLID.

#### [HIGH] Regra de negócio e efeitos colaterais no controller
- Projeto: `code-smells-project`
- Arquivo: `controllers.py:24-62`, `controllers.py:188-216`, `controllers.py:237-252`
- Descrição: Validação de produto, criação de pedido e “envio” de email/SMS/push ficam no controller, junto com HTTP.
- Justificativa: Controller deixa de orquestrar e passa a concentrar domínio, o que quebra MVC.

#### [MEDIUM] Queries N+1 na listagem de pedidos
- Projeto: `code-smells-project`
- Arquivo: `models.py:171-201`, `models.py:203-233`
- Descrição: Para cada pedido, busca itens; para cada item, busca o nome do produto.
- Justificativa: Gargalo de performance moderado e sinal clássico de acesso a dados mal estruturado.

#### [MEDIUM] Tratamento de erro duplicado e sem middleware
- Projeto: `code-smells-project`
- Arquivo: `controllers.py:5-12`, `controllers.py:60-62`, `controllers.py:218-220`, `app.py:67-78`
- Descrição: Cada handler tem `try/except` próprio; não há error handler centralizado.
- Justificativa: Padronização fraca e respostas de erro inconsistentes.

#### [MEDIUM] Validação ausente ou incompleta em rotas
- Projeto: `code-smells-project`
- Arquivo: `controllers.py:111-126`, `controllers.py:146-164`, `controllers.py:237-245`, `app.py:61-64`
- Descrição: Busca converte preço sem tratar erro de tipo; criação de usuário não valida formato de email; `/admin/query` não valida tipo do body.
- Justificativa: Entrada inválida chega à camada de dados.

#### [LOW] Magic numbers no relatório de vendas
- Projeto: `code-smells-project`
- Arquivo: `models.py:256-262`
- Descrição: Faixas `10000`, `5000`, `1000` e taxas `0.1`, `0.05`, `0.02` soltas no código.
- Justificativa: Prejudica legibilidade e manutenção da regra de desconto.

#### [LOW] Prints no lugar de logging e imports mortos
- Projeto: `code-smells-project`
- Arquivo: `controllers.py:8`, `controllers.py:208-210`, `app.py:56`, `models.py:2`, `database.py:2`
- Descrição: `print` para fluxo e erro; `sqlite3` importado e não usado em `models.py`; `os` importado e não usado em `database.py`.
- Justificativa: Ruído de leitura e higiene básica de código.

#### [LOW] Nomenclatura e mensagens inconsistentes
- Projeto: `code-smells-project`
- Arquivo: `controllers.py:198`, `models.py:24`, `models.py:43`
- Descrição: Parâmetro `id` sombreia builtin; mensagem `"Usuario ID é obrigatório"` sem acento; mistura de estilos de concatenação.
- Justificativa: Baixo impacto funcional, mas reduz clareza.

### Projeto 2 — `ecommerce-api-legacy` (Node.js/Express — LMS API com checkout)

Arquitetura atual: três arquivos em `src/`. `AppManager` inicializa banco, registra rotas e executa checkout, relatório e exclusão. Não há Models, Controllers nem Views separados.

#### [CRITICAL] God Class AppManager
- Projeto: `ecommerce-api-legacy`
- Arquivo: `src/AppManager.js:4-139`
- Descrição: A mesma classe abre o SQLite, cria schema, faz seed, declara rotas e implementa pagamento, matrícula e relatório.
- Justificativa: Viola completamente a separação de responsabilidades do MVC.

#### [CRITICAL] Segredos hardcoded e log de cartão
- Projeto: `ecommerce-api-legacy`
- Arquivo: `src/utils.js:1-7`, `src/AppManager.js:45`
- Descrição: Senha de banco e `paymentGatewayKey` de produção no código; checkout imprime número do cartão e a chave do gateway.
- Justificativa: Exposição direta de dados sensíveis.

#### [CRITICAL] Hash de senha reversível (`badCrypto`)
- Projeto: `ecommerce-api-legacy`
- Arquivo: `src/utils.js:17-23`, `src/AppManager.js:68`
- Descrição: “Hash” concatena Base64 da senha e corta em 10 caracteres; senha default `"123456"` quando `pwd` falta.
- Justificativa: Credenciais ficam recuperáveis; falha grave de segurança.

#### [HIGH] Estado global mutável
- Projeto: `ecommerce-api-legacy`
- Arquivo: `src/utils.js:9-15`, `src/utils.js:25`
- Descrição: `globalCache` e `totalRevenue` exportados como estado compartilhado da aplicação.
- Justificativa: Acoplamento global, efeitos colaterais e testes frágeis.

#### [HIGH] Rotas com regra de negócio e callback hell
- Projeto: `ecommerce-api-legacy`
- Arquivo: `src/AppManager.js:28-78`, `src/AppManager.js:80-128`
- Descrição: Checkout aninha criação de usuário, pagamento e matrícula dentro do handler HTTP; relatório financeiro também vive na rota.
- Justificativa: Controller/route gordo; fluxo impossível de testar por camada.

#### [HIGH] Endpoints administrativos sem autenticação
- Projeto: `ecommerce-api-legacy`
- Arquivo: `src/AppManager.js:80`, `src/AppManager.js:131-136`
- Descrição: Relatório financeiro e delete de usuário não exigem autenticação nem autorização.
- Justificativa: Qualquer cliente lê faturamento e apaga usuários.

#### [MEDIUM] N+1 e callbacks aninhados no relatório financeiro
- Projeto: `ecommerce-api-legacy`
- Arquivo: `src/AppManager.js:83-127`
- Descrição: Para cada curso, busca matrículas; para cada matrícula, busca usuário e pagamento.
- Justificativa: Performance moderada e risco de resposta duplicada/corrida com contadores `*Pending`.

#### [MEDIUM] Validação ausente no checkout
- Projeto: `ecommerce-api-legacy`
- Arquivo: `src/AppManager.js:29-35`, `src/AppManager.js:46`
- Descrição: Não valida formato de email, presença real de senha nem formato do cartão; pagamento é `cc.startsWith("4")`.
- Justificativa: Entrada inválida entra no fluxo de matrícula e cobrança.

#### [MEDIUM] DELETE de usuário deixa dados órfãos
- Projeto: `ecommerce-api-legacy`
- Arquivo: `src/AppManager.js:131-136`
- Descrição: Remove só `users`; matrículas e pagamentos permanecem. A própria resposta admite o estado sujo.
- Justificativa: Integridade de dados quebrada; falta camada Model com regra de exclusão.

#### [LOW] Nomes crípticos de variáveis
- Projeto: `ecommerce-api-legacy`
- Arquivo: `src/AppManager.js:29-33`
- Descrição: `u`, `e`, `p`, `cid`, `cc` no checkout.
- Justificativa: Legibilidade ruim no fluxo mais importante da API.

#### [LOW] Magic number e API de callback legada
- Projeto: `ecommerce-api-legacy`
- Arquivo: `src/utils.js:19`, `src/AppManager.js:37-76`
- Descrição: Loop `10000` sem constante nomeada; sqlite3 usado só com callbacks, sem versão promisificada.
- Justificativa: Manutenção difícil; há equivalente moderno (`sqlite3` + Promises/`util.promisify` ou driver com API atual).

#### [LOW] Respostas HTTP inconsistentes
- Projeto: `ecommerce-api-legacy`
- Arquivo: `src/AppManager.js:35`, `src/AppManager.js:38`, `src/AppManager.js:60`, `src/AppManager.js:135`
- Descrição: Mistura `res.send("Bad Request")`, `res.status(404).send(...)` e `res.json(...)`.
- Justificativa: Contrato observável irregular para o mesmo tipo de API.

### Projeto 3 — `task-manager-api` (Python/Flask — API de Task Manager)

Arquitetura atual: já existem `models/`, `routes/`, `services/` e `utils/`, mas as rotas concentram regra de negócio, queries e serialização. Services quase não são usados pelas rotas. Não há Controllers.

#### [CRITICAL] Segredos hardcoded
- Projeto: `task-manager-api`
- Arquivo: `app.py:13`, `services/notification_service.py:7-10`
- Descrição: `SECRET_KEY` fixa; SMTP com usuário e senha no construtor do service.
- Justificativa: Credenciais expostas no repositório.

#### [CRITICAL] Hash MD5 e senha devolvida na API
- Projeto: `task-manager-api`
- Arquivo: `models/user.py:16-32`, `routes/user_routes.py:33`, `routes/user_routes.py:80`, `routes/user_routes.py:207-211`
- Descrição: `hashlib.md5` para senha; `to_dict()` inclui `password`; login devolve o usuário serializado com hash e token falso `'fake-jwt-token-'`.
- Justificativa: MD5 é inadequado para senha; a API vaza material de autenticação.

#### [HIGH] Rotas gordas — regra de negócio fora de Controllers
- Projeto: `task-manager-api`
- Arquivo: `routes/task_routes.py:11-299`, `routes/user_routes.py:10-211`, `routes/report_routes.py:12-220`
- Descrição: Blueprints fazem validação, query, cálculo de overdue, montagem de relatório e persistência.
- Justificativa: A separação de pastas é cosmética; MVC/SOLID continuam violados.

#### [HIGH] Acesso direto ao banco nas rotas, sem injeção de dependência
- Projeto: `task-manager-api`
- Arquivo: `routes/task_routes.py:2-5`, `routes/user_routes.py:2-4`, `routes/report_routes.py:2-5`
- Descrição: Rotas importam `db` e models concretos; `NotificationService` não é usado no fluxo HTTP.
- Justificativa: Alto acoplamento; services e utils viram código morto ou paralelo.

#### [HIGH] APIs deprecated (SQLAlchemy / datetime)
- Projeto: `task-manager-api`
- Arquivo: `routes/user_routes.py:30`, `routes/user_routes.py:94`, `routes/task_routes.py:42`, `routes/task_routes.py:67`, `models/user.py:14`, `models/task.py:16-17`, `app.py:24`
- Descrição: Uso de `Model.query.get()` (legado no SQLAlchemy 2.x; preferir `db.session.get(Model, id)`) e `datetime.utcnow()` (deprecated; preferir `datetime.now(datetime.UTC)`).
- Justificativa: O catálogo da skill exige detectar APIs obsoletas e recomendar o equivalente moderno.

#### [MEDIUM] N+1 em listagem de tasks e categorias
- Projeto: `task-manager-api`
- Arquivo: `routes/task_routes.py:11-58`, `routes/report_routes.py:157-164`, `routes/report_routes.py:53-68`, `routes/user_routes.py:10-16`
- Descrição: Para cada task, busca user e category; para cada category, conta tasks; para cada user, carrega tasks.
- Justificativa: Gargalo clássico de ORM sem eager loading.

#### [MEDIUM] Validação duplicada e helpers não usados
- Projeto: `task-manager-api`
- Arquivo: `utils/helpers.py:19-108`, `routes/task_routes.py:90-154`, `routes/user_routes.py:61-72`, `routes/report_routes.py:6`
- Descrição: `process_task_data`, `validate_email` e constantes existem em `helpers.py`, mas as rotas reimplementam as regras. `format_date` e `calculate_percentage` são importados em reports e pouco ou nada usados.
- Justificativa: Duplicação e padronização fraca.

#### [MEDIUM] `except` nu e falha silenciosa
- Projeto: `task-manager-api`
- Arquivo: `routes/task_routes.py:60-62`, `routes/task_routes.py:136-138`, `routes/user_routes.py:130-132`, `routes/report_routes.py:186-188`
- Descrição: `except:` captura qualquer erro e devolve 500 genérico; parse de data também usa bare except.
- Justificativa: Esconde falhas e dificulta diagnóstico.

#### [LOW] Imports não utilizados
- Projeto: `task-manager-api`
- Arquivo: `app.py:7`, `routes/task_routes.py:7`, `routes/user_routes.py:6`, `utils/helpers.py:3-7`
- Descrição: `os`, `sys`, `json`, `time`, `math` importados sem uso.
- Justificativa: Ruído de leitura.

#### [LOW] Magic numbers e comparações frágeis
- Projeto: `task-manager-api`
- Arquivo: `routes/task_routes.py:113-114`, `models/task.py:46-47`, `routes/user_routes.py:64-65`, `routes/task_routes.py:140`
- Descrição: Limites `1`/`5`/`3`/`200`/`4` repetidos; `type(tags) == list` em vez de `isinstance`.
- Justificativa: Legibilidade e manutenção.

#### [LOW] Cálculo de overdue duplicado
- Projeto: `task-manager-api`
- Arquivo: `models/task.py:50-61`, `routes/task_routes.py:30-39`, `routes/user_routes.py:171-182`, `routes/report_routes.py:33-44`
- Descrição: A mesma regra de atraso aparece no model e é reescrita nas rotas.
- Justificativa: Duplicação de baixa severidade, mas sinal de responsabilidade mal posicionada.

---

## B) Construção da Skill

A skill `refactor-arch` foi criada em `code-smells-project/.claude/skills/refactor-arch/` e copiada, sem reescrita, para `ecommerce-api-legacy/` e `task-manager-api/`.

### Decisões de design

- `SKILL.md` é o prompt operacional: três fases sequenciais, proibição de alterar arquivos nas Fases 1 e 2, pausa obrigatória `Proceed with refactoring (Phase 3)? [y/n]` e validação de boot + endpoints na Fase 3.
- O conhecimento de domínio ficou em cinco arquivos Markdown apontados pelo `SKILL.md`:
  - `analysis-heuristics.md` — detecção de linguagem, framework, banco, domínio e arquitetura
  - `anti-pattern-catalog.md` — 18 anti-patterns com sinais concretos e severidade
  - `audit-report-template.md` — formato do relatório da Fase 2
  - `mvc-guidelines.md` — responsabilidades de Models, Views/Routes, Controllers, config e composition root
  - `refactoring-playbook.md` — 12 transformações com exemplos antes/depois

### Anti-patterns do catálogo

O catálogo cobre a escala CRITICAL / HIGH / MEDIUM / LOW e inclui detecção de APIs deprecated (AP-08), com equivalentes modernos para SQLAlchemy `Query.get()`, `datetime.utcnow()`, callbacks sqlite3 e APIs Node/Express obsoletas. Os itens foram escolhidos a partir da análise manual: God Class, segredos hardcoded, SQL Injection, senhas inseguras, rotas gordas, estado global, N+1, validação ausente, exclusão incompleta e problemas de legibilidade.

### Como a skill ficou agnóstica

Nenhum arquivo da skill depende de nomes de rotas, tabelas ou domínio de um único projeto. As heurísticas reconhecem Flask e Express, monólito e projeto parcialmente organizado. A Fase 3 adapta a transformação: cria MVC completo no monólito e, no Task Manager, introduz controllers, config e error handling sem descartar `models/`, `routes/`, `services/` e `utils/`.

### Desafios

- Preservar o contrato HTTP enquanto se corrige segurança: `/health` deixou de devolver `secret_key`; senhas saíram das listagens; `POST /admin/query` manteve método e path, passou a aceitar apenas `SELECT` e deixou de executar escrita arbitrária.
- O projeto 2 usava callbacks aninhados e respostas em texto puro (`Bad Request`, `Pagamento recusado`). A refatoração manteve esses bodies e status.
- O projeto 3 já tinha pastas, mas as rotas concentravam o domínio. A Fase 3 enxugou as rotas e moveu o fluxo para `controllers/`.

---

## C) Resultados

### Resumo dos relatórios (Fase 2)

| Projeto | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---|---|---|---|---|
| `code-smells-project` | 5 | 4 | 4 | 3 | 16 |
| `ecommerce-api-legacy` | 3 | 3 | 4 | 3 | 13 |
| `task-manager-api` | 2 | 3 | 4 | 3 | 12 |

Os três relatórios estão em `reports/audit-project-{1,2,3}.md`. Cada um tem no mínimo 5 findings e pelo menos 1 CRITICAL ou HIGH.

### Antes / depois

**Projeto 1 — `code-smells-project`**

Antes: `app.py`, `controllers.py`, `models.py`, `database.py`.

Depois:

```
code-smells-project/
├── app.py
├── config/settings.py
├── database.py
├── models/{produto,usuario,pedido,sistema}_model.py
├── controllers/{produto,usuario,pedido,relatorio,sistema}_controller.py
├── views/routes.py
└── middlewares/error_handler.py
```

**Projeto 2 — `ecommerce-api-legacy`**

Antes: `src/app.js`, `src/AppManager.js`, `src/utils.js`.

Depois:

```
ecommerce-api-legacy/src/
├── app.js
├── config/settings.js
├── database.js
├── models/
├── controllers/
├── views/routes.js
├── middlewares/errorHandler.js
└── utils/{cache,password}.js
```

**Projeto 3 — `task-manager-api`**

Antes: `models/`, `routes/`, `services/`, `utils/` com rotas gordas e sem controllers.

Depois: as pastas originais foram mantidas; entraram `controllers/`, `config/settings.py` e `middlewares/error_handler.py`. As rotas só delegam.

### Checklist de validação

## Checklist de Validação — code-smells-project

### Fase 1 — Análise
- [x] Linguagem detectada corretamente
- [x] Framework detectado corretamente
- [x] Domínio da aplicação descrito corretamente
- [x] Número de arquivos analisados condiz com a realidade

### Fase 2 — Auditoria
- [x] Relatório segue o template definido nos arquivos de referência
- [x] Cada finding tem arquivo e linhas exatos
- [x] Findings ordenados por severidade (CRITICAL → LOW)
- [x] Mínimo de 5 findings identificados
- [x] Detecção de APIs deprecated incluída (se aplicável)
- [x] Skill pausa e pede confirmação antes da Fase 3

### Fase 3 — Refatoração
- [x] Estrutura de diretórios segue padrão MVC
- [x] Configuração extraída para módulo de config (sem hardcoded)
- [x] Models criados para abstrair dados
- [x] Views/Routes separadas para visualização ou roteamento
- [x] Controllers concentram o fluxo da aplicação
- [x] Error handling centralizado
- [x] Entry point claro
- [x] Aplicação inicia sem erros
- [x] Endpoints originais respondem corretamente

## Checklist de Validação — ecommerce-api-legacy

### Fase 1 — Análise
- [x] Linguagem detectada corretamente
- [x] Framework detectado corretamente
- [x] Domínio da aplicação descrito corretamente
- [x] Número de arquivos analisados condiz com a realidade

### Fase 2 — Auditoria
- [x] Relatório segue o template definido nos arquivos de referência
- [x] Cada finding tem arquivo e linhas exatos
- [x] Findings ordenados por severidade (CRITICAL → LOW)
- [x] Mínimo de 5 findings identificados
- [x] Detecção de APIs deprecated incluída (se aplicável)
- [x] Skill pausa e pede confirmação antes da Fase 3

### Fase 3 — Refatoração
- [x] Estrutura de diretórios segue padrão MVC
- [x] Configuração extraída para módulo de config (sem hardcoded)
- [x] Models criados para abstrair dados
- [x] Views/Routes separadas para visualização ou roteamento
- [x] Controllers concentram o fluxo da aplicação
- [x] Error handling centralizado
- [x] Entry point claro
- [x] Aplicação inicia sem erros
- [x] Endpoints originais respondem corretamente

## Checklist de Validação — task-manager-api

### Fase 1 — Análise
- [x] Linguagem detectada corretamente
- [x] Framework detectado corretamente
- [x] Domínio da aplicação descrito corretamente
- [x] Número de arquivos analisados condiz com a realidade

### Fase 2 — Auditoria
- [x] Relatório segue o template definido nos arquivos de referência
- [x] Cada finding tem arquivo e linhas exatos
- [x] Findings ordenados por severidade (CRITICAL → LOW)
- [x] Mínimo de 5 findings identificados
- [x] Detecção de APIs deprecated incluída (se aplicável)
- [x] Skill pausa e pede confirmação antes da Fase 3

### Fase 3 — Refatoração
- [x] Estrutura de diretórios segue padrão MVC
- [x] Configuração extraída para módulo de config (sem hardcoded)
- [x] Models criados para abstrair dados
- [x] Views/Routes separadas para visualização ou roteamento
- [x] Controllers concentram o fluxo da aplicação
- [x] Error handling centralizado
- [x] Entry point claro
- [x] Aplicação inicia sem erros
- [x] Endpoints originais respondem corretamente

### Logs de validação após a refatoração

Projeto 1 (`FLASK_PORT=5055`):

```
GET /                      200
GET /health                200  (sem secret_key / db_path)
GET /produtos              200
GET /produtos/<id>         200
GET /produtos/busca        200
POST /produtos             201
PUT /produtos/<id>         200
DELETE /produtos/<id>      200
GET /usuarios              200  (sem campo senha)
GET /usuarios/<id>         200
POST /usuarios             201
POST /login                200
POST /pedidos              201
GET /pedidos               200
GET /pedidos/usuario/<id>  200
PUT /pedidos/<id>/status   200
GET /relatorios/vendas     200
POST /admin/query SELECT   200
POST /admin/reset-db       200
```

Projeto 2 (`npm start`, porta 3000), payloads de `api.http`:

```
POST /api/checkout sucesso     200 {"msg":"Sucesso","enrollment_id":2}
POST /api/checkout recusado    400 Pagamento recusado
POST /api/checkout inválido    400 Bad Request
GET  /api/admin/financial-report 200
DELETE /api/users/1            200
```

Projeto 3 (`python seed.py` + boot na porta 5056):

```
GET /                      200
GET /health                200
GET /tasks                 200
GET /tasks/<id>            200
POST /tasks                201
PUT /tasks/<id>            200
DELETE /tasks/<id>         200
GET /tasks/search          200
GET /tasks/stats           200
GET /users                 200  (sem password)
GET /users/<id>            200
POST /users                201
PUT /users/<id>            200
DELETE /users/<id>         200
GET /users/<id>/tasks      200
POST /login                200
GET /reports/summary       200
GET /reports/user/<id>     200
GET /categories            200
POST /categories           201
PUT /categories/<id>       200
DELETE /categories/<id>    200
```

### Observações sobre stacks diferentes

A mesma skill leu Flask 3.1.1, Express 4.18.2 e Flask 3.0.0. No monólito Python a Fase 3 criou a árvore MVC a partir de quatro arquivos. No Express, a God Class `AppManager` foi substituída por models promisificados e controllers `async`. No Task Manager, a skill não destruiu a organização prévia: passou a usar helpers, models e services a partir de controllers.

Critérios de aceite: stack detectada, ≥ 5 findings, ≥ 1 CRITICAL/HIGH e aplicação funcionando após a Fase 3 — atendidos nos 3 projetos.

---

## D) Como Executar

### Pré-requisitos

- Claude Code instalado e autenticado (ferramenta usada neste repositório)
- Python 3 e `pip`
- Node.js e `npm`

### Executar a skill

```bash
# Projeto 1
cd code-smells-project
claude "/refactor-arch"

# Projeto 2
cd ../ecommerce-api-legacy
claude "/refactor-arch"

# Projeto 3
cd ../task-manager-api
claude "/refactor-arch"
```

Na Fase 2, responda `y` para autorizar a refatoração.

### Validar a refatoração

```bash
# Projeto 1
cd code-smells-project
pip install -r requirements.txt
python app.py
curl -s http://localhost:5000/health

# Projeto 2
cd ../ecommerce-api-legacy
npm install
npm start
curl -s http://localhost:3000/api/admin/financial-report

# Projeto 3
cd ../task-manager-api
pip install -r requirements.txt
python seed.py
python app.py
curl -s http://localhost:5000/health
```

Os projetos 1 e 3 usam a porta 5000: valide um de cada vez. Depois do health check, exercite os demais endpoints originais de cada API. No projeto 2, use os payloads de `api.http`.

