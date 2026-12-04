# Publicação segura no repositório GOODZ AÇAÍ

Esta política governa conteúdo versionado no repositório público. Ela não autoriza, por si só, código de aplicação, importação do Digital Asset Pack, venda, deploy ou publicação de conteúdo comercial; cada mudança exige Work Order específico.

## Paths e tipos aceitos

O guard usa uma lista explícita de documentos públicos existentes, arquivos de governança, workflow, script e configurações conhecidos. Novos documentos fora dessa lista falham fechados até uma alteração revisada da política e do guard.

| Área | Aceite atual |
|---|---|
| Documentação | Paths Markdown enumerados no guard e Work Orders versionados `docs/website/work-orders/WEB-*.md`; somente texto UTF-8 sujeito aos scanners e revisão local |
| Script de validação | `scripts/validate_source_pack.py` |
| Testes | `tests/` com `.py`, `.js`, `.jsx`, `.ts`, `.tsx` ou `.css`; única exceção JSON: `tests/export-fixture-markers.json` |
| Software futuro | `src/` com `.py`, `.js`, `.jsx`, `.ts`, `.tsx` ou `.css`; paths aceitos não autorizam um incremento sem Work Order aplicável |
| Configuração futura | Nomes exatos conhecidos para package, lockfiles, TypeScript, Next.js, CSS, lint, teste e toolchain Python |
| CI | Apenas `.github/workflows/docs-quality.yml`, Actions fixadas por SHA, permissões mínimas e sem credenciais persistentes |
| Assets públicos | SVG comercial pela allowlist. O manifesto institucional cobre WebP em `public/brand/`, a marca em `public/brand/goodz-wordmark.svg` e a distribuição Lato exata em `public/fonts/` |

Qualquer outro path, extensão, arquivo binário, nome ambíguo, symlink ou submodule é rejeitado. Conteúdo é validado por UTF-8, limites de tamanho, padrões de segredo/dados privados, verificação de links e controles específicos do tipo. Uma extensão permitida nunca é suficiente para aprovar o conteúdo. O perfil Lato definido abaixo é a única exceção para fontes binárias; arquivos de ambiente, dados comerciais, originais, planilhas, documentos e archives permanecem vedados.

`tests/export-fixture-markers.json` é a única configuração JSON versionada permitida em `tests/`: contém marcadores sintéticos compartilhados pelos testes e pelo auditor do export. Nenhum outro JSON em `tests/` é aceito; fixtures e conteúdos sintéticos adicionais são montados em memória ou em temporários durante os testes.

## Allowlist de assets

[`PUBLICATION_ALLOWLIST.json`](PUBLICATION_ALLOWLIST.json) começa com `entries: []`. O schema TypeScript espelha a estrutura do manifesto do guard Python: `metadata_review` e `authorization` são objetos exatos `{ "reference", "sha256" }`, com caminho/âncora canônicos e digest hexadecimal minúsculo. `origin`, `license` e `purpose` são textos não vazios de até 512 caracteres, sem placeholders (`TBD`, `pending`, `unknown`, `none`, `n/a`) ou caracteres de controle/formatação.

O parse TypeScript valida somente estrutura e formato. Não lê o ledger, não recomputa bytes, não verifica licença ou existência de registros e não autentica aprovação humana. A validação efetiva continua no Publication Guard Python, que confere ledger, âncoras, hashes dos registros e do asset, tamanho, tipo SVG, path, estado e correspondência da árvore pública. O build depende desse guard; uma aprovação estruturada no consumidor não substitui essa verificação.

Cada entrada futura deve ter exatamente:

- `path`: path público exato sob `public/`;
- `type`: MIME real validado pelo guard;
- `size_bytes` e `sha256`: tamanho exato e SHA-256 dos bytes;
- `origin`, `license` e `purpose`: proveniência, licença e finalidade identificáveis;
- `metadata_review`: referência/hash de registro versionado que vincula asset, path, bytes e estado `REVIEWED`;
- `authorization`: referência/hash de registro versionado que vincula asset, path, bytes e estado `APPROVED`.

Todos os registros de revisão e autorização ficam exclusivamente em `docs/website/DECISIONS_LEDGER.md`. O guard percorre os Markdown permitidos: qualquer heading de registro fora desse ledger, malformado, ou oculto em comentário/fence falha fechado. Mais de um registro do mesmo tipo para o mesmo asset, inclusive uma revogação junto de uma aprovação, bloqueia a entrada; o estado `REVOKED` nunca é tratado como aprovação ativa.

O registro referenciado deve conter a âncora e a declaração do mesmo path e hash. Entradas duplicadas, incompletas, órfãs, com bytes diferentes, hash repetido, tipo disfarçado ou campo desconhecido falham. O guard valida consistência e integridade do registro, mas o texto e o hash não autenticam a autorização humana. Antes do merge de qualquer asset, um auditor independente do executor e o proprietário devem conferir a autorização e o diff no head efetivo. Se o proprietário for autor da PR, seu aceite explícito é separado da review formal; nenhuma conta adicional ou aprovação automática é exigida por esta política. Qualquer novo commit invalida essa conferência e exige revalidação no head atualizado.

