# Template de relatório de auditoria (Fase 2)

Use este formato na saída da Fase 2 e ao salvar `reports/audit-project-N.md`. Não omita seções.

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: <nome-da-pasta>
Stack:   <linguagem> + <framework>
Files:   <N> analyzed | ~<L> lines of code

## Summary
CRITICAL: <n> | HIGH: <n> | MEDIUM: <n> | LOW: <n>

## Findings

### [CRITICAL] <título>
File: <caminho>:<linha> ou <caminho>:<início>-<fim>
Description: <o que foi encontrado, com o sinal concreto>
Impact: <efeito em segurança, MVC, manutenção ou performance>
Recommendation: <transformação do playbook>

### [HIGH] <título>
File: <caminho>:<linhas>
Description: <...>
Impact: <...>
Recommendation: <...>

### [MEDIUM] <título>
File: <caminho>:<linhas>
Description: <...>
Impact: <...>
Recommendation: <...>

### [LOW] <título>
File: <caminho>:<linhas>
Description: <...>
Impact: <...>
Recommendation: <...>

================================
Total: <N> findings
================================
```

## Regras do relatório

1. Findings ordenados por severidade: CRITICAL, HIGH, MEDIUM, LOW.
2. Dentro da mesma severidade, ordene por arquivo e linha.
3. Todo finding tem `File:` com caminho relativo ao projeto e linhas exatas.
4. Mínimo esperado: 5 findings; incluir pelo menos 1 CRITICAL ou HIGH quando o código tiver esses sinais.
5. Se houver API deprecated, incluir finding AP-08.
6. `Summary` conta exatamente os findings listados.
7. Depois do bloco `Total`, imprimir a pausa:

```
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

8. Não iniciar a Fase 3 no mesmo passo em que o relatório é emitido, a menos que a confirmação já tenha sido dada **depois** do relatório.
