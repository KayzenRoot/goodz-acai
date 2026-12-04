# Checkpoint Delta — WEB-IMP-004 (proposto)

Promotion status: PROPOSED
Previous checkpoint SHA-256: `3bcd61d76015d7180bb558493564a61ae156f8f9bb392629376c3e9644a088f7`
Candidate checkpoint SHA-256: `3bcd61d76015d7180bb558493564a61ae156f8f9bb392629376c3e9644a088f7`
Work Order: `docs/website/work-orders/WEB-IMP-004.md`

Base autorizada: `b2212387ff50b47eaf390a18cb4fe55bbe0fddff`; árvore `c5e23b6b9418dd60f9eb20999933e32595d98cc9`. Branch: `work/WEB-IMP-004`. Work Order: 23.091 bytes, SHA-256 `645bbaddfd76676a393973ad62643bab45f8e924c67f3abbafadee7986b338a3`. Context Lock da base revalidado: 52/52 fingerprints, zero divergências. Os bytes do checkpoint digital permanecem iguais à base.

## Escopo técnico proposto

- Manter os tokens oficiais e o fallback local `system-ui`, sem novas dependências.
- Implementar shell institucional server-side, navegação local, skip link, Home PRE_LAUNCH, footer e 404 real.
- Manter árvore e destinos do export fechados, scanner de conteúdo, Publication Guard, workflow, domínio e allowlist vazia. O auditor mantém `tabindex="-1"` restrito a `main#main-content` e permite somente o disclosure móvel fechado de forma estrita, com botão nomeado `type=button`, estado válido, alvo `nav` único e estado `hidden` coerente; os negativos existentes permanecem.
- Preservar o modo fail-closed, V01–V03 e o comportamento não comercial.

## Correções AUD-IMP004-01 e AUD-IMP004-02

- AUD-IMP004-01: substituído o contorno `currentColor` por dois anéis tokenizados: Deep Plum interno e Cream externo. Home e 404 tornam `main` foco programático; o skip link chega ao conteúdo. Cobertura determinística mede tokens e contraste; Playwright mede cores computadas, contorno, sombra, contexto adjacente, ordem de teclado e obstrução em todos os links da Home e da 404.
- AUD-IMP004-02: esta delta removeu a duplicação do heading de critérios e acrescentou matrizes de fidelidade por seção, inventário dos slots visuais, gates de licença/validação/autorização, contraste, teclado, reflow e limitações manuais. O Evidence Bundle da PR registra cada captura com metadados e hash individual. Nenhum asset, captura ou digest privado foi adicionado ao Git.
- AUD-IMP004-03: tokenizados largura (2px), offset (4px), extensão externa (6px) e folga da viewport (4px). O skip link considera safe area no topo/esquerda e sua caixa, sombra e contorno ficam inteiramente fora da viewport enquanto sem foco. E2E mede os limites externos nos cinco viewports da Home e da 404, com Tab, Enter e hit-test; validação em hardware com recortes continua pendente.

## Complemento visual — navegação móvel

Risco reclassificado para ELEVATED porque o auditor fechado agora aceita um padrão interativo limitado. A alteração não toca o Publication Guard, workflow, allowlist, contratos, conteúdo comercial ou dependências. O botão CSS mede 44×44 px; o `nav` mantém os links fora da ordem de foco quando fechado e Escape fecha o menu e devolve foco ao botão. Testes negativos cobrem tipo de botão, nome, estado, atributo adicional, referência ausente/incorreta, alvo que não é `nav` e incompatibilidade entre estado e `hidden`. Regressão local: Publication Guard PASS, 158 testes Python PASS, 108 Vitest PASS, 10 Playwright PASS, lint/typecheck/build/export audit PASS. Manifestos A/B e CI remoto serão anexados ao Evidence Bundle após o novo head.

## Correção do hero PRE_LAUNCH

