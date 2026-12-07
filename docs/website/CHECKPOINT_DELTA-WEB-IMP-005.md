# Checkpoint Delta — WEB-IMP-005 (proposto)

Promotion status: PROPOSED
Work Order: `docs/website/work-orders/WEB-IMP-005.md` (AUTHORIZED, versionada na branch)

Base autorizada: `a4071d61be1edd12dbfe87f0e1e6260d27898886`; árvore `01ef3296fc95c860e59baa0199c0377f95fefff5` (conforme corpo da PR #17, a revalidar por `git rev-parse BASE^{tree}`). Branch: `work/WEB-IMP-005`. PR #17 (draft). Head no momento da escrita deste Delta: `80c7b888973d8759d97ca3bfb09be4e90d4a143b` (commit "docs(website): [WEB-IMP-005] registrar WO-005 autorizada no índice", 07/12/2026 19:09:12Z). Árvore do head: a revalidar por `git rev-parse HEAD^{tree}` na revalidação do head final.

## Aceite do proprietário — 07/12/2026 16:24 -03 (verbatim)

O proprietário Clayton aceitou por escrito, em 07/12/2026 às 16:24 -03, com as palavras exatas:

> "Aceito sim pode continuar"

Decisões que esse aceite cobre, conforme registrado pelo coordenador:

1. Head `80c7b888973d8759d97ca3bfb09be4e90d4a143b` **ACEITO explicitamente**.
2. Exceção de AC03 (leitor de tela) **CONFIRMADA** — o ensaio real continua devido como débito, mas não trava mais o merge.
3. R1 (risco WOFF2): **ACEITE EXPRESSO POR ESCRITO do risco residual** — não é preciso o incremento C2-004 para destravar.
4. Advisory LOW `minimatch@11.0.9`: fica como **DÉBITO REGISTRADO**, não trava o merge (atualização para 11.0.10 pode ir numa PR própria depois).

**Atenção — o aceite não transfere entre heads.** Escrever este Delta 005 na branch cria um novo head. O aceite acima cobre o head `80c7b888`; o head final resultante desta escrita **não tem aceite** até que o proprietário o aceite explicitamente citando o SHA exato. O merge **não pode** prosseguir sem o aceite desse head final. Registrar o SHA do novo head e devolvê-lo para novo aceite é passo obrigatório da sequência.

Autorização anterior (mantida no registro): Clayton, 07/12/2026 às 16:02 -03, palavras exatas: "Aprovo tudo pode fazer" — autorizou a WO-005 e o aceite do head `1b9b6665ba9aed51f79e4abd4a7f9debecfeeb3a`. Essa autorização **não** autoriza merge, deploy, publicação comercial, promoção de checkpoint ou WEB-IMP-006.

## Escopo técnico proposto

- Preview local do cardápio por loopback (`127.0.0.1:4318/cardapio`), identificado na interface como preview, sem exposição no export público: listagem por categoria, detalhe de produto, seleção explícita de volume quando houver vários volumes, e simulação de canal após variante elegível resolvida. A política de elegibilidade de canais é exercitada com dados sintéticos no harness; o HTML recebe somente IDs e rótulos. Nenhum canal real, destino, pedido ou pagamento.
- Fluxo de volume e canal: ao trocar de volume, solicitar nova confirmação antes de exibir canais; parâmetros repetidos de volume ou canal levam ao estado inválido; recuperação por teclado do único volume disponível quando a seleção da URL é inválida, com mensagens de erro como alvos de foco e próximo Tab nas opções de correção. A categoria da listagem acompanha o produto na confirmação de volume e canal, na recuperação de seleção e no link de retorno; categoria duplicada ou incompatível retorna à listagem geral.
- Fronteira HTTP do preview: o servidor local atende cardápio, detalhes e folha de estilos, com redirecionamento da raiz; outros caminhos recebem HTTP 404 sem corpo; métodos fora de GET/HEAD recebem 405; host deve corresponder ao loopback; CORS e WebSocket desativados no harness. O export público continua sem `/cardapio`, sem detalhe sintético e sem `/sitemap.xml` (HTTP 404 para esses caminhos no export).
- Metadados e SEO do preview: título e descrição por página, noindex/nofollow, HTTP 404 real para slug ausente. Sem canonical e sem sitemap enquanto o domínio não estiver confirmado. Nenhum destino real, nenhum link externo, nenhuma meta comercial.
- Preservar build imutável e validação real `bootstrapStatus` de PRE_LAUNCH não comercial. Domínio, snapshot, política de destinos, manifesto e next.config preservados; nenhum fallback de compra, modo elevado por cliente, fixture em bundle, produto/canal visível no export, preço, link marketplace/social ou CTA de pedido. 404 real no export, retorno ao início, metadata noindex/nofollow e sem canonical inventado, lang pt-BR. Matriz 24/24 preservada. V01–V04 preservados.
- WO-005 completa versionada na branch (commit `c294e2ad953db06bdbd26da5a12187e518a376d2`, blob `bca3ebd5…`, 29.641 bytes); índice de Work Orders atualizado no commit `80c7b888973d8759d97ca3bfb09be4e90d4a143b` (1 linha em `docs/website/work-orders/README.md`).

## Correções por head, com CI runs e manifestos A/B

| Head | Correção | CI run (4/4 success) | Manifesto A/B (34 arquivos) |
|---|---|---|---|
| `c50cea5` | Preview local inicial (listagem, detalhe, volume, canais simulados, metadados) | 47518510615 | SHA-256 `0108ac13…` (export 1.531.205 bytes); rebuild `2aa8d192…` |
| `74b42c69` | Fronteira HTTP restrita (404 sem corpo, 405, loopback, sem CORS/WebSocket) | 47550836544 | SHA-256 `7b1349ee…` (local) / `ced400d2…` (CI, 1.531.334 bytes) |
| `2c15d08` | Fluxo de volume e canal (nova confirmação ao trocar de volume; estado inválido em parâmetros repetidos) | 47641983181 | SHA-256 `0e24cc38…` (1.531.334 bytes) |
| `70c60e4` | Recuperação por teclado (volume único quando a seleção da URL é inválida; erros como alvos de foco) | 47650271929 | SHA-256 `05c11b70…` (1.531.334 bytes) |
| `1b9b666` | Preservação da categoria na navegação (confirmação, recuperação e retorno) | 47670601976 | SHA-256 `6e69acfe…` (1.531.334 bytes) |
| `80c7b888` | Documentação autorizada: WO-005 completa + índice (nenhuma mudança de código) | 47899031875 | Sem rebuild — só documentação |

Validação local registrada no corpo da PR #17 para os heads acima (executor, antes desta escrita): lint, typecheck, 115 Vitest, 10–13 Playwright do preview, 17 E2E do export, 168 testes Python, guard, `git diff --check`, audit/peers/licenças (207 pacotes, 10 categorias), dois builds com manifestos idênticos na mesma plataforma. Revalidação local do head final (após este Delta) está pendente — a execução local neste ambiente está bloqueada por checagem de segurança (execution-risk check sobre conteúdo clonado); registrar o bloqueio e o que foi validado via CI, sem declarar PASS sem evidência.

## Matriz de teclado, foco, reflow e zoom

| Verificação | Esperado | Observado (histórico registrado no corpo da PR #17) |
|---|---|---|
| Teclado — preview | Tab, setas, Enter; grupos de radios com rótulos e valores selecionados expostos na árvore de acessibilidade | Chromium passou a jornada; árvore expôs os grupos de radios |
| Foco | Foco transferido ao resumo após cada confirmação; erros como alvos de foco; próximo Tab nas opções de correção | Coberto por Playwright do preview (10–13 testes por head) |
| Reflow | Sem rolagem horizontal em 320/375/768/1024/1440 CSS px | Verificado em listagem, produto e 404 |
| Zoom real | 100%/200%/400% (DPR 1/2/4) em listagem, produto e 404 | Passou em sessão anterior (Chromium, `chrome.tabs.setZoom`); não reexecutado nesta escrita |
| Leitor de tela real | Ensaio com NVDA/VoiceOver e roteiro registrado | **NÃO executado — ver AC03 abaixo** |

## Inventário de fixtures sintéticas

Todas as fixtures do preview são sintéticas, com origem sintética explícita e rótulo de teste, confinadas ao harness (`tests/`); somente IDs e rótulos chegam ao HTML do preview; nenhuma fixture entra no bundle do export; nenhum preço, foto real, destino real, endereço ou contato em código, teste ou documento desta WO. Qualquer fixture que replique item real do PDF oficial é marcada como sintética e não pode ser lida como homologação do item.

## Divergências de catálogo — PDF oficial ↔ PRODUCT_CATALOG.md (decisão pendente)

Fonte canônica de trabalho: PDF oficial enviado pelo Clayton em 2026-12-07 (`CARDAPIO-GOODZ.md`): copos **300/500/700 ml** (não 330/550/770), clássicos Original/Love/Paçoca Crush/Tropical, especiais Supreme/Cookies, açaí puro, combos Duo Mini 2x300 / Date 2x500 / Family 4x300, **sem preços**. O `docs/03-menu/PRODUCT_CATALOG.md` é planejamento PRELIMINAR — NÃO LIBERADO PARA PRODUÇÃO — e diverge do PDF:

1. Volumes: catálogo lista 300/500/700/**1.000 ml**; o PDF tem apenas 300/500/700 ml. O volume de 1.000 ml NÃO entra no preview nem em nenhuma superfície pública até homologação expressa.
2. My Way / Monte seu açaí: catálogo prevê limites de clássicos inclusos 3/4/5/**7**; o PDF prevê **3/4/5**. O preview usa somente 3/4/5 e somente como dado sintético.
3. Clássicos vs. especiais: o catálogo lista seis "produtos autorais" sem distinção; o PDF separa **clássicos** (Original, Love, Paçoca Crush, Tropical) de **especiais** (Supreme, Cookies). A distinção do PDF é a canônica para qualquer superfície futura.
4. Combos: o catálogo registra cinco combos (Duo Mini, Date, Family + **Big Double, Share Plus** futuros); o PDF traz apenas Duo Mini, Date e Family. Big Double e Share Plus NÃO entram no preview nem em superfície pública até homologação.
5. Contagem de SKUs: "32 SKUs individuais e cinco combos" vêm das planilhas Fichas Técnicas/Finance v1.0, PRELIMINARES, não do PDF. O PDF não enumera SKUs nem traz preços. O preview NÃO representa os 32 SKUs.
6. Adicionais e alergênicos: o PDF lista adicionais (frutas, crocantes, doces, cremes premium) e alerta de alergênicos (leite, amendoim, avelã, trigo); o catálogo planejado não os enumera nem os valida. Qualquer superfície futura deve usar a lista do PDF e o alerta, após homologação.

A homologação do mapeamento PDF ↔ catálogo planejado é decisão do proprietário e fica fora desta WO. Este Delta não resolve as divergências — apenas as documenta e trava.

## Critérios de aceite AC01–AC07

- AC01 — PASS: Context Lock integral na base e fingerprints revalidados pelo executor nos heads anteriores (10/10); WO completa versionada antes de código (substituindo o stub); base `a4071d61` e head reconciliados; revalidação do head final após este Delta pendente.
- AC02 — PASS: dados sintéticos identificados e confinados ao harness; somente IDs e rótulos no HTML do preview; nenhuma fixture em bundle; nenhum preço, foto, destino, contato ou prazo real em código, teste ou documento desta WO; divergências de catálogo registradas e travadas acima.
- AC03 — **BLOCKED, com exceção confirmada (não é PASS)**: ensaio com leitor de tela real não executado (Narrador falhou 3x com erro 3 antes de iniciar; ambiente atual sem Chromium/Chrome e sem leitor de tela; execução de conteúdo clonado bloqueada por execution-risk check). Evidência parcial apenas por inspeção estática do código (skip link, landmarks, `nav` com `aria-label`, menu móvel com `aria-expanded`/Escape, hero sem controles, 404 com `h1`, preview com `fieldset`/`legend` e confirmações como alvos de foco, `lang="pt-BR"`). **Exceção confirmada pelo proprietário em 07/12/2026 16:24 -03** — "Aceito sim pode continuar" — o ensaio real **continua devido** como débito e deve ser executado quando houver ambiente adequado (NVDA no Windows, VoiceOver no Mac, ou ensaio remoto guiado com o Clayton). A exceção não equivale a PASS.
- AC04 — PASS: PRE_LAUNCH permanece não comercial; export público sem `/cardapio`, detalhe sintético ou `/sitemap.xml` (HTTP 404); preview com noindex/nofollow e sem canonical; fronteira HTTP verificada; matriz 24/24 preservada.
- AC05 — PASS com limite explícito: metadados por página verificados; aceite visual do proprietário registrado em 07/12/2026 16:02 -03 ("Aprovo tudo pode fazer"), com o limite explícito de que **não houve comparação lado a lado nem comparação pixel a pixel** (referência master na Library pessoal do proprietário, sem acesso do time; nenhuma captura nova congelada). A referência aprovada representa a home, sem layout de detalhe equivalente.
- AC06 — PASS para a implementação técnica nos heads listados acima (lint, typecheck, testes, export, E2E, auditoria, guard, builds A/B e CI 4/4 por head). Advisory LOW `minimatch@11.0.9` (GHSA-3924-r96c-gp9w, correção indicada 11.0.10): **débito registrado por aceite expresso do proprietário em 07/12/2026 16:24 -03** — "Aceito sim pode continuar" — não trava o merge; a atualização para 11.0.10 pode ir numa PR própria depois. `pnpm audit --json` retorna exit 1 por esse LOW.
- AC07 — PENDENTE de fechamento: mesma branch e PR #17 (draft); Evidence Bundle rastreável; Checkpoint Delta PROPOSED; nenhum HIGH/CRITICAL conhecido; nenhuma publicação/merge/006 até aqui; Issue #11 (dependência da #12) aberta — ver seção C2/D abaixo.

## C2/D de WEB-IMP-004 e Issue #11

Parecer de fechamento C2/D publicado na issue #11 em 07/12/2026 (comentário 7493479082): **APROVADO COM RESSALVAS — a Fase D NÃO é declarada concluída integralmente.**

- C2-001 (manifesto, guard e build): APROVADO. C2-002 (preflight OTS): APROVADO no escopo sintético. C2-003 (preflight estrutural WOFF2): APROVADO no escopo sintético.
- Admissão por arquivo: 5 WebP + wordmark SVG + OFL.txt admitidos; 4 faces Lato WOFF2 admitidas **com ressalva R1** (falta decodificação independente + equivalência semântica após OTS sobre os bytes reais; todo OTS evidenciado rodou sobre corpus sintético; não existe C2-004).
- **R1 — RESOLVIDA POR ACEITE EXPRESSO POR ESCRITO DO RISCO RESIDUAL:** o proprietário aceitou expressamente o risco residual WOFF2 em 07/12/2026 16:24 -03 — "Aceito sim pode continuar" — e o incremento C2-004 **não** é necessário para destravar o merge. A Fase D segue formalmente não concluída; o risco residual fica registrado como aceito pelo proprietário.
- R2: AC03 BLOCKED — fora do escopo C2/D; exceção confirmada pelo proprietário (ver AC03 acima); ensaio real continua devido.
- R3: aceite visual AC05 sem comparação lado a lado/pixel a pixel (limite explícito registrado).
- R4: divergência MIT/Apache (Windows MIT 161 / Apache-2.0 20; Ubuntu MIT 160 / Apache-2.0 21; total 207 em ambos) — pendência menor, reconciliação futura; não afeta os 10 assets.
- R5: encerramento da espera por CD02 sem ordem escrita localizada (03/12/2026) — o encerramento operacional apoia-se no follow-up único definido pelo próprio parecer de CD02 + entrega + registro de recebimento; o registro deve ser corrigido nesses termos ou a ordem anexada. Residual: regressão Windows do advisory não homologada.
- Checkpoint Delta 004 permanece **PROPOSED**; este parecer não o promove. Nada neste parecer autoriza merge da PR #17, deploy ou promoção de checkpoint por si só — o merge depende da sequência de gates registrada neste Delta.

## Fica PROPOSED (não promovido)

O checkpoint em si; V05; qualquer afirmação de catálogo real; canonical/sitemap; domínio; liberação comercial; promoção do Checkpoint Delta 004 (depende do fechamento da issue #11).

## Riscos e parada

Riscos restantes: leitor de tela e zoom real sem validação manual (ensaio devido como débito); V05 bloqueado por ausência de conteúdo homologado; issue #11 aberta; advisory LOW `minimatch` como débito registrado; `noindex` não é controle de acesso; divergência MIT/Apache pendente de reconciliação; ordem escrita de encerramento de CD02 não localizada. Hashes comprovam integridade dos bytes, não aprovação comercial. **Parada:** sem aceite explícito do proprietário do head final resultante desta escrita, o merge não prossegue; sem o fechamento protegido da issue #11, a dependência formal da Issue #12 não está satisfeita.

## Rollback

Não houve merge. Após eventual squash merge autorizado, confirmar o `merge_commit_sha` efetivo em `main` e abrir um novo PR de revert contra esse SHA; o head da branch não substitui o commit de squash. Nunca reescrever histórico ou usar force-push. Parar nesta PR e aguardar reauditoria; não iniciar WEB-IMP-006 antes do merge.
