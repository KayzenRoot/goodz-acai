# UI/UX — especificação funcional aprovada v1.0

Mobile-first aprovado (WEB-ADR-006), GOODZ Urban aprovado como direção (WEB-ADR-019), GOODZ Mood/Berry Luxe herdados de [Brand Guidelines](../01-brand/BRAND_GUIDELINES.md). Wireframes textuais e comportamento aprovados (WEB-ADR-018/020), não layout final ou oferta comercial.

## Rotas
| Rota | Finalidade | PRE_LAUNCH | ACTIVE |
|---|---|---|---|
| / | Home | Institucional | Marca e catálogo liberado |
| /cardapio | Lista e filtros por categoria | Ausente / 404 | Apenas itens homologados |
| /cardapio/[slug] | Detalhe e variantes | Ausente / 404 | Slugs liberados pré-gerados |
| /sobre | Marca e história | Se conteúdo aprovado | Sim |
| /delivery | Cobertura e condições | Sem promessa de operação | Condições confirmadas |
| /contato | Contatos autorizados | Institucional | Dados publicáveis |
| /privacidade | Informações sobre tratamento | Conforme revisão | Conforme revisão |

PREVIEW protegido, fixtures sintéticas/sanitizadas identificadas, nenhuma compra real. 404 real para rotas ausentes; não publicar catálogo fictício. Não inventar localização, horários, preço ou disponibilidade.

## Wireframe 01 — Home ACTIVE (mobile)
Header: logo oficial | menu acessível. Hero: slogan aprovado em duas linhas de impacto; grafismo Urban decorativo; fotografia autorizada de produto; CTA Explorar cardápio apenas com catálogo liberado. Categorias: chips acessíveis com rótulos e estado selecionado. Destaques: cards com foto, nome, descrição curta e ação Ver detalhes; sem desconto/avaliação inventada. Blocos My Way/Together somente se ofertas homologadas; não montar pedido na V1. Como pedir: selecionar produto, escolher canal e finalizar externamente. Delivery: condições verificadas. Footer: links e identificação aprovados.
Desktop: header horizontal; hero em duas colunas (texto/produto); destaques em grid 3–4 colunas quando couber, sem mudar a ordem semântica. Mobile: uma coluna no hero; cards em uma ou duas colunas conforme legibilidade, sem cortar rótulos.

## Wireframe 02 — Cardápio
Header > título Cardápio > categorias visíveis apenas se houver itens liberados > grid de cards > rodapé. Filtro de categoria acessível e acionável por teclado; manter estado selecionado e fornecer retorno a Todos. Não exigir busca complexa. Card: imagem, nome, descrição curta, variantes disponíveis quando útil, preço apenas se aprovado, link de detalhe. Não inventar tamanho ou oferta. Estado sem itens elegíveis: mensagem neutra e navegação institucional; não renderizar SKU preliminar.

## Wireframe 03 — Detalhe
Breadcrumb e retorno ao cardápio > imagem oficial > nome e descrição/composição pública > alergênicos confirmados > seletor de variantes por SKU e volume nominal > preço somente se aprovado > ação de canal. Quando várias variantes elegíveis, exigir escolha explícita antes de CTA contextual; variante única pode estar selecionada. Sem seleção ou sem canal elegível: explicação clara e nenhuma navegação de compra. Se item revogado, não gerar rota no próximo release; 404 real. Sem carrinho, quantidade transacional ou montagem de My Way.

## Wireframe 04 — Escolha de canal
Resumo da seleção pública (produto/volume quando contextual), rótulo de destino e aviso de finalização externa. Zero canais: informação sem compra. Um: link identificado. Dois/três: opções WhatsApp, iFood, 99Food na ordem configurada; prioridade não definida pelo proprietário. Preferir seletor inline; se diálogo, Escape, foco inicial/retorno, sem armadilha. Não prometer deep link de SKU em marketplace, não inferir horário ou confirmação. PREVIEW intercepta/não aciona links reais. Falha de configuração: não navegar para destino inválido. CTA geral só ACTIVE com canal elegível. Suspensão requer release aprovado.

## Wireframe 05 — PRE_LAUNCH / PREVIEW / 404
PRE_LAUNCH: header institucional, hero GOODZ Urban com slogan, mensagem factual de pré-lançamento e rodapé institucional; sem cardápio, preço, produtos não liberados, promessa de data ou pedido. PREVIEW: ambiente protegido, indicação de protótipo e fixtures; nunca pedido real. 404: mensagem clara, link para Home e cardápio somente se disponível; status HTTP 404.

