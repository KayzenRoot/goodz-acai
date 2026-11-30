# Design System — GOODZ Urban v1.0

Direção Urban aprovada (WEB-ADR-019), detalhamento aprovado (WEB-ADR-020). Fonte: [Brand Guidelines](../01-brand/BRAND_GUIDELINES.md). GOODZ Mood, Berry Luxe e slogan preservados. Copos planejados transparentes com adesivo. Usar masters positivos/negativos adequados; ícone em tamanho pequeno, sem esticar, girar ou recolorir. Não recriar logo por texto.

## Expressão visual
Tipografia de impacto para títulos, leitura confortável para descrição; blocos Berry/Lime alternados com respiro Cream, Deep Plum para texto. Grafismos de movimento cremoso e energia urbana como elementos decorativos, sem modificar símbolo oficial. Assimetria em hero e destaque, grid regular no cardápio. Produto domina fotografia: copo aprovado, luz e contraste controlados. Sem alegação de oferta, desconto ou disponibilidade em grafismo. Motion curto e opcional, sem autoplay/parallax obrigatório, respeitar reduced motion.

| Token | Valor/regra aprovados |
|---|---|
| brand-primary | Berry Purple #450B65 |
| brand-accent | Lime #DFFF51 |
| surface-base | Cream #FFF1DD |
| text-strong | Deep Plum #25102E |
| action-primary | Deep Plum sobre Lime |
| action-secondary | Cream sobre Berry Purple |
| focus | Anel de dois tons: Deep Plum interno e Cream externo; pelo menos um mantém 3:1 contra cada superfície do shell |
| space | 4/8/12/16/24/32/48/64 px |
| radius | 8/16/24 px; pill para chips/ações específicas |
| typography | Fonte do kit somente com licença web verificada; fallback system-ui |
| motion | 120–200 ms como referência; reduzido/desabilitado conforme preferência |

Tailwind CSS + CSS Variables aprovados; tokens como fonte única. Contraste WCAG 2.2 AA por combinação/estado; evitar Lime sobre Cream para texto normal. Verificar contraste real sobre fotografia e grafismos. Sem fonte definitiva antes de licença.

No shell WEB-IMP-004, os links usam foco visível com anel interno Deep Plum e externo Cream. A largura do anel é 2px e seu offset é 4px; por isso a borda externa ocupa 6px além da caixa do link. O skip link mantém uma folga externa tokenizada de 4px, descontando safe area nas bordas superior e esquerda, e fica inteiramente fora da viewport enquanto não recebe foco. Playwright confere a geometria externa, foco por teclado e hit-test na Home e na 404, nas larguras 320/375/768/1024/1440 CSS px. A medição foi executada em Chromium desktop; safe area física e dispositivos com recorte ainda não foram inspecionados em hardware. A aparência sobre fotografia/grafismos segue pendente até haver assets autorizados e revisão visual.

## WEB-IMP-004 — implementação técnica em avaliação

Os valores de Berry Purple, Lime, Cream e Deep Plum ficam uma vez em `src/styles/tokens.css`; `src/app/globals.css` integra esses valores ao tema Tailwind. O shell atual usa Cream sobre Berry Purple (12,68:1), Lime sobre Berry Purple (12,47:1), Deep Plum sobre Cream (15,83:1) e Deep Plum sobre Lime (15,57:1). Lime sobre Cream (1,02:1) não é usado como texto. Os testes calculam as razões a partir dos valores lidos do arquivo de tokens; essa medição cobre as combinações institucionais atuais, não texto sobre fotografia.

O navegador usa `system-ui` local enquanto licença e arquivo web da família Lato não forem confirmados. Nenhuma fotografia, marca gráfica, grafismo, ícone ou fonte do Digital Asset Pack foi copiado ou servido. O slogan canônico aparece como texto comum, sem reconstrução do logotipo. O layout implementado é uma versão textual reduzida da referência; licenças, autorização de publicação, comparação visual aprovada e aceite do proprietário permanecem pendentes. Esta execução não declara V04 concluída.

## Componentes e estados
Header/nav, hero, section heading, category filter, product card, variante, CTA, seletor de canal, status textual, empty state, erro, aviso de lançamento, footer, skip link e 404. Especificar normal, hover, foco, ativo, disabled quando aplicável e ausência de conteúdo. Cards legíveis, imagens com dimensões reservadas e alt pertinente, ícones acompanhados de rótulo quando significado não evidente; não depender só de cor. Sem biblioteca pesada antecipada. Ver [UI/UX](UI_UX.md) para composição.

## Governança de assets
Somente derivativos explicitamente aprovados com origem, hash, licença, metadata e tamanho revisados; SVG sanitizado sem scripts/referências externas, WOFF2 licenciado, WebP/AVIF e fallback conforme necessidade. Não copiar kit integral nem presumir autorização de logos de marketplace. Mockups identificados como conceituais, nunca fotografia real. Nenhuma fonte, foto ou master foi selecionado ou publicado neste discovery.

## Visual Lock
[Referência aprovada](VISUAL_LOCK.md) e [inventário](VISUAL_ASSET_MANIFEST.md) especificam aparência, preservando masters e tokens. Digital Asset Pack v1.0 aprovado visualmente, com masters oficiais, imagens conceituais, grafismos e 24 ícones lineares. Licenças, segurança e allowlist ainda pendentes. Lato Black Italic 900 para hero, Lato Black 900 para seções, Bold 700 para produtos/ações e Regular 400 para corpo; aproximação visual aceita, família exata do mockup não comprovada. Obter fontes oficiais licenciadas no preflight e validar browser; sem fontes binárias no pacote. Não substituir por aproximações silenciosas.