Assets da allowlist comercial continuam limitados a SVG UTF-8 de até 256.000 bytes. O parser XML aceita somente `svg`, `g`, `path`, `rect`, `circle`, `ellipse`, `line`, `polyline` e `polygon`, e atributos de apresentação explicitamente listados no guard. DTD, entidades, scripts, `foreignObject`, handlers de evento, estilos, referências externas, `url(...)`, namespaces adicionais e texto são rejeitados.

O manifesto institucional separado admite WebP estático em `public/brand/`, até 750.000 bytes, 2.400 pixels por dimensão e 4.000.000 pixels totais. O contêiner RIFF, tamanho, chunks, frame único, metadados proibidos, dimensões e coerência de alpha são verificados pelo guard; o navegador Chromium decodifica os arquivos em E2E. Apenas VP8, VP8L e a sequência de alpha suportada são aceitos; animação, EXIF/XMP/ICC, chunks desconhecidos, imagens disfarçadas e extensões ambíguas falham. Cada byte deve corresponder a entrada exata e registros de revisão/autorização no `DECISIONS_LEDGER.md`.

Os valores SVG também obedecem gramática fechada: cores hexadecimais ou `none`, números decimais limitados, geometrias e transformações enumeradas. Percentuais, notação exponencial, CSS arbitrário, valores textuais livres e atributos não reconhecidos são rejeitados.

O único SVG institucional admitido pelo contrato é `public/brand/goodz-wordmark.svg`. Ele usa o mesmo limite e o mesmo parser SVG, além da verificação de hash, metadados e autorização do manifesto institucional. O tipo suportado, isoladamente, não autoriza incluir o arquivo.

O perfil Lato admite as quatro faces WOFF2 exatas já qualificadas em laboratório e o aviso original SIL OFL 1.1. O guard exige os cinco arquivos juntos, com paths, hashes fixos, manifesto e registros de autorização. Esse perfil não admite outros WOFF2. O auditor aceita referências aos quatro caminhos de fontes apenas em declarações CSS de fonte local e verifica o aviso de licença no export.

O Next executa o guard com o Python do ambiente de CI ou do sistema, por caminho absoluto e fora do checkout. Em instalações locais fora do caminho padrão, configure `GOODZ_PYTHON` com o caminho absoluto do executável Python 3.12.

A aprovação visual do pacote, pranchas, referência JPEG, masters, fotografias e fontes não substitui licença, autorização de publicação por Work Order ou allowlist. Mantenha os arquivos de origem fora do repositório público até a publicação específica ser aprovada.

## Verificação local e CI

Revise localmente todos os paths, bytes e diffs antes de stage, commit e push. CI executada depois do push não torna seguro enviar dados restritos.

```text
python scripts/validate_source_pack.py
python -m unittest discover -s tests -v
python -m py_compile scripts/validate_source_pack.py tests/test_publication_guard.py tests/test_correction_delta.py
python scripts/validate_source_pack.py --commits BASE..HEAD
python scripts/validate_source_pack.py --transition-gate BASE..HEAD PR_NUMBER
git diff --check BASE...HEAD
```

O guard examina blobs do índice e conteúdo do worktree, inclusive arquivos staged e arquivos rastreados em diretório ignorado. Arquivos não rastreados em caches ignorados não são candidatos; arquivos não ignorados destinados ao commit são incluídos. O scan de `BASE..HEAD` percorre toda árvore de cada commit candidato, então uma inclusão sensível removida num commit posterior continua detectável. A CI executa testes, sintaxe e whitespace no Python 3.12, com `contents: read`, sem credenciais persistentes e sem acesso a repositório privado.

O gate técnico é acionado quando checkpoint digital, allowlist ou `public/` mudam na PR. Ele lê somente o endpoint público do GitHub, sem token, e falha fechado se não conseguir verificar a PR aberta e não draft e a base/head exatos. A criação inicial do manifesto vazio também passa por esse gate de estado, sem exigir review impossível do autor ou uma segunda conta. Para uma promoção futura, o Checkpoint Delta com status `CANDIDATE` e hashes consistentes representa apenas um candidato estrutural; não é aprovação humana. Auditoria independente e aceite explícito do proprietário são conferidos fora da CI no momento do merge, no mesmo head efetivo. A CI não exige duas aprovações GitHub nem atribui papéis por associação de conta. Um push posterior invalida a conferência humana e exige nova auditoria e novo aceite antes de integrar.

## Limites

Os checks de path, hash, formato, links e estrutura SVG são determinísticos conforme as regras codificadas. Detectores de segredos e dados privados são heurísticos e têm falsos negativos possíveis. O guard não é hook pre-receive, não impede bypass fora da branch/CI verificada e não classifica todo significado comercial do texto. Revisão humana dos arquivos e de cada commit candidato é obrigatória. A integridade do próprio guard depende também de revisão independente do diff. Não alegar prevenção absoluta.
