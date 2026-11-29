# Security — política aprovada (WEB-ADR-012)

Repo goodz-acai permanece público durante implementação. Originais, receitas, custos, margens, dados pessoais, credenciais, material não licenciado e dados de fornecedores não entram em Git, CI, logs, builds, releases ou preview. Privatização posterior não revoga clones/forks existentes.
Configuração de ambiente não é automaticamente secreta: qualquer valor incluído no client/bundle é público. Segredos futuros apenas no ambiente servidor autorizado, nunca em frontend. Nenhum token de marketplace na V1.
Prévia autenticada/protegida no host; noindex/robots não são controle de acesso. Usar dados sintéticos ou sanitizados inclusive em preview.
Validar esquema, host exato e caminho de destino por canal; bloquear redirecionadores arbitrários, credenciais em URL e esquemas perigosos; sem envio de dados pessoais. Configuração inválida falha fechado. Aplicar HTTPS, CSP compatível, headers seguros, dependências mínimas e lockfile.
Antes de implementar, adaptar guard documental por política explícita de assets públicos autorizados (diretório, origem, licença, tipo real, tamanho, metadata). Não liberar binários globalmente nem remover checks existentes. Avaliar secret scanning, vulnerabilidades, permissões mínimas e Actions de terceiros fixadas por SHA.

## Controles para Next.js export estático
Nenhum dado restrito em NEXT_PUBLIC ou qualquer variável incorporada durante build. Auditar payloads RSC, JS, HTML, JSON, sourcemaps e assets. Não incluir .env real, tokens ou configuração privada em artefatos. Validar modo no build, rotas e destinos; sem elevar privilégios pelo cliente. Headers (CSP, nosniff, política de referrer, proteção contra framing, HTTPS/HSTS quando aplicável) no host estático, validar resposta real; evitar relaxar CSP sem teste. Preview protegido em todos os aliases, incluindo URLs antigas e domínio padrão; negar acesso anônimo. Limitar integração Git do host ao repo do site, não ao arquivo privado. Fixar dependências e Actions, revisar vulnerabilidades e permissões de scripts de instalação. Não publicar sourcemaps de produção sem necessidade aprovada.

## Cloudflare Pages
Access de previews não protege automaticamente raiz pages.dev ou domínio próprio. Proteger todos os endpoints que sirvam preview antes de publicar; caso contrário, usar preview local. Direct Upload aprovado como método, sem configuração: credencial de escopo mínimo apenas em release confiável autorizado, nunca em PR; separar artefatos de preview e produção, verificar ausência de fixtures e não restaurar SKU/canal revogado em rollback. Nenhum serviço configurado.

## Publication Guard de WEB-IMP-001

O guard mantém os controles documentais anteriores e limita paths/tipos a arquivos aprovados, fontes futuras em `src/`, testes em `tests/`, nomes de configuração conhecidos e assets sob `public/` validados pela allowlist. A allowlist começa vazia. No momento, o único formato visual suportado é SVG validado estruturalmente por uma lista restrita de elementos e atributos; imagens raster, fontes, arquivos compactados, documentos e planilhas seguem bloqueados.

Cada entrada futura exige path, tipo real, tamanho, SHA-256, origem, licença, referência de revisão de metadados, finalidade e referência/hash de autorização. A validação estrutural não comprova aprovação comercial ou licença; o Work Order e o registro de aprovação precisam ser revisados por pessoa autorizada. A aprovação visual do pacote não autoriza importação.

O guard examina blobs do índice e arquivos de trabalho, incluindo arquivos novos não ignorados, e pode percorrer cada árvore de commit em `BASE..HEAD` para detectar inclusão intermediária removida em commit posterior. Arquivos ignorados não versionados em caches são omitidos; arquivos rastreados continuam sendo examinados mesmo quando `.gitignore` os cobre. Não há hook server-side/pre-receive, e scanners de padrões não comprovam ausência absoluta de dados privados. Revisão local de arquivos e diffs antes do push continua obrigatória; CI posterior não torna seguro um envio restrito. Comandos reproduzíveis e limites estão em [Publication Policy](PUBLICATION_POLICY.md).

## Integridade de release e grafismos
Artefato com manifesto SHA-256, origem/run/modo verificados antes de upload; job de release não executa código não confiável e não aceita artefato de PR arbitrária. Se autorização ou integridade falhar, bloquear. Imagens, fontes e grafismos Urban exigem aprovação de publicação, revisão de licença e metadados; SVG sem scripts ou referências remotas; nunca copiar kit original completo. Preview não contém credenciais ou dados reais não publicáveis.