No complemento de 04/12/2026, removi o link “Sobre o lançamento”: mesmo apontando para um aviso factual, ele funcionava como CTA e contrariava a restrição de PRE_LAUNCH. As âncoras de navegação institucional permanecem. Também removi o gradiente radial CSS não previsto no Visual Lock; o hero usa somente a superfície Deep Plum tokenizada, sem simular os grafismos cuja licença e autorização de publicação seguem pendentes. O aviso mantém uma coluna até 1023 px e passa a duas colunas em 1024 px, evitando que seu título quebre na faixa tablet. O E2E exige ausência de links e controles no hero, ausência do CTA e de imagem de fundo, título de lançamento em uma linha nos viewports testados e navegação para o aviso pelas âncoras institucionais. Testes e CI deste complemento são registrados no Evidence Bundle do novo head.

## Matriz visual por seção

| Seção/estado da referência | Observado no shell PRE_LAUNCH | Omissão e justificativa |
|---|---|---|
| Cabeçalho desktop: logo, navegação, canais externos | Cabeçalho Berry com GOODZ AÇAÍ em texto e âncoras locais | Logo depende de liberação específica; canais e destinos comerciais estão fora de PRE_LAUNCH e não autorizados. |
| Cabeçalho mobile: logo e menu hambúrguer | Marca textual com botão CSS de 44×44 px e disclosure de âncoras locais; `aria-expanded` sincronizado, links ocultos quando fechado e Escape fecha com retorno de foco ao botão | Não publica ícone ou asset. A navegação usa um componente cliente mínimo; o header e o restante do shell permanecem server-side. Auditor de export aceita somente botão `type=button`, nome, estado e referência válidos a uma `nav` local. |
| Hero: composição urbana, produto, grafismos e CTA | Superfície Berry, slogan canônico e nome em texto | Hero/fundo não publicados por pendência de licença, conteúdo/homologação e allowlist; sem recriar arte ou usar a referência como fundo. CTA omitido por ser não comercial. |
| Destaques do cardápio e categorias | Seção Cream com estado PRE_LAUNCH e aviso factual | Produtos, variantes, categorias, ícones e conteúdo comercial omitidos; não há publicação de catálogo nesta ordem. |
| Sobre GOODZ e mural | Sem seção editorial/mural | Mural é candidato; cenário e conteúdo exigem revisão, além da licença e autorização do asset. |
| Como pedir e canais | Sem fluxo ou destino | Pedido, WhatsApp, iFood e 99Food não são habilitados neste modo nem neste Work Order. |
| Rodapé: logo, slogan, links e redes | Texto GOODZ AÇAÍ em Deep Plum | Logo, redes, contatos e destinos omitidos por falta de liberação/autorização. |
| Tipografia | `system-ui` local | Lato indicado no Visual Lock, mas nenhum arquivo de fonte está no pacote; sem licença/arquivo oficial verificado não é servido nem remoto. |

## Inventário dos assets necessários à fidelidade

O pacote local e o JPEG correspondem aos bytes fixados no Work Order. CRC passou; 134/134 registros do manifesto raiz e 129/129 registros centrais foram conferidos; hashes dos itens relevantes abaixo corresponderam ao manifesto local. Os valores SHA-256 individuais dos assets são evidência privada e ficam omitidos deste delta/PR conforme a fronteira de publicação. O status documental `APPROVED VISUAL REFERENCE` não comprova licença, autorização de publicação, homologação ou entrada na allowlist.

