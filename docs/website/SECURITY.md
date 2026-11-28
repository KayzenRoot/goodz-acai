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

## Integridade de release e grafismos
Artefato com manifesto SHA-256, origem/run/modo verificados antes de upload; job de release não executa código não confiável e não aceita artefato de PR arbitrária. Se autorização ou integridade falhar, bloquear. Imagens, fontes e grafismos Urban exigem aprovação de publicação, revisão de licença e metadados; SVG sem scripts ou referências remotas; nunca copiar kit original completo. Preview não contém credenciais ou dados reais não publicáveis.
