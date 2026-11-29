# Data Model — contratos de planejamento, sem banco

PublicProduct: id estável, slug único, categoria, nome aprovado, descrição pública, assets autorizados, variantes.
PublicVariant: SKU preservado, productId, volume nominal sujeito a homologação, status de publicação, preço público opcional apenas no planejamento e mediante aprovação específica, composição pública e alergênicos confirmados quando aplicável. Preço não integra o schema atual WEB-IMP-003. Sem receitas, gramagens ou custos.
Channel: id enum whatsapp/ifood/99food, label, enabled, priority, destination HTTPS autorizado, referência de verificação sem informação restrita.
LaunchMode: PREVIEW / PRE_LAUNCH / ACTIVE. Default não comercial; valores inválidos rejeitados. Estado ACTIVE não equivale a disponibilidade real de cada marketplace.
PublicRelease: versão, conjunto de conteúdo aprovado, modo e configuração validada. Não incluir evidência privada no bundle.
Sem banco de dados V1. Dados privados não entram em repositório público nem em build; exportação manual revisada, allowlist. IDs originais devem ser reconciliados antes de publicar; fixtures sintéticas identificadas como tal.

## Contrato implementado por WEB-IMP-003

O bootstrap usa schemas Zod estritos. `ReleaseCandidate` representa configuração candidata e não contém campos de aprovação. `TrustedAuthorizationSnapshot` é uma entrada separada para o lado confiável do build; o `src/content/authorization-snapshot.ts` real contém somente `{ content: null, operations: null }`. Nenhuma referência, booleano, snapshot ou serialização autentica o proprietário; a estrutura preserva separação de dados, e auditoria/revisão externa continuam obrigatórias.

As categorias `AUTHORIAL` (Autorais), `PURE` (Puro), `MY_WAY` (My Way) e `TOGETHER` (Together) são valores de contrato, não uma lista de produtos. IDs e SKUs são independentes e não são derivados de nome ou slug. A comparação do conteúdo autorizado usa serialização canônica determinística com chaves ordenadas e arrays na ordem recebida. O snapshot abrange os campos do produto e das variantes, inclusive ID, slug, categoria, nome, descrição, status, composição, alergênicos, assets, SKU, vínculo e volume. Uma alteração no candidato sem novo snapshot aprovado correspondente bloqueia `ACTIVE`.

A homologação fica fora da variante candidata e é fornecida no snapshot separado. Para cada SKU, sua evidência vincula release/versão, `productId`, SKU, volume nominal e um espelho do conteúdo público exato do produto e variante — incluindo composição, alergênicos e assets. Evidência ausente, pendente, revogada, duplicada, fora de escopo ou divergente não torna a variante elegível. O espelho de homologação, sozinho, não substitui a comparação do catálogo completo aprovado.

O schema de variante aceita volumes nominais individuais de 300, 500, 700 ou 1000 ml, como valores de contrato para validação sintética; eles não aprovam volume comercial nem presumem combinações de produto. Volumes, montagem e composição de combos My Way/Together permanecem sem modelagem e pendentes de fonte e aprovação próprias. Preço está intencionalmente fora dos schemas de candidato, produto e variante: campos `price` são rejeitados, nenhum preço pode ser projetado e não foi inventado um formato monetário. Eventual modelagem de preço exige escopo e aprovação separados.

Produtos publicados precisam declarar composição e alergênicos como `CONFIRMED`; lista vazia significa ausência confirmada somente quando esse estado foi registrado. Campo omitido e `UNKNOWN` são estados distintos. Nenhuma homologação, SKU, composição, preço ou produto real foi criado; os registros positivos são fixtures exclusivas de testes.

O snapshot operacional lista gates individuais com status, release/versão e referência: identificação do produto, conteúdo público, fotos/licenças, volumes, alergênicos, condições comerciais, operação, delivery, atendimento, regularização, propriedade do canal, autorização do proprietário, aceite da release e smoke. Todos precisam estar `APPROVED` para `ACTIVE`. A configuração pública contém zero evidências desses gates; os registros sintéticos aprovados existem apenas nos testes.

`PREVIEW` aceita somente conteúdo classificado como sintético e não produz canais ou ações. `PRE_LAUNCH` projeta catálogo e canais vazios. `ACTIVE` exige snapshot de conteúdo exato, homologações correspondentes, todos os gates operacionais aprovados para o mesmo ID/versão, ao menos uma variante elegível e um canal autorizado. Ausência, revogação ou divergência falha fechado.

A projeção pública enumera explicitamente produto, variante e asset. Um asset só é projetado quando path e SHA-256 coincidem com a allowlist e com o snapshot aprovado. A allowlist e a configuração real de canais continuam vazias. Seleção por slug opera apenas sobre essa projeção; múltiplas variantes exigem escolha explícita e SKU ausente, alheio ou revogado resulta em not-found sem fallback.

O handle retornado pela resolução é guardado em `WeakMap` privado e congelado profundamente, sem destino de canal visível no contexto. As funções públicas de ação recusam objetos fabricados ou cópias e não aceitam destinos passados pelo chamador. Isso protege a API do domínio de construção/modificação estrutural acidental; não é autenticação, isolamento de JavaScript hostil ou controle de acesso do host. Uma nova resolução deve ser feita após alteração ou revogação da entrada confiável.

## Contrato de allowlist de publicação

O schema TypeScript aceita `metadata_review` e `authorization` somente como objetos estritos com `reference` e `sha256`; as referências seguem o caminho e o tipo de âncora do `DECISIONS_LEDGER.md`. `origin`, `license` e `purpose` seguem o limite, os placeholders proibidos e a regra de caracteres do Publication Guard. Paths, extensão SVG, MIME, tamanho e SHA-256 também são limitados estruturalmente.

Esse schema não verifica bytes, conteúdo SVG, existência ou hash dos registros do ledger, licença, estado atual do registro ou autorização humana. A validação efetiva é responsabilidade do guard Python no workflow obrigatório. O manifesto real permanece com `entries: []`; compatibilidade do formato não autoriza importar assets.
