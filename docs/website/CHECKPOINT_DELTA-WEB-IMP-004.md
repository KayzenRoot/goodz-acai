# Checkpoint Delta — WEB-IMP-004 (proposto)

Promotion status: PROPOSED
Previous checkpoint SHA-256: `3bcd61d76015d7180bb558493564a61ae156f8f9bb392629376c3e9644a088f7`
Candidate checkpoint SHA-256: `3bcd61d76015d7180bb558493564a61ae156f8f9bb392629376c3e9644a088f7`
Work Order: `docs/website/work-orders/WEB-IMP-004.md`

Base autorizada: `b2212387ff50b47eaf390a18cb4fe55bbe0fddff`; árvore `c5e23b6b9418dd60f9eb20999933e32595d98cc9`. Branch: `work/WEB-IMP-004`. O corpo original da Issue #9, antes dos adendos autorizados, tinha 23.091 bytes e SHA-256 `645bbaddfd76676a393973ad62643bab45f8e924c67f3abbafadee7986b338a3`, verificados na recuperação. O Work Order versionado, incluindo os adendos autorizados, tem 24.627 bytes e SHA-256 `37a4dbd7e7797c1bac6a45824bc2157ade04abb1a0b202f61a6c954641cf82b0`. Context Lock da base revalidado: 52/52 fingerprints, zero divergências. Os bytes do checkpoint digital permanecem iguais à base.

## Escopo técnico proposto

- Manter os tokens oficiais e o fallback local `system-ui`, sem novas dependências.
- Implementar shell institucional server-side, navegação local, skip link, Home PRE_LAUNCH, footer e 404 real.
- Manter árvore e destinos do export fechados, scanner de conteúdo, Publication Guard, workflow e allowlist comercial vazia. O adendo autorizado para os assets institucionais inclui o manifesto tipado (`src/domain/contracts.ts`), sua validação na configuração PRE_LAUNCH (`src/content/release.ts`) e a chamada do Guard na fronteira efetiva de build (`next.config.ts`). O auditor mantém `tabindex="-1"` restrito a `main#main-content` e permite somente o disclosure móvel fechado de forma estrita, com botão nomeado `type=button`, estado válido, alvo `nav` único e estado `hidden` coerente; os negativos existentes permanecem.
- Preservar o modo fail-closed, V01–V03 e o comportamento não comercial.

## Correções AUD-IMP004-01 e AUD-IMP004-02

- AUD-IMP004-01: substituído o contorno `currentColor` por dois anéis tokenizados: Deep Plum interno e Cream externo. Home e 404 tornam `main` foco programático; o skip link chega ao conteúdo. Cobertura determinística mede tokens e contraste; Playwright mede cores computadas, contorno, sombra, contexto adjacente, ordem de teclado e obstrução em todos os links da Home e da 404.
- AUD-IMP004-02: esta delta removeu a duplicação do heading de critérios e acrescentou matrizes de fidelidade por seção, inventário dos slots visuais, gates de licença/validação/autorização, contraste, teclado, reflow e limitações manuais. O Evidence Bundle da PR registra cada captura com metadados e hash individual. Nenhum asset, captura ou digest privado foi adicionado ao Git.
- AUD-IMP004-03: tokenizados largura (2px), offset (4px), extensão externa (6px) e folga da viewport (4px). O skip link considera safe area no topo/esquerda e sua caixa, sombra e contorno ficam inteiramente fora da viewport enquanto sem foco. E2E mede os limites externos nos cinco viewports da Home e da 404, com Tab, Enter e hit-test; validação em hardware com recortes continua pendente.

## Complemento visual — navegação móvel

Risco reclassificado para ELEVATED porque o auditor fechado agora aceita um padrão interativo limitado. O botão CSS mede 44×44 px; o `nav` mantém os links fora da ordem de foco quando fechado e Escape fecha o menu e devolve foco ao botão. Testes negativos cobrem tipo de botão, nome, estado, atributo adicional, referência ausente/incorreta, alvo que não é `nav` e incompatibilidade entre estado e `hidden`. Os números de testes deste registro são históricos; os resultados do head final são registrados na atualização abaixo.

## Correção do hero PRE_LAUNCH

No complemento de 04/12/2026, removi o link “Sobre o lançamento” e o gradiente radial CSS. O hero mantém o slogan canônico, aviso factual, legenda PRE_LAUNCH e a imagem conceitual autorizada `goodz-urban-hero.webp`; não há CTA. O aviso mantém uma coluna até 1023 px e passa a duas colunas em 1024 px. O E2E exige ausência de links/controles no hero e confere título, aviso e âncoras locais.

## Complemento de fronteira comercial e assets autorizados

A revisão removeu as seções “Cardápio em preparação” e “Como pedir”, seus textos de etapas e todos os links correspondentes. Elas sugeriam uma jornada comercial, apesar dos avisos PRE_LAUNCH. Cabeçalho, navegação móvel e rodapé apontam apenas para Início, Destaques visuais e Sobre a GOODZ. O E2E passou a exigir a ausência dos rótulos de cardápio/pedido e destinos locais válidos.

