# AGENTS.md — GOODZ AÇAÍ (repositório público)

## Finalidade
Este repositório público reúne documentação sanitizada, governança, decisões e ferramentas de validação da GOODZ AÇAÍ. Código e conteúdo digital só podem ser incluídos por um Work Order versionado que autorize explicitamente os paths e tipos correspondentes. Originais e arquivo comercial permanecem privados.

## Fonte de verdade
Para decisões empresariais e preservação do Source Pack, leia nesta ordem:
1. `docs/00-project/CHECKPOINT.md`
2. `docs/09-governance/DECISIONS_LEDGER.md`
3. `docs/00-project/SCOPE.md`
4. `docs/00-project/DEFINITION_OF_DONE.md`
5. `docs/09-governance/ARCHITECTURE.md`
6. `docs/00-project/REQUIREMENTS.md`
7. `docs/00-project/SOURCE_HIERARCHY.md`
8. evidências Git, CI e arquivos originais autorizados.

Não sobrescreva decisões aprovadas. Se houver divergência, registre o conflito e solicite decisão.

Para o produto digital, siga os arquivos canônicos em `docs/website/README.md` e o Work Order versionado aplicável, junto do Context Lock. As decisões empresariais e digitais continuam subordinadas aos checkpoints e decisões aprovados; um Work Order autoriza somente o incremento nele descrito. Checkpoint Delta é proposta: promoção exige auditoria independente e aceite explícito do proprietário vinculados ao head efetivo. A CI não atesta esses atos. Se o proprietário for autor da PR, o aceite permanece separado da review formal; qualquer alteração posterior de head invalida a auditoria e o aceite anteriores.

## Segurança e fronteira
- Este repositório é PUBLIC.
- Nunca copie planilhas completas, receitas, gramagens, custos, margens, cotações, contatos privados, dados pessoais, documentos internos, originais, binários comerciais ou credenciais.
- Assets públicos só podem entrar em `public/` por Work Order específico, com tipo validado e allowlist aprovada; a allowlist atual começa vazia.
- Não use este repositório, seus Actions, logs, artifacts, issues ou PRs para transportar conteúdo privado.
- Em dúvida de classificação, mantenha o material privado.
- Não inclua caminhos locais, tokens, senhas, chaves ou arquivos `.env`.
- Não habilite workflows com acesso ao repositório privado.

## Fluxo obrigatório
ANALYZE → SOURCE CHECK → WORK ORDER → CONTEXT LOCK → PREFLIGHT → IMPLEMENT → TEST → EVIDENCE → PR → AUDIT → VERDICT → CHECKPOINT DELTA.

Cada incremento deve possuir ID estável, escopo, critérios de aceite, testes, entregáveis, stop condition e evidências.

Antes de publicar mudanças em `goodz-acai`, valide o Context Lock, os caminhos permitidos em `docs/website/PUBLICATION_POLICY.md`, o índice Git e cada commit candidato. Revise localmente todos os arquivos e bytes antes de stage/commit/push; um resultado de CI posterior ao push não substitui essa revisão.

## Restrições
- Não iniciar planejamento, design, software ou publicação sem Work Order aprovado que cubra especificamente o incremento.
- Não alterar receitas, preços, premissas financeiras ou homologações.
- Não declarar validação sanitária, comercial ou física sem fonte verificável.
- Não reescrever histórico, usar force-push, remover proteções ou mudar visibilidade.
- Não mesclar PR sem autorização explícita do proprietário.
- Não atualizar checkpoint automaticamente quando fontes mudam. Propor Checkpoint Delta; promoção depende de auditoria independente e aprovação explícita no head que será integrado.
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
