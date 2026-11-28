# Deployment — Cloudflare Pages (direção aprovada)

Nenhum projeto, conta, DNS, deploy ou contratação neste Work Order. WEB-ADR-015 aprova provedor, não plano ou gasto. Free é candidato; confirmar termos aplicáveis ao uso comercial, elegibilidade, custos e configuração Access no preflight. Documentação em 28/11/2026: 500 builds Pages/mês, 1 simultâneo, timeout 20 minutos, 20.000 arquivos/site no Free e 100 domínios personalizados/projeto. Limites podem mudar; Direct Upload e GitHub Actions têm regras próprias. Não prometer custo zero ou SLA.

## Método aprovado (WEB-ADR-016)
Utilizar projeto Direct Upload após preflight e autorização: GitHub Actions gera out/ com Node/pnpm fixados, lockfile congelado, lint, typecheck, unit, build, inspeção de artefato, E2E e benchmark. Manifesto hash e SHA de origem identificam exatamente o artefato autorizado a enviar via Wrangler fixado, sem rebuild no host. Direct Upload não pode ser convertido para integração Git no mesmo projeto; qualquer mudança futura de método exige ADR e avaliação de migração. Não criar projeto antes de autorização. Credencial de deploy com escopo mínimo em job confiável de release, nunca em PR não confiável, frontend ou bundle; sem conexão ao arquivo empresarial privado. Confirmar proteção de environment no plano GitHub; se indisponível, release manual autorizado com credencial restrita.

## Contrato de release (política de integridade aprovada)
Job CI sem credencial de deploy: gerar artefato de modo explícito e manifesto SHA-256 por caminho, tamanho e hash; registrar commit, modo, versões da toolchain e hash do manifesto. Job de release confiável deve obter artefato do run e commit aprovados, conferir manifesto e bytes (rejeitar extras, symlinks e paths inseguros), verificar modo e aprovação atuais e publicar exatamente o diretório verificado via Wrangler fixado. Não reconstruir depois da auditoria. Não carregar credenciais em workflow pull_request de fork ou executar código não confiável. Produção e preview usam artefatos distintos; fixture não promove para produção. Se plano não permitir gate seguro, bloquear automação até alternativa manual restrita aprovada. Após upload, registrar deployment ID, URL autorizada, SHA de origem, smoke, rollback e evidências sanitizadas; não assumir equivalência de bytes servidos sem verificar efeitos de cache e transformação.

## Estados e proteção
PREVIEW: ambiente local enquanto proteção remota não comprovada. Antes de publicar conteúdo de preview, configurar Access e provar negação a anônimos em todos os endpoints: alias de branch, hash imutável, domínio raiz pages.dev e customizado quando servirem preview. Access de previews sozinho não protege raiz ou domínio próprio. Se não for possível provar proteção, manter preview local. Apenas dados sanitizados/sintéticos.
PRE_LAUNCH: público institucional autorizado, sem ofertas preliminares nem compra.
ACTIVE: catálogo e canais liberados e condições comerciais, legais e operacionais confirmadas. Não autorizar novo release comercial sem ao menos um SKU e canal elegíveis; estado sem canal não apresenta CTA e exige recuperação segura. Distinção entre conclusão técnica PRE_LAUNCH e abertura ACTIVE aguarda aceite final do DoD. Mudanças de modo/canais exigem release explícito; não são flags runtime. Push/merge em main não autoriza venda.

## Recuperação
Testar HTTPS, headers, status 404, rotas diretas, cache e endpoints. Preservar manifesto/artefato seguro de versão não comercial. Retenção Pages documentada: 30 dias, preservando 100 deployments recentes e produção atual; rollback nativo apenas produção elegível não excluída, não preview. Se rollback reativar SKU/canal revogado, publicar novo artefato seguro aprovado. Verificar aliases antigos e retirar acesso comercial obsoleto conforme capacidades do host; não prometer revogar cópias públicas.

## Domínio e privatização
Domínio, plano e orçamento pendentes WEB-ADR-017. DNS/HTTPS apenas após autorização. Antes de tornar goodz-acai privado após conclusão, verificar rulesets, CI, quotas, acessos, hospedagem, forks/clones, recuperação e permissões. Direct Upload reduz acoplamento do host ao Git mas exige validar CI e credenciais após troca. Não alterar visibilidade agora.

## Referências oficiais
https://developers.cloudflare.com/pages/framework-guides/nextjs/deploy-a-static-nextjs-site/
https://developers.cloudflare.com/pages/platform/limits/
https://developers.cloudflare.com/pages/get-started/direct-upload/
https://developers.cloudflare.com/pages/configuration/preview-deployments/
https://developers.cloudflare.com/pages/platform/known-issues/
https://developers.cloudflare.com/pages/configuration/branch-build-controls/
https://developers.cloudflare.com/pages/configuration/rollbacks/
https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility
https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/managing-rulesets-for-a-repository