O proprietário autorizou expressamente os cinco WebP conceituais do manifesto, o wordmark SVG e as quatro faces Lato WOFF2 identificadas pelos hashes nesta resposta, para uso institucional em PRE_LAUNCH. O aviso OFL 1.1 acompanha as fontes. Esses dez arquivos são os únicos assets usados; não representam itens comerciais homologados. A allowlist comercial permanece vazia.

## Matriz visual por seção

| Seção/estado da referência | Observado no shell PRE_LAUNCH | Omissão e justificativa |
|---|---|---|
| Cabeçalho desktop | Wordmark SVG oficial e âncoras locais para Início, Destaques visuais e Sobre a GOODZ | Canais, redes e destinos comerciais omitidos. |
| Cabeçalho mobile | Wordmark e disclosure acessível de âncoras locais; botão de 44×44 px, Escape fecha e devolve foco | Sem ícone externo ou destinos comerciais; componente cliente limitado à navegação. |
| Hero | Imagem conceitual autorizada, slogan canônico e aviso factual PRE_LAUNCH, sem CTA | A composição não apresenta oferta, composição de produto ou disponibilidade. |
| Destaques visuais | Três estudos conceituais WebP autorizados em cards Cream | Não são produtos, variantes, categorias nem ofertas. |
| Categorias e cardápio | Omissos | Conteúdo comercial não homologado; a navegação não promete cardápio. |
| Sobre GOODZ e mural | Mural conceitual autorizado com texto factual sobre estudos visuais | Sem história, alegação ou informação comercial. |
| Pedido e canais | Omissos, sem seção ou destino | Nenhum fluxo de pedido é apresentado ou habilitado. |
| Rodapé | Wordmark SVG, slogan canônico e âncoras institucionais locais | Redes, contatos e destinos comerciais omitidos. |
| Tipografia | Quatro fontes Lato locais com aviso SIL OFL 1.1 preservado | Sem carregamento remoto. |

## Inventário dos assets necessários à fidelidade

O pacote local e o JPEG correspondem aos bytes fixados no Work Order. CRC passou; 134/134 registros do manifesto raiz e 129/129 registros centrais foram conferidos. Os hashes dos dez assets publicados são mantidos no manifesto versionado e conferidos pelo validador efetivo do build. A licença SIL OFL 1.1 e seu aviso acompanham as fontes. A autorização não homologa produtos nem destinos comerciais.

| Slot | Formato, origem e metadados confirmados | Hash e licença | Validação/autorização necessária | Adequação ao PRE_LAUNCH |
|---|---|---|---|---|
| Wordmark GOODZ | SVG `public/brand/goodz-wordmark.svg`, derivado do master institucional conforme o registro de origem do manifesto | Hash, origem, revisão e autorização no `INSTITUTIONAL_ASSET_MANIFEST.json`; uso web institucional autorizado pelo proprietário | Validador estrutural existente e auditoria do export; integrado ao cabeçalho e rodapé | Publicado como marca institucional, não como selo de produto. |
| Lato corpo e títulos | WOFF2 Regular, Bold, Black e Black Italic da distribuição web Lato2OFLWeb; `public/fonts/OFL.txt` acompanha os arquivos | Hashes e origem no manifesto; SIL OFL 1.1 preservada | Validador institucional e auditoria de export; arquivos locais, sem fonte externa | Tipografia local usada no shell. |
| Cinco WebP institucionais | Hero, três estudos visuais e mural (`public/brand/*.webp`) | Hashes, revisão e autorização individual no manifesto; autorização do proprietário para estes bytes | Validador WebP, dimensões, auditor de export e revisão visual; sem gerar variações | Usados somente como arte conceitual. Não atestam produto ou oferta. |
| Demais candidatos do pacote | Grafismos, ícones e outros formatos não listados entre os dez arquivos autorizados | Licença/publicação não comprovadas para este uso | Exigem decisão, revisão, validação, autorização específica e alteração de escopo antes de qualquer uso | Não importados nem usados. |

**Gate de publicação comum:** a allowlist de produtos/canais comerciais continua vazia. Os dez assets institucionais autorizados constam no manifesto não comercial e são validados separadamente pelo fluxo institucional. Alterar o Publication Guard, introduzir outros formatos ou publicar qualquer outro asset permanece fora do escopo. Hash não substitui autorização, nem transforma arte conceitual em conteúdo comercial.

## Matriz de teclado, foco, contraste e reflow