| Slot | Formato, origem e metadados confirmados | Hash e licença | Validação/autorização necessária | Adequação ao PRE_LAUNCH |
|---|---|---|---|---|
| VL-A02 — logo master | SVG/PNG a partir do kit oficial de identidade; PNGs mestres de 2400×1600; variações positiva/negativa, símbolo e favicon. Status `MASTER_PUBLICATION_PENDING`. | Hashes internos verificados; valores omitidos. Licença/origem de publicação pendentes. | Confirmar direito de reprodução/distribuição web e variante exata; validar dimensões, cores/transparência e segurança SVG; autorização explícita do proprietário e entrada individual em allowlist mediante ordem própria. | Marca institucional pode caber no modo após liberação; não foi usada. |
| VL-A03 — títulos | Direção Lato Black Italic 900 e Lato Black 900. Pacote contém especificação, não fonte binária. Origem web oficial/formato ainda não determinado. | Não há hash de arquivo de fonte no pacote; licença/redistribuição pendente. | Obter arquivos oficiais e licença, registrar hashes, weights/estilo/charset, testar render e fallback nos browsers, autorizar publicação individualmente; não usar fonte remota. | Tipografia final pode ser institucional, mas está bloqueada; `system-ui` segue como fallback. |
| VL-A04 — corpo | Direção Lato 400/700. Pacote contém especificação, não fonte binária. | Não há hash de fonte; licença/redistribuição pendente. | Mesmos gates de VL-A03, incluindo leitura, cobertura de glifos e avaliação de layout. | Sem publicação até autorização; fallback local permanece. |
| VL-A05 — hero produto | PNG 1672×941; WebP 1440×810 e 960×540. Status `CANDIDATE_NOT_PUBLIC`; imagem é representação gerada, não foto de produto homologado. | Hashes internos verificados; valores omitidos. Não foi encontrada evidência suficiente de licença/autorização de publicação. | Validar origem e direitos, conteúdo da representação, metadados, dimensões/crop e render; aprovação do asset específico, licença, allowlist e aceite visual. Não inferir produto real/homologação. | Só após autorização e aprovação de conteúdo; não usado no shell. |
| VL-A06 — fundo do hero | Composição urbana integrada ao hero; não é arquivo separado nem tem hash independente. A composição não deve duplicar a coroa. | Vincula-se ao hash interno do composto VL-A05; valor omitido. Licença/autorização seguem pendentes. | Validar composição, contraste, crop, redução responsiva e segurança como parte do composto; aprovação e allowlist específicas. | Nenhum fundo foi publicado; sem simulação CSS ou recriação. |
| VL-A07 — grafismos | SVG: 7 masters `MASTER_PUBLICATION_PENDING` e 5 candidatos `CANDIDATE_NOT_PUBLIC`; dimensões não registradas no manifesto central. Origem declarada nos pacotes de grafismos. | Hashes internos verificados; valores omitidos. Licenças/autorizações individuais pendentes. | Sanitizar e revisar cada SVG (scripts/eventos, recursos externos, referências, CSS, viewBox e tamanho), origem/licença, contraste/decoratividade e autorização/allowlist por arquivo. | Elementos decorativos somente após autorização; nada foi usado. |
| VL-A09 — mural | PNG/WebP: 1536×1024, 1200×600 e 768×384. Status `CANDIDATE_NOT_PUBLIC`; origem declarada no pacote de mural. | Hashes internos verificados; valores omitidos. Direitos e uso editorial pendentes. | Confirmar licença/origem, validar crop/tamanho/responsivo/contraste, aprovar o cenário e conteúdo sem alegações factuais, autorizar o arquivo e allowlist. | Não usado: o cenário conceitual precisa de revisão de conteúdo e não é necessário à mensagem factual do pré-lançamento. |
| VL-A10 — ícones | 24 SVG; status `CANDIDATE_NOT_PUBLIC`; dimensões não registradas no manifesto central. Origem declarada no pacote de iconografia. | Hashes internos verificados; valores omitidos. Licença e publicação pendentes. | Sanitizar cada arquivo; validar desenho, contraste, área de toque, nomes acessíveis ou tratamento decorativo; autorizar individualmente e incluir na allowlist via ordem própria. | Ícones de catálogo/pedido/canais não são adequados ao shell não comercial; nenhum foi usado. |

**Gate de publicação comum:** a allowlist continua vazia. Alterar allowlist, guard, formatos ou manifesto é fora desta correção; cada uso requer autorização específica e Work Order próprio. Validação de hash não substitui licença, homologação ou aprovação de conteúdo.

## Matriz de teclado, foco, contraste e reflow

