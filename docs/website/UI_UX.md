# UI/UX — especificação funcional proposta v0.4

Mobile-first aprovado (WEB-ADR-006). GOODZ Mood e Berry Luxe herdados de [Brand Guidelines](../01-brand/BRAND_GUIDELINES.md). Layout e hierarquia detalhados são propostas (WEB-ADR-018), não arte final. Sem substituir masters.

## Rotas propostas
| Rota | Finalidade | PRE_LAUNCH | ACTIVE |
|---|---|---|---|
| / | Home | Institucional | Marca e catálogo liberado |
| /cardapio | Lista e filtros por categoria | Ausente / 404 | Apenas itens homologados |
| /cardapio/[slug] | Detalhe e variantes | Ausente / 404 | Slugs liberados pré-gerados |
| /sobre | Marca e história | Se conteúdo aprovado | Sim |
| /delivery | Cobertura e condições | Sem promessa de operação | Condições confirmadas |
| /contato | Contatos autorizados | Institucional | Dados publicáveis |
| /privacidade | Informações sobre tratamento | Conforme revisão | Conforme revisão |

PREVIEW protegido, fixtures sintéticas/sanitizadas identificadas, nenhuma compra real. 404 real para rotas ausentes; não publicar catálogo vazio fictício.

## Home (ordem proposta)
1. Header enxuto, logo oficial, navegação e acesso ao cardápio quando disponível.
2. Hero com slogan e imagem autorizada; CTA Explorar cardápio em ACTIVE com catálogo liberado; institucional em PRE_LAUNCH.
3. Categorias e destaques liberados, sem descontos, avaliações ou promoções inventados.
4. My Way/Together somente se ofertas homologadas; sem montagem transacional.
5. Como pedir: escolher produto, canal e finalizar fora do site.
6. Delivery confirmado e rodapé com links, privacidade e identificação autorizada.

## Cardápio e detalhe
Autorais, Açaí puro, My Way e Together conforme [catálogo](../03-menu/PRODUCT_CATALOG.md). Só categorias não vazias e itens homologados. Cards com foto aprovada, nome, descrição, variantes e preço apenas se aprovado. Detalhe: variante por SKU, volume nominal validado, composição pública e alergênicos confirmados; sem receitas, gramagens ou preço interno. Não presumir todos os volumes em cada produto. Combos candidatos não equivalem a disponibilidade. Filtro simples acessível, sem busca complexa antecipada.

## Conversão e acessibilidade
Zero canais: informação sem CTA. Um: destino identificado. Dois/três: seletor acessível e ordem configurável, sem presumir prioridade. Preferir inline ou diálogo acessível com Escape e retorno de foco. CTA contextual exige variante e canal elegíveis; geral somente ACTIVE e canal elegível. Preview não aciona destinos reais. Não inferir horário, deep link ou confirmação de compra. Modo inválido falha fechado; suspender canal/release exige nova publicação.
Mobile-first: faixas propostas 320–767, 768–1023 e 1024px+; testar reflow/zoom e tamanhos intermediários. Alvos preferencialmente 44px, foco visível, teclado, leitor de tela, reduced motion. CTA móvel persistente só se necessário e sem cobrir conteúdo/foco. Evitar autoplay, carrossel automático, popup invasivo e contagem regressiva sem data comprovada.

## Pendências
Wireframes, direção visual, assets/licenças, textos, URLs, ordem de canais, domínio e homologação operacional. Catálogo fonte permanece preliminar; nenhum SKU comprovadamente liberado. Prototipar com fixtures identificadas.