| Verificação | Esperado | Observado após correção |
|---|---|---|
| Link de salto — Home e 404 | Primeiro na ordem de Tab; alvo `main` recebe foco; Tab seguinte não retorna ao header | Playwright confere foco do destino e ausência de foco no header. |
| Navegação Home — Início, Destaques visuais e Sobre a GOODZ | Links visíveis focáveis, foco visível e âncoras válidas; links do menu móvel fechado não entram na sequência | Percorridos com Tab; âncoras e estados do menu são cobertos pela suíte E2E. |
| Links 404 — marca e Voltar ao início | Ordem de Tab coerente; retorno por Enter para `/` | Percorridos por teclado; navegação de retorno e Home conferidas. |
| Anel em Berry | Cream externo ≥3:1 no fundo adjacente | Cream/Berry = 12,68:1; Deep Plum/Berry = 1,249:1 isoladamente (reprovado), por isso o indicador é duplo. |
| Anel em Lime/Cream | Deep Plum interno ≥3:1 | Deep Plum/Lime = 15,57:1; Deep Plum/Cream = 15,83:1. Cream sozinho em Lime/Cream reprova. |
| Skip link — anel externo | Anel escondido integralmente antes do foco; `Tab` o revela e `Enter` leva ao `main`; sem clipping e com distância externa mínima de 4px | Playwright mede os limites incluindo offset+largura (6px) e hit-test em Home/404 nos cinco viewports 320/375/768/1024/1440 CSS px. |
| Links e controles em 320 e 1440 CSS px | Foco dentro da viewport, controle não coberto, anéis computados e contraste ≥3:1 no contexto | Cada link visível da Home e da 404 e o botão móvel em 320 px são percorridos por teclado; links do menu fechado não entram na sequência. |
| Reflow | Sem overflow nas larguras 320/375/768/1024/1440 | Suíte E2E percorre as cinco larguras nas páginas Home e 404; relatório registra por largura. |
| Zoom real e leitor de tela | Verificação manual em browser e leitor de tela | Não executados nesta correção; permanecem pendentes, sem PASS atribuído. 320 CSS px é apenas largura equivalente de reflow, não simulação declarada de zoom do navegador. |

## Evidência final e critérios

O comentário de evidências anterior na [PR #10](https://github.com/KayzenRoot/goodz-acai/pull/10) e as 20 capturas do head 62df são históricos. O candidato técnico `d61c972bf5b163134742624d407ffbad79687d56` passou no [CI run 47412732984](https://github.com/KayzenRoot/goodz-acai/actions/runs/47412732984); o Evidence Bundle atualizado da PR registra o head final, os hashes dos manifestos e o run que validar esta revisão documental. Capturas e seus bytes permanecem fora do Git público.

- AC01 — PASS: base `b2212387ff50b47eaf390a18cb4fe55bbe0fddff`, árvore `c5e23b6b9418dd60f9eb20999933e32595d98cc9`, Context Lock 52/52, Work Order íntegro e preflight anterior preservado.
- AC02 — PASS local: tokens oficiais, fallback tipográfico local, nenhuma dependência nova; contrastes medidos conforme a matriz acima.
- AC03 — BLOCKED para fechamento completo: semântica, foco/teclado, 404 e reflow automatizados passaram; E2E cobre cinco larguras. Zoom real e leitor de tela não foram avaliados manualmente.
- AC04 — PASS local: PRE_LAUNCH continua fail-closed, export fechado sem fixtures ou conteúdo comercial, e matriz automatizada preserva 24/24 combinações. O auditor do export e os hashes finais constarão no Evidence Bundle do head publicado.
- AC05 — BLOCKED: o shell usa os dez assets institucionais autorizados e registra as omissões; catálogo e canais da referência seguem omitidos sem dados homologados. Comparação visual por viewport e aceite do proprietário ainda são gates de fechamento.
- AC06 — PASS para a implementação técnica no candidato `d61c972`: lint, typecheck, testes, export, E2E, auditoria, guard, builds A/B e OTS real passaram no CI run 47412732984. O commit desta atualização é documental; o Evidence Bundle da PR vincula os resultados e manifestos ao head final desta proposta.
- AC07 — PASS para os atos do executor: mesma branch e PR #10 aberta; está fora de draft conforme autorização expressa do proprietário; allowlist comercial vazia, Publication Guard preservado, Checkpoint Delta PROPOSED, sem site release, merge, deploy, promoção ou WEB-IMP-005. Assets institucionais foram publicados sob autorização expressa. Auditoria independente permanece pendente.

## Riscos e parada

Riscos restantes: leitor de tela e zoom real sem validação manual; V04 bloqueado por ausência de conteúdo comercial homologado para representar a referência e aceite visual do proprietário; auditor de export é estrutural e exige revisão independente; `noindex` não é controle de acesso; divergência de um registro MIT/Apache entre inventários Windows/Ubuntu permanece para reconciliação. Hashes comprovam integridade dos bytes, não aprovação comercial.

## Rollback

Não houve merge. Após eventual squash merge autorizado por auditoria e aceite, confirmar o `merge_commit_sha` efetivo em `main` e abrir um novo PR de revert contra esse SHA; o head da branch não substitui o commit de squash. Nunca reescrever histórico ou usar force-push. Parar nesta PR e aguardar reauditoria; não iniciar WEB-IMP-005.
