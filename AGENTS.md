# AGENTS.md — GOODZ AÇAÍ (repositório público)

## Finalidade
Este repositório contém somente documentação pública sanitizada, governança, decisões e ferramentas de validação documental da GOODZ AÇAÍ. O arquivo comercial completo fica em `KayzenRoot/goodz-acai-private`.

## Fonte de verdade
Antes de qualquer tarefa, leia nesta ordem:
1. `docs/00-project/CHECKPOINT.md`
2. `docs/09-governance/DECISIONS_LEDGER.md`
3. `docs/00-project/SCOPE.md`
4. `docs/00-project/DEFINITION_OF_DONE.md`
5. `docs/09-governance/ARCHITECTURE.md`
6. `docs/00-project/REQUIREMENTS.md`
7. `docs/00-project/SOURCE_HIERARCHY.md`
8. evidências Git, CI e arquivos originais autorizados.

Não sobrescreva decisões aprovadas. Se houver divergência, registre o conflito e solicite decisão.

Para tarefas do produto digital, leia também `docs/website/README.md`, `CHECKPOINT.md`, `CONTEXT_LOCK.md`, `DECISIONS_LEDGER.md`, `SCOPE.md`, `DEFINITION_OF_DONE.md`, `ARCHITECTURE.md`, `REQUIREMENTS.md`, `SECURITY.md` e o Work Order versionado aplicável. Checkpoints de fases anteriores são registros históricos; um Work Order posterior autoriza somente o incremento nele descrito e não promove o checkpoint.

## Segurança e fronteira
- Este repositório é PUBLIC.
- Nunca copie planilhas completas, receitas, gramagens, custos, margens, cotações, contatos privados, dados pessoais, documentos internos, binários ou credenciais.
- Não use este repositório, seus Actions, logs, artifacts, issues ou PRs para transportar conteúdo privado.
- Em dúvida de classificação, mantenha o material privado.
- Não inclua caminhos locais, tokens, senhas, chaves ou arquivos `.env`.
- Não habilite workflows com acesso ao repositório privado.

## Fluxo obrigatório
ANALYZE → SOURCE CHECK → WORK ORDER → CONTEXT LOCK → PREFLIGHT → IMPLEMENT → TEST → EVIDENCE → PR → AUDIT → VERDICT → CHECKPOINT DELTA.

Cada incremento deve possuir ID estável, escopo, critérios de aceite, testes, entregáveis, stop condition e evidências.

Antes de publicar mudanças em `goodz-acai`, valide o Context Lock, os caminhos permitidos em `docs/website/PUBLICATION_POLICY.md`, o índice Git e cada commit candidato. Revise localmente todos os arquivos e bytes antes de stage/commit/push; um resultado de CI posterior ao push não substitui essa revisão.

## Restrições
- Não iniciar planejamento, design ou implementação do site/aplicação sem novo Work Order aprovado.
- Não alterar receitas, preços, premissas financeiras ou homologações.
- Não declarar validação sanitária, comercial ou física sem fonte verificável.
- Não reescrever histórico, usar force-push, remover proteções ou mudar visibilidade.
- Não mesclar PR sem autorização explícita do proprietário.
- Nunca acessar o repositório empresarial privado a partir deste repositório público, da CI ou de ferramentas automatizadas.
- A aprovação visual do Digital Asset Pack não autoriza publicação ou cópia de seus arquivos.

## Testes e evidências
- Execute `python scripts/validate_source_pack.py`.
- Execute `python -m py_compile scripts/validate_source_pack.py`.
- Execute `git diff --check`.
- Preserve o CI documental e suas permissões mínimas.
- Registre base/head SHA, arquivos, decisões, testes, resultados, riscos e Checkpoint Delta.
- Não trate `COMPLETED` como evidência.

## Correções e checkpoints
Correções seguras permanecem no mesmo Work Order/PR. Atualize o Checkpoint e os documentos canônicos afetados após aprovação objetiva. Não avance enquanto houver defeito HIGH/CRITICAL conhecido.
