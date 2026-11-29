# Publicação segura no repositório GOODZ AÇAÍ

Esta política governa conteúdo versionado no repositório público. Ela não autoriza, por si só, código de aplicação, importação do Digital Asset Pack, venda, deploy ou publicação de conteúdo comercial; cada mudança exige Work Order específico.

## Paths e tipos aceitos

O guard usa uma lista explícita de documentos públicos existentes, arquivos de governança, workflow, script e configurações conhecidos. Novos documentos fora dessa lista falham fechados até uma alteração revisada da política e do guard.

| Área | Aceite atual |
|---|---|
| Documentação | Paths Markdown enumerados no guard e Work Orders versionados `docs/website/work-orders/WEB-*.md`; somente texto UTF-8 sujeito aos scanners e revisão local |
| Script de validação | `scripts/validate_source_pack.py` |
| Testes | `tests/` com `.py`, `.js`, `.jsx`, `.ts`, `.tsx` ou `.css`; fixtures sintéticas ficam em temporários locais |
| Software futuro | `src/` com `.py`, `.js`, `.jsx`, `.ts`, `.tsx` ou `.css`; paths aceitos não autorizam um incremento sem Work Order aplicável |
| Configuração futura | Nomes exatos conhecidos para package, lockfiles, TypeScript, Next.js, CSS, lint, teste e toolchain Python |
| CI | Apenas `.github/workflows/docs-quality.yml`, Actions fixadas por SHA, permissões mínimas e sem credenciais persistentes |
| Assets públicos | Apenas `public/**/*.svg` listado no manifesto, tipo real validado e dentro dos limites abaixo |

Qualquer outro path, extensão, arquivo binário, nome ambíguo, symlink ou submodule é rejeitado. Conteúdo é validado por UTF-8, limites de tamanho, padrões de segredo/dados privados, verificação de links e controles específicos do tipo. Uma extensão permitida nunca é suficiente para aprovar o conteúdo. Não são aceitos arquivos de ambiente, arquivos comerciais, originais, planilhas, documentos, archives, fontes binárias, imagens raster ou formatos ainda sem validador estrutural.

## Allowlist de assets

[`PUBLICATION_ALLOWLIST.json`](PUBLICATION_ALLOWLIST.json) começa com `entries: []`. Cada entrada futura deve ter exatamente:

- `path`: path público exato sob `public/`;
- `type`: MIME real validado pelo guard;
- `size_bytes` e `sha256`: tamanho exato e SHA-256 dos bytes;
- `origin`, `license` e `purpose`: proveniência, licença e finalidade identificáveis;
- `metadata_review`: referência/hash de registro versionado que vincula asset, path, bytes e estado `REVIEWED`;
- `authorization`: referência/hash de registro versionado que vincula asset, path, bytes e estado `APPROVED`.

O registro referenciado deve conter a âncora e a autorização verificável para o mesmo path e hash. Entradas duplicadas, incompletas, órfãs, com bytes diferentes, hash repetido, tipo disfarçado ou campo desconhecido falham. Uma entrada no JSON não concede autoridade comercial, licença ou aprovação por si só; proprietário e auditor independente devem conferir a evidência e o diff do registro.

O único tipo atualmente suportado é SVG UTF-8 de até 256.000 bytes. O parser XML aceita somente `svg`, `g`, `path`, `rect`, `circle`, `ellipse`, `line`, `polyline` e `polygon`, e atributos de apresentação explicitamente listados no guard. DTD, entidades, scripts, `foreignObject`, handlers de evento, estilos, referências externas, `url(...)`, namespaces adicionais e texto são rejeitados. Outros formatos continuam bloqueados até um Work Order implementar e testar seu validador real.

Os valores SVG também obedecem gramática fechada: cores hexadecimais ou `none`, números decimais limitados, geometrias e transformações enumeradas. Percentuais, notação exponencial, CSS arbitrário, valores textuais livres e atributos não reconhecidos são rejeitados.

A aprovação visual do pacote, pranchas, referência JPEG, masters, fotografias e fontes não substitui licença, autorização de publicação por Work Order ou allowlist. Mantenha os arquivos de origem fora do repositório público até a publicação específica ser aprovada.

## Verificação local e CI

Revise localmente todos os paths, bytes e diffs antes de stage, commit e push. CI executada depois do push não torna seguro enviar dados restritos.

```text
python scripts/validate_source_pack.py
python -m unittest discover -s tests -v
python -m py_compile scripts/validate_source_pack.py tests/test_publication_guard.py tests/test_correction_delta.py
python scripts/validate_source_pack.py --commits BASE..HEAD
python scripts/validate_source_pack.py --review-gate BASE..HEAD PR_NUMBER
git diff --check BASE...HEAD
```

O guard examina blobs do índice e conteúdo do worktree, inclusive arquivos staged e arquivos rastreados em diretório ignorado. Arquivos não rastreados em caches ignorados não são candidatos; arquivos não ignorados destinados ao commit são incluídos. O scan de `BASE..HEAD` percorre toda árvore de cada commit candidato, então uma inclusão sensível removida num commit posterior continua detectável. A CI executa testes, sintaxe e whitespace no Python 3.12, com `contents: read`, sem credenciais persistentes e sem acesso a repositório privado.

O gate de promoção é acionado quando checkpoint digital, allowlist ou `public/` mudam na PR. Ele lê somente endpoints públicos do GitHub, sem token, e falha fechado se não conseguir verificar a PR aberta e não draft, base/head exatos e revisões formais atuais. Exige aprovação do usuário proprietário e de outro usuário independente com associação de colaborador ou membro, ambos aprovando o head exato; contas bot não são aceitas. Estados posteriores de comentário, solicitação de mudanças, dismiss ou aprovação obsoleta invalidam a evidência. Campos do Checkpoint Delta apenas vinculam hashes e Work Order; texto/flag não substitui revisão humana. A CI reexecuta em submissão, edição ou dismiss de review.

## Limites

Os checks de path, hash, formato, links e estrutura SVG são determinísticos conforme as regras codificadas. Detectores de segredos e dados privados são heurísticos e têm falsos negativos possíveis. O guard não é hook pre-receive, não impede bypass fora da branch/CI verificada e não classifica todo significado comercial do texto. Revisão humana dos arquivos e de cada commit candidato é obrigatória. A integridade do próprio guard depende também de revisão independente do diff. Não alegar prevenção absoluta.
