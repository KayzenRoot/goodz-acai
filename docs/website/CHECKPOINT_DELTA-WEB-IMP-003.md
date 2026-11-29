# Checkpoint Delta — WEB-IMP-003 (proposta do executor)

Estado: **PROPOSTO**; aguardando auditoria separada e aceite explícito do proprietário no head efetivo. Este delta não promove V03 nem altera o Checkpoint digital ou empresarial.

Promotion status: PROPOSED
Work Order: `docs/website/work-orders/WEB-IMP-003.md`
Correction Deltas: [AUD-IMP003-01 a AUD-IMP003-04](https://github.com/KayzenRoot/goodz-acai/pull/8#issuecomment-7261179605) e [AUD-IMP003-05 a AUD-IMP003-06](https://github.com/KayzenRoot/goodz-acai/pull/8#issuecomment-7263026381)
Repositório: KayzenRoot/goodz-acai
Branch / PR: `work/WEB-IMP-003` / [PR #8](https://github.com/KayzenRoot/goodz-acai/pull/8), draft
Base autorizada: `542cfb10a5882255ec41b15a28ff07fc0606dd5e`
Head auditado com findings: `b41d4badf41704c0833de846a0488947e368c135`
Head corrigido: SHA publicado registrado no Evidence Bundle desta execução
Risco reavaliado desta correção: ELEVATED, pois altera a fronteira de autorização do domínio; o risco do Work Order original era STANDARD.

## Correction Delta 02 — proposta de fechamento dos findings 05 e 06

- **AUD-IMP003-05:** `PublicationAllowlistEntrySchema` espelha a forma do manifesto exigida pelo guard Python. As referências de `metadata_review` e `authorization` são objetos estritos com `reference` e SHA-256; campos de metadados, path SVG, tamanho, MIME, digest, âncoras e extensão ambígua seguem limites estruturais correspondentes. Testes Vitest chamam o `validate_allowlist` real usando os mesmos bytes/objetos sintéticos aceitos pelo schema e negativos para formatos legados, referências, hashes, metadados, path, tipo, tamanho, bytes e registros divergentes. O schema TS não verifica bytes/registros/licenças nem prova autorização; a allowlist real continua vazia e o guard permanece canônico.
- **AUD-IMP003-06:** `PUBLICATION_POLICY.md` declara a exceção exata `tests/export-fixture-markers.json`. Outros JSON sob `tests/` continuam proibidos pelo `KNOWN_JSON` fechado em `scripts/validate_source_pack.py`; o guard não foi ampliado. README e DATA_MODEL explicam a divisão entre parse estrutural TS e verificação efetiva Python.
- **Evidência:** hashes de manifesto A/B, contagens dos testes, Context Lock e CI remoto do novo head constam no Evidence Bundle da PR #8. Esta proposta permanece aguardando auditoria separada; não altera checkpoint nem a allowlist.

## Resposta proposta aos findings

- **AUD-IMP003-01:** candidato e `TrustedAuthorizationSnapshot` agora são argumentos separados. Snapshot de conteúdo compara a lista completa de produtos por serialização canônica determinística, com chaves ordenadas e ordem de arrays preservada. Cada homologação aprovada inclui o espelho exato de produto/variante com composição, alergênicos, SKU, `productId`, volume e assets. Gates operacionais e comerciais são campos obrigatórios de uma entrada separada, com estado e escopo de release/versão; incluem delivery e atendimento. O Source Pack real mantém ambos os snapshots sem evidência (`null`); nenhuma aprovação real foi criada. Referências e comparação de conteúdo são controles de consistência, não autenticação do proprietário.
- **AUD-IMP003-02:** a view do contexto contém apenas modo, estado, motivo e produtos projetados; canais/destinos ficam na estrutura privada da resolução. O handle registrado em `WeakMap` é congelado profundamente e somente ele é aceito pelos resolvers públicos de ação. Cópias e objetos fabricados falham fechado; o candidato original pode ser alterado depois sem modificar a resolução já validada. Isso não oferece isolamento contra código hostil no mesmo runtime nem controle de acesso do host.
- **AUD-IMP003-03:** `tests/export-fixture-markers.json` é importado pelas fixtures TypeScript reais e lido pelo auditor Python. O scan verifica sentinela, IDs/prefixos, SKU, slugs, textos, alergênicos e hosts `.invalid`; testes negativos cobrem cada marcador compartilhado e vazamento parcial sem sentinela principal. A auditoria é uma defesa por marcadores e heurísticas, não prova absoluta de ausência de todo conteúdo privado.
- **AUD-IMP003-04:** README digital e este delta apontam para PR #8. O modelo documenta que preço é intencionalmente rejeitado por estar fora do schema, que os quatro valores de volume suportados são parâmetros do contrato para variantes individuais sem homologar produto algum, e que volume/montagem de combos My Way/Together permanecem pendentes. A matriz de 24 casos e o Evidence Bundle acompanham a PR #8.

## Escopo que permanece proposto

- Registrar apenas os módulos puros de catálogo, política de lançamento e canais, contratos estritos, snapshot de autorização separado, comparação de conteúdo, gates explícitos e proteção runtime da resolução.
- Preservar `PRE_LAUNCH` real com catálogo, canais, destinos, autorizações e allowlist vazios; sem produtos, preços, SKUs, homologações, URLs ou assets comerciais.
- Manter bootstrap, export estático e 404 HTTP. Não declarar checkout, rotas de catálogo, homologação, ownership, operação ou venda como implementados/testados.
- Manter V03 pendente de auditoria independente e aceite explícito. Este delta não altera checkpoint nem autoriza WEB-IMP-004.

## Condições de fechamento futuro

Conferir o head e o diff/bytes dos commits, 26 fingerprints, todos os checks remotos, manifestos dos builds e evidências AC01–AC07; realizar nova auditoria independente e obter aceite explícito do proprietário no mesmo head. Qualquer commit posterior invalida essa conferência. Somente autorização própria poderá iniciar proposta de promoção com hashes de checkpoint consistentes.

## Rollback

Após eventual squash merge autorizado da PR #8, obter o `merge_commit_sha` efetivo e confirmar sua presença em `main`. Abrir um novo PR revisado para reverter esse commit de squash por SHA. O SHA do head da branch não substitui o SHA criado pelo squash merge. Não reescrever histórico nem usar force-push.