| Verificação | Esperado | Observado após correção |
|---|---|---|
| Link de salto — Home e 404 | Primeiro na ordem de Tab; alvo `main` recebe foco; Tab seguinte não retorna ao header | Playwright confere foco do destino e ausência de foco no header. |
| Links Home — Início e Pré-lançamento | Todos focáveis, foco visível e âncora única válida | Percorridos com Tab e inspecionados por CSS computado e hit-test. |
| Links 404 — marca e Voltar ao início | Ordem de Tab coerente; retorno por Enter para `/` | Percorridos por teclado; navegação de retorno e Home conferidas. |
| Anel em Berry | Cream externo ≥3:1 no fundo adjacente | Cream/Berry = 12,68:1; Deep Plum/Berry = 1,249:1 isoladamente (reprovado), por isso o indicador é duplo. |
| Anel em Lime/Cream | Deep Plum interno ≥3:1 | Deep Plum/Lime = 15,57:1; Deep Plum/Cream = 15,83:1. Cream sozinho em Lime/Cream reprova. |
| Skip link — anel externo | Anel escondido integralmente antes do foco; `Tab` o revela e `Enter` leva ao `main`; sem clipping e com distância externa mínima de 4px | Playwright mede os limites incluindo offset+largura (6px) e hit-test em Home/404 nos cinco viewports 320/375/768/1024/1440 CSS px. |
| Links e controles em 320 e 1440 CSS px | Foco dentro da viewport, controle não coberto, anéis computados e contraste ≥3:1 no contexto | Cada link visível da Home e da 404 e o botão móvel em 320 px são percorridos por teclado; links do menu fechado não entram na sequência. |
| Reflow | Sem overflow nas larguras 320/375/768/1024/1440 | Suíte E2E percorre as cinco larguras nas páginas Home e 404; relatório registra por largura. |
| Zoom real e leitor de tela | Verificação manual em browser e leitor de tela | Não executados nesta correção; permanecem pendentes, sem PASS atribuído. 320 CSS px é apenas largura equivalente de reflow, não simulação declarada de zoom do navegador. |

## Evidência final e critérios

O Evidence Bundle atualizado na [PR draft #10](https://github.com/KayzenRoot/goodz-acai/pull/10) registra o head, testes e exit codes, A/B, CI remoto e 20 capturas sanitizadas. Cada captura inclui nome lógico, seção/estado, rota/status, viewport, DPR, browser, fontes, modo, commit de origem, bytes e SHA-256; os bytes permanecem fora do Git e da PR. A versão anterior do manifesto de capturas, do head 62df, não é usada como evidência do head corrigido.

- AC01 — PASS mantido: base e árvore autorizadas, 52/52 fingerprints, Work Order íntegro e preflight anterior documentado.
- AC02 — PASS após execução dos testes: tokens oficiais; anel de foco medido; fallback local; nenhuma dependência nova.
- AC03 — PASS automatizado para semântica, foco/teclado, retorno 404 e reflow; BLOCKED para zoom real e leitor de tela manuais.
- AC04 — PASS preservado: PRE_LAUNCH fail-closed, sem assets, fixtures, comércio ou destino externo; 404 real; matriz de lançamento 24/24.
- AC05 — BLOCKED: diferenças visuais e omissões registradas; V04 aguarda direitos/licenças, autorização de assets específicos e aceite visual do proprietário.
- AC06 — PASS após execução dos checks e CI do head corrigido; nenhum advisory HIGH/CRITICAL conhecido; builds A/B idênticos dentro de cada plataforma.
- AC07 — PASS apenas para escopo do executor: mesma branch/PR draft, Checkpoint Delta PROPOSED, sem alteração de guard/allowlist, merge, deploy, promoção ou WEB-IMP-005. Reauditoria independente pendente.

## Riscos e parada

Riscos restantes: leitor de tela e zoom real sem validação manual; V04 bloqueado por licença/autorizações de assets e aceite do render; auditor de export permanece heurístico e exige revisão independente; `noindex` não é controle de acesso; diferenças MIT/Apache entre inventários Windows/Ubuntu por um registro permanecem para reconciliação independente. Hashes locais comprovam integridade dos bytes, não permissões.

## Rollback

Não houve merge. Após eventual squash merge autorizado por auditoria e aceite, confirmar o `merge_commit_sha` efetivo em `main` e abrir um novo PR de revert contra esse SHA; o head da branch não substitui o commit de squash. Nunca reescrever histórico ou usar force-push. Parar nesta PR e aguardar reauditoria; não iniciar WEB-IMP-005.
