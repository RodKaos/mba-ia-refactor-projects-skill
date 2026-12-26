---
name: refactor-arch
description: Analisa, audita e refatora qualquer backend para o padrão MVC. Use when the user invokes /refactor-arch or asks to audit and refactor architecture, MVC, code smells, or anti-patterns.
---

# refactor-arch

Skill agnóstica de tecnologia. Analisa a codebase atual, audita anti-patterns e, **somente após confirmação humana**, refatora o projeto para MVC e valida que a aplicação continua funcionando.

Leia **todos** os arquivos de referência desta pasta antes de começar:

- [analysis-heuristics.md](analysis-heuristics.md) — detecção de stack, banco, domínio e arquitetura
- [anti-pattern-catalog.md](anti-pattern-catalog.md) — catálogo com sinais de detecção e severidade
- [audit-report-template.md](audit-report-template.md) — formato obrigatório do relatório da Fase 2
- [mvc-guidelines.md](mvc-guidelines.md) — regras do MVC alvo
- [refactoring-playbook.md](refactoring-playbook.md) — transformações concretas com antes/depois

Não dependa de nomes de arquivos, rotas ou domínio de um projeto específico. Descubra a stack e a estrutura lendo o código.

Execute as 3 fases **em sequência**. Não pule fases. Não modifique arquivos nas Fases 1 e 2.

---

## Fase 1 — Análise

1. Liste os arquivos de código da aplicação (ignore `.claude/`, `node_modules/`, `venv/`, `.venv/`, `__pycache__/`, `reports/`, lockfiles e bancos `*.db`).
2. Aplique [analysis-heuristics.md](analysis-heuristics.md) para detectar:
   - linguagem
   - framework e versão
   - dependências
   - banco de dados e tabelas/coleções
   - domínio da aplicação
   - arquitetura atual
   - quantidade de arquivos de código analisados
3. **Não altere nenhum arquivo.**
4. Imprima o resumo exatamente neste formato:

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      <linguagem>
Framework:     <framework + versão>
Dependencies:  <lista>
Domain:        <domínio>
Architecture:  <descrição da arquitetura atual>
Source files:  <N> files analyzed
DB tables:     <tabelas ou "n/a">
================================
```

---

## Fase 2 — Auditoria

1. Cruze **todo** o código de aplicação contra [anti-pattern-catalog.md](anti-pattern-catalog.md).
2. Cada finding deve ter: severidade, título, arquivo, linhas exatas, descrição, impacto e recomendação.
3. Use somente CRITICAL, HIGH, MEDIUM, LOW.
4. Inclua APIs deprecated quando houver sinal no código (item AP-08 do catálogo).
5. Ordene findings por severidade: CRITICAL → HIGH → MEDIUM → LOW.
6. Gere o relatório seguindo [audit-report-template.md](audit-report-template.md).
7. Imprima o relatório completo e o total de findings.
8. **Pare. Não modifique nenhum arquivo.** Pergunte exatamente:

```
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

9. Só avance para a Fase 3 se a resposta for afirmativa (`y`, `yes`, `s`, `sim` ou equivalente).
10. Qualquer outra resposta: encerre sem alterar o projeto.

---

## Fase 3 — Refatoração

Só execute esta fase após confirmação humana.

1. Leia [mvc-guidelines.md](mvc-guidelines.md) e [refactoring-playbook.md](refactoring-playbook.md).
2. Adapte a transformação ao estado atual:
   - monólito sem camadas → criar a estrutura MVC completa;
   - projeto parcialmente organizado → corrigir responsabilidades, segurança e qualidade **sem** destruir o que já está adequado; introduza Controllers, config e error handling se faltarem.
3. Preserve o contrato HTTP original: mesmos métodos, paths, payloads e comportamento observável dos endpoints.
4. Não remova endpoints só porque são inseguros. Corrija a implementação (queries parametrizadas, config por ambiente, validação) mantendo o contrato.
5. Extraia configuração hardcoded para módulo de config.
6. Separe Models, Views/Routes e Controllers.
7. Centralize error handling.
8. Deixe um entry point claro (composition root).
9. Aplique os padrões do playbook aos anti-patterns encontrados.
10. Atualize o comando de boot se o entry point mudar, mantendo a forma documentada de subir a aplicação sempre que possível (`python app.py` / `npm start`).
11. Valide:
    - a aplicação inicia sem erros;
    - os endpoints originais respondem (use health/listagens e os payloads já existentes no projeto, por exemplo `api.http`).
12. Imprima:

```
================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
<árvore MVC resultante>

## Validation
  ✓ Application boots without errors
  ✓ All endpoints respond correctly
  ✓ Zero anti-patterns remaining
================================
```

Se a validação falhar, corrija a refatoração e valide de novo. Não declare a Fase 3 completa com a aplicação quebrada.

---

## Regras

- Tecnologia: descubra; não assuma Flask nem Express.
- Severidade: apenas a escala do catálogo.
- Findings: sempre com arquivo e linhas.
- Fase 2: pausa obrigatória.
- Fase 3: aplicação precisa continuar funcionando.
- Não invente endpoints novos como substitutos dos originais.
- Não acople o relatório a um único domínio.
