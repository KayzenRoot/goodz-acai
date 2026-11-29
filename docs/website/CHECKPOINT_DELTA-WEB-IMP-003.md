# Checkpoint Delta — WEB-IMP-003 (fechamento)

Estado: auditoria técnica APPROVED e aceite explícito do proprietário registrado em 29/11/2026 no head técnico 385289d25c5467a2100272cf64b6c81fad00a129. Candidato estrutural de fechamento; V03 efetivado somente por CI, auditoria e aceite do head final, squash merge e validação da main. Checkpoint empresarial preservado.

Promotion status: CANDIDATE
Previous checkpoint SHA-256: 2c732a63323b8bf2b02bedaa97252178cdc45c2c447307409bc3cfcd7746c3ad
Candidate checkpoint SHA-256: 3bcd61d76015d7180bb558493564a61ae156f8f9bb392629376c3e9644a088f7
Work Order: docs/website/work-orders/WEB-IMP-003.md
Correction Deltas: [AUD-IMP003-01 a AUD-IMP003-04](https://github.com/KayzenRoot/goodz-acai/pull/8#issuecomment-7261179605) e [AUD-IMP003-05 a AUD-IMP003-06](https://github.com/KayzenRoot/goodz-acai/pull/8#issuecomment-7263026381)
Repositório: KayzenRoot/goodz-acai
Branch / PR: `work/WEB-IMP-003` / [PR #8](https://github.com/KayzenRoot/goodz-acai/pull/8), ready for review
Base autorizada: `542cfb10a5882255ec41b15a28ff07fc0606dd5e`
Head auditado com findings: `b41d4badf41704c0833de846a0488947e368c135`
Head técnico aprovado: 385289d25c5467a2100272cf64b6c81fad00a129
Risco reavaliado desta correção: ELEVATED, pois altera a fronteira de autorização do domínio; o risco do Work Order original era STANDARD.

## Correction Delta 02 — proposta de fechamento dos findings 05 e 06

- **AUD-IMP003-05:** `PublicationAllowlistEntrySchema` espelha a forma do manifesto exigida pelo guard Python. As referências de `metadata_review` e `authorization` são objetos estritos com `reference` e SHA-256; campos de metadados, path SVG, tamanho, MIME, digest, âncoras e extensão ambígua seguem limites estruturais correspondentes. Testes Vitest chamam o `validate_allowlist` real usando os mesmos bytes/objetos sintéticos aceitos pelo schema e negativos para formatos legados, referências, hashes, metadados, path, tipo, tamanho, bytes e registros divergentes. O schema TS não verifica bytes/registros/licenças nem prova autorização; a allowlist real continua vazia e o guard permanece canônico.
- **AUD-IMP003-06:** `PUBLICATION_POLICY.md` declara a exceção exata `tests/export-fixture-markers.json`. Outros JSON sob `tests/` continuam proibidos pelo `KNOWN_JSON` fechado em `scripts/validate_source_pack.py`; o guard não foi ampliado. README e DATA_MODEL explicam a divisão entre parse estrutural TS e verificação efetiva Python.
- **Evidência:** hashes de manifesto A/B, contagens dos testes, Context Lock e CI remoto do novo head constam no Evidence Bundle da PR #8. Auditoria técnica e aceite do proprietário registrados; candidato prepara somente a atualização digital, sem alterar allowlist.

## Resposta auditada aos findings

- **AUD-IMP003-01:** candidato e `TrustedAuthorizationSnapshot` agora são argumentos separados. Snapshot de conteúdo compara a lista completa de produtos por serialização canônica determinística, com chaves ordenadas e ordem de arrays preservada. Cada homologação aprovada inclui o espelho exato de produto/variante com composição, alergênicos, SKU, `productId`, volume e assets. Gates operacionais e comerciais são campos obrigatórios de uma entrada separada, com estado e escopo de release/versão; incluem delivery e atendimento. O Source Pack real mantém ambos os snapshots sem evidência (`null`); nenhuma aprovação real foi criada. Referências e comparação de conteúdo são controles de consistência, não autenticação do proprietário.
- **AUD-IMP003-02:** a view do contexto contém apenas modo, estado, motivo e produtos projetados; canais/destinos ficam na estrutura privada da resolução. O handle registrado em `WeakMap` é congelado profundamente e somente ele é aceito pelos resolvers públicos de ação. Cópias e objetos fabricados falham fechado; o candidato original pode ser alterado depois sem modificar a resolução já validada. Isso não oferece isolamento contra código hostil no mesmo runtime nem controle de acesso do host.
- **AUD-IMP003-03:** `tests/export-fixture-markers.json` é importado pelas fixtures TypeScript reais e lido pelo auditor Python. O scan verifica sentinela, IDs/prefixos, SKU, slugs, textos, alergênicos e hosts `.invalid`; testes negativos cobrem cada marcador compartilhado e vazamento parcial sem sentinela principal. A auditoria é uma defesa por marcadores e heurísticas, não prova absoluta de ausência de todo conteúdo privado.
- **AUD-IMP003-04:** README digital e este delta apontam para PR #8. O modelo documenta que preço é intencionalmente rejeitado por estar fora do schema, que os quatro valores de volume suportados são parâmetros do contrato para variantes individuais sem homologar produto algum, e que volume/montagem de combos My Way/Together permanecem pendentes. A matriz de 24 casos e o Evidence Bundle acompanham a PR #8.

## Escopo técnico aceito

- Registrar apenas os módulos puros de catálogo, política de lançamento e canais, contratos estritos, snapshot de autorização separado, comparação de conteúdo, gates explícitos e proteção runtime da resolução.
- Preservar `PRE_LAUNCH` real com catálogo, canais, destinos, autorizações e allowlist vazios; sem produtos, preços, SKUs, homologações, URLs ou assets comerciais.
- Manter bootstrap, export estático e 404 HTTP. Não declarar checkout, rotas de catálogo, homologação, ownership, operação ou venda como implementados/testados.
- V03 PASS técnico, efetivação condicionada à integração protegida e validação da main. Este delta não autoriza WEB-IMP-004.

## Gates de fechamento

[Auditoria final](https://github.com/KayzenRoot/goodz-acai/pull/8#issuecomment-7263762099) e [aceite do proprietário](https://github.com/KayzenRoot/goodz-acai/pull/8#issuecomment-7263800292) para o head técnico 385289d25c5467a2100272cf64b6c81fad00a129. AC01–AC07 PASS, 26/26 fingerprints, 24 arquivos/5 commits técnicos, findings 01–06 resolvidos, risco ELEVATED nas correções. [CI 46317087172](https://github.com/KayzenRoot/goodz-acai/actions/runs/46317087172): Python 79/79, Vitest 96/96, Playwright 3/3, matriz 24/24, quatro checks verdes. Checkout Linux 7be20f636be7b5d7263e19bdd997ec50d04e7e36, árvore idêntica ao head técnico, dois manifestos iguais SHA-256 58222f974cef1e11ea2f0ca4b825a4203d86a30d54c8718ada8c79ac6f5bcd02, 23 arquivos e 636182 bytes. Windows local reportado: 23 arquivos e 636061 bytes, SHA-256 02f47b49d8a5d90a9b18010a56ca55ef7d4a7993c3eeadc004453792ebdf4586. Sem equivalência cruzada.

Riscos aceitos: parse estrutural TS não comprova bytes, ledger, licença ou autorização; guard autoritativo, capacidade do schema e primeiro asset real a revisar, nova resolução/release após revogação, scanner heurístico, caracteres de controle e revisão semântica no release, licenças LGPL/MPL, visual/acessibilidade e preview protegido pendentes. Preço fora do schema, SKUs/combos/destinos reais pendentes. Auditoria remota sem reexecução independente local nem leitura independente dos bytes de out/. Nenhuma operação, deploy ou publicação.

CANDIDATE é contrato técnico, não autentica aceite humano. Após CI verde e auditoria do head de fechamento, obter aceite explícito desse SHA, sem novos commits, executar squash protegido e verificar main, árvore, checkpoint, ruleset e CI pós-merge. Evidências na PR #8. Qualquer mudança de head invalida a conferência.

## Rollback

Após eventual squash merge autorizado da PR #8, obter o `merge_commit_sha` efetivo e confirmar sua presença em `main`. Abrir um novo PR revisado para reverter esse commit de squash por SHA. O SHA do head da branch não substitui o SHA criado pelo squash merge. Não reescrever histórico nem usar force-push.
