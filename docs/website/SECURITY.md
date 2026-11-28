# Security — proposta

Repo goodz-acai permanece público durante implementação. Originais, receitas, custos, margens, dados pessoais, credenciais, material não licenciado e dados de fornecedores não entram em Git, CI, logs, builds, releases ou preview. Privatização posterior não revoga clones/forks existentes.
Configuração de ambiente não é automaticamente secreta: qualquer valor incluído no client/bundle é público. Segredos futuros apenas no ambiente servidor autorizado, nunca em frontend. Nenhum token de marketplace na V1.
Prévia autenticada/protegida no host; noindex/robots não são controle de acesso. Usar dados sintéticos ou sanitizados inclusive em preview.
Validar esquema, host exato e caminho de destino por canal; bloquear redirecionadores arbitrários, credenciais em URL e esquemas perigosos; sem envio de dados pessoais. Configuração inválida falha fechado. Aplicar HTTPS, CSP compatível, headers seguros, dependências mínimas e lockfile.
Antes de implementar, adaptar guard documental por política explícita de assets públicos autorizados (diretório, origem, licença, tipo real, tamanho, metadata). Não liberar binários globalmente nem remover checks existentes. Avaliar secret scanning, vulnerabilidades, permissões mínimas e Actions de terceiros fixadas por SHA.
