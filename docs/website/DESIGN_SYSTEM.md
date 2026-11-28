# Design System — proposta v0.4

Fonte: [Brand Guidelines](../01-brand/BRAND_GUIDELINES.md). GOODZ Mood, Berry Luxe e slogan aprovados. Copos planejados transparentes com adesivo. Usar masters positivos/negativos adequados; ícone em tamanho pequeno, sem esticar, girar ou recolorir. Não recriar logo por texto.

| Token | Valor/regra |
|---|---|
| brand-primary | Berry Purple #450B65 |
| brand-accent | Lime #DFFF51 |
| surface-base | Cream #FFF1DD |
| text-strong | Deep Plum #25102E |
| action-primary | Deep Plum sobre Lime ou Cream sobre Berry Purple |
| focus | Contraste visível no contexto |
| space | Escala proposta 4/8/12/16/24/32/48/64 px |
| radius | Escala proposta 8/16/24px e pill |
| typography | Fonte do kit após verificar licença web, fallback system-ui |

Tailwind CSS + CSS Variables aprovados; tokens como fonte única. Testar contraste WCAG 2.2 AA por combinação e estado, inclusive texto sobre fotos. Não usar Lime sobre Cream para texto normal sem comprovar contraste. Sem fonte definitiva antes de licença.

Componentes: header/nav, hero, section heading, filtro, product card, variante, CTA, seletor de canal, status textual, empty state, erro, aviso de lançamento, footer, skip link e 404. Estados normal, foco, hover, disabled quando aplicável, vazio e responsividade. Semântica HTML, JS mínimo, reduced motion, dimensões de imagens reservadas, alt adequado. Não antecipar biblioteca pesada.

Assets: somente derivativos aprovados, origem, hash, licença, metadata e tamanho revisados; SVG sanitizado sem scripts/referências externas, WOFF2 licenciado, WebP/AVIF com fallback adequado conforme necessidade. Não copiar kit integral. Mockups não são fotos reais. Direção visual proposta: editorial expressivo, produto em destaque, espaço claro e contraste Berry Luxe. Composição final pendente.
