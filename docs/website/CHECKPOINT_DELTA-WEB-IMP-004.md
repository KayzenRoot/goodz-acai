# Checkpoint Delta — WEB-IMP-004 (proposto)

Promotion status: PROPOSED
Previous checkpoint SHA-256: 3bcd61d76015d7180bb558493564a61ae156f8f9bb392629376c3e9644a088f7
Candidate checkpoint SHA-256: 3bcd61d76015d7180bb558493564a61ae156f8f9bb392629376c3e9644a088f7
Work Order: docs/website/work-orders/WEB-IMP-004.md

Base autorizada: `b2212387ff50b47eaf390a18cb4fe55bbe0fddff`; árvore `c5e23b6b9418dd60f9eb20999933e32595d98cc9`. Branch: `work/WEB-IMP-004`. O Work Order íntegro tem 23.091 bytes e SHA-256 `645bbaddfd76676a393973ad62643bab45f8e924c67f3abbafadee7986b338a3`; foi o primeiro commit da branch. Context Lock revalidado: 52/52 fingerprints. Os bytes do checkpoint digital permanecem idênticos à base; este delta não o promove.

## Escopo técnico proposto

- Definir os tokens oficiais em `src/styles/tokens.css` e integrar CSS Variables ao tema Tailwind, usando `system-ui` local enquanto licença e arquivo web da família Lato não forem confirmados.
- Implementar header, navegação por âncoras locais, link de salto, Home PRE_LAUNCH não comercial, footer e 404 HTTP em componentes server-side reutilizáveis.
- Atualizar o auditor do export somente para os elementos semânticos necessários e para verificar fragmentos existentes, IDs únicos e referências `aria-labelledby` existentes; manter árvore/tipos fechados, destinos estritos, varredura de conteúdo, markers e Publication Guard.
- Documentar omissões, fallback, contraste, regressões e limites. Preservar V01–V03, `bootstrapStatus`, domínio, contratos, `PUBLICATION_ALLOWLIST.json` vazia, workflow, dependências e lockfile.

## Critérios e estados

Os resultados individuais de AC01–AC07, comandos e exit codes, testes, hashes dos builds, auditoria de dependências, screenshots e CI remoto ficam no Evidence Bundle da PR draft após a validação do head final. A preparação e os resultados parciais não equivalem a auditoria independente, aceite visual ou aprovação de encerramento.

- AC01: Context Lock, proveniência da base, baseline, ordem versionada antes do código e escopo — registrados no Evidence Bundle.
- AC02: tokens oficiais, combinações de contraste utilizadas, fonte fallback e componentes reutilizáveis — registrados no Evidence Bundle.
- AC03: semântica, teclado, foco, reflow, reduced motion e limites da avaliação manual — registrados no Evidence Bundle.
- AC04: modo PRE_LAUNCH, ausência de comércio/fixtures/assets, metadados, âncoras locais e 404 HTTP — registrados no Evidence Bundle.
- AC05: comparação por seção e viewport, omissões, licenças e aceite visual — V04 BLOCKED até os gates humanos e de publicação.
- AC06: checks, testes positivos/negativos, export, dois manifestos, segurança, licenças, histórico e CI — registrados no Evidence Bundle; a CI existente valida Source Pack/Publication Guard, não substitui os checks locais da aplicação.
- AC07: PR draft e delta PROPOSED aguardam CI do head final e auditoria independente. Sem merge, deploy, publicação, promoção de checkpoint ou WEB-IMP-005.

## Bloqueios e riscos residuais

1. V04 depende de licença e autorização para cada asset exibido, comparação do render e aceite explícito do proprietário. O shell implementado é tipográfico e diverge substancialmente da referência, inclusive no menu móvel.
2. Revisão manual com leitor de tela e zoom real não são substituídos por Playwright, cálculos de contraste ou testes automatizados.
3. A extensão do auditor de export toca a fronteira de publicação. Risco reclassificado como ELEVATED; requer revisão independente reforçada. A análise permanece heurística e a allowlist continua vazia.
4. V05–V09, hospedagem, deploy, operação, conteúdo comercial e publicação seguem fora desta execução.

## Rollback

Não houve merge. Se ocorrer eventual squash merge autorizado após auditoria e aceite explícito, confirme o `merge_commit_sha` efetivo em `main` e abra um novo PR de revert usando esse SHA. O head da branch não substitui o SHA criado pelo squash merge. Não reescreva histórico nem use force-push.
