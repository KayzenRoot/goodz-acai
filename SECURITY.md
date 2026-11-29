# Security Policy

Este repositório público contém o Source Pack sanitizado, governança, ferramentas de validação e somente os incrementos digitais especificamente autorizados.

## Não publique
- Senhas, tokens, chaves privadas ou credenciais.
- Dados pessoais, dados de clientes ou funcionários.
- Planilhas financeiras, cotações confidenciais, contatos privados ou margens internas.
- Documentos que contenham dados restritos.

## Publication Guard e CI

O guard valida caminhos e tipos explicitamente permitidos, conteúdo UTF-8, padrões de segredo/dados privados, links locais, manifesto de publicação, índice Git e árvores de cada commit candidato. Arquivos rastreados são verificados mesmo quando `.gitignore` os cobre. A lista de assets começa vazia e o manifesto, por si só, não constitui autorização comercial ou de publicação.

Antes de stage, commit e push, revise localmente cada arquivo, seus bytes e o diff de cada commit que será enviado. CI posterior ao push não torna seguro enviar informação restrita. O scanner é determinístico para suas regras e heurístico para dados privados; ele não substitui revisão humana nem fornece um bloqueio server-side de push.

Assets para publicação exigem Work Order específico, tipo real suportado, allowlist e revisões formais do proprietário e de revisor independente no head exato da PR. O registro versionado descreve path, bytes e decisão; seu hash ou texto, sozinho, não prova autorização. A allowlist permanece vazia até uma aprovação válida. Originais, fontes comerciais, conteúdo privado e dados pessoais não podem ser permitidos por manifesto.

## Reporte
Não abra issue pública com segredos ou dados pessoais. Use o canal privado de reporte de vulnerabilidades do GitHub, se habilitado para o repositório, ou contate o proprietário por canal privado conhecido. Não inclua credenciais em PR, commit ou log.

## Resposta
O conteúdo potencialmente sensível deve ser removido do histórico por procedimento seguro; apagar apenas o arquivo em commit posterior não elimina a exposição histórica. Revogar/rotacionar credenciais expostas imediatamente.