## Responsividade e acessibilidade
Faixas de referência 320–767, 768–1023 e 1024px+; reflow/zoom e tamanhos intermediários. Alvos preferencialmente 44px, foco visível, skip link, teclado, leitor de tela, reduced motion. Navegação sem hover obrigatório. CTA persistente só se necessário e sem cobrir conteúdo/foco. Evitar autoplay, carrossel automático, popup invasivo e contagem regressiva sem data comprovada. A energia Urban vem de composição e grafismos, não de interação ruidosa.
Pendências de publicação: assets/licenças, textos, URLs, prioridade de canais, domínio e homologação. Nenhum SKU comprovadamente liberado. Não tratar protótipo como foto real.

### WEB-IMP-004 — teclado e foco do shell

O shell mantém o skip link como primeiro destino da ordem de tabulação. Home e 404 expõem `main` como destino de foco programático; ativar o skip link move o foco ao conteúdo e o Tab seguinte não retorna ao header. Na 404, a marca e o link “Voltar ao início” são percorridos por teclado; Enter no link retorna à Home. Cada link usa foco visível com dois tons, medido contra as superfícies adjacentes reais. Para o skip link, o anel de foco de 2px com offset de 4px é medido junto com toda a extensão externa de 6px; a folga externa mínima é de 4px. Enquanto não focado, o anel inteiro fica fora da viewport. E2E verifica Tab, Enter, hit-test e os limites externos nas larguras 320/375/768/1024/1440 CSS px, tanto na Home como na 404. Os demais links são inspecionados em 320 e 1440 CSS px, além do reflow nas cinco larguras. Safe area é aplicada no topo e à esquerda; o teste em desktop não substitui a inspeção em hardware com recortes. 320 CSS px não representa operação de zoom do navegador. Leitor de tela e zoom real permanecem pendentes de revisão manual.

## Referência visual selecionada
A composição selecionada pelo proprietário é obrigatória para fidelidade visual: [Visual Lock](VISUAL_LOCK.md). O detalhamento visual prevalece sobre a posição relativa conceitual dos wireframes onde houver diferença, sem sobrescrever comportamento aprovado, catálogo, acessibilidade ou gates de publicação. Conflitos exigem resolução explícita; não inventar conteúdo.

Digital Asset Pack v1.0 aprovado como seleção visual de referência (WEB-ADR-022). Consultar [inventário](VISUAL_ASSET_MANIFEST.md). Aplicar os assets autorizados na composição travada, sem alterar rotas, comportamento ou gates de conteúdo. Não confundir aprovação de aparência com liberação de produtos.

## WEB-IMP-004 — shell PRE_LAUNCH implementado

O build real mantém `bootstrapStatus` validado como `PRE_LAUNCH`. A Home (`/`) apresenta somente o nome GOODZ AÇAÍ em texto, o slogan canônico, o estado de pré-lançamento e o aviso de que informações comerciais não estão disponíveis. A navegação aponta apenas para as seções existentes da própria Home; no desktop ela fica centralizada. No celular, um botão hambúrguer de 44×44 px abre a mesma navegação local, expõe seu estado por `aria-expanded`, oculta os links enquanto fechada e fecha com Escape retornando o foco ao botão. O sublinhado lima acompanha a âncora atual entre Início e Pré-lançamento. O footer oferece as mesmas âncoras locais. Um link de salto antecede o header; as seções têm rótulos semânticos. A rota 404 mantém HTTP 404, mensagem neutra, título acessível com destaque visual “404”, retorno local à Home e navegação mínima no footer.

Esta entrega omite propositalmente logo gráfico, fotografia, ilustração e fonte Lato por falta de licença e autorização de publicação. O ícone hambúrguer é composto por CSS e não adiciona asset. Também omite as seções comerciais do mockup, CTA, rotas indisponíveis, conteúdo editorial não comprovado e links externos. A consequência visual ainda é uma composição tipográfica muito mais simples que a referência aprovada. Screenshots por viewport e a matriz de diferenças são evidência de revisão, não aceite visual. A licença dos assets, o aceite do render pelo proprietário, a revisão manual com leitor de tela e o gate V04 continuam pendentes.
