# Deployment — Cloudflare Pages (direção aprovada)

Nenhum projeto, conta, DNS, deploy ou contratação neste Work Order. WEB-ADR-015 aprova provedor, não plano ou gasto. Free é candidato; confirmar termos aplicáveis ao uso comercial, elegibilidade, custos e configuração Access no preflight. Documentação em 28/11/2026: 500 builds Pages/mês, 1 simultâneo, timeout 20 minutos, 20.000 arquivos/site no Free e 100 domínios personalizados/projeto. Limites podem mudar; Direct Upload e GitHub Actions têm regras próprias. Não prometer custo zero ou SLA.

## Método proposto (WEB-ADR-016)
Preferir projeto Direct Upload: GitHub Actions gera out/ com Node/pnpm fixados, lockfile congelado, lint, typecheck, unit, build, inspeção de artefato, E2E e benchmark. Manifesto hash e SHA de origem identificam exatamente o artefato autorizado a enviar via Wrangler fixado, sem rebuild no host. Direct Upload não pode ser convertido para integração Git no mesmo projeto; se optar por Git, desabilitar publicação automática e verificar equivalência do artefato. Decidir antes de criar projeto. Credencial de deploy com escopo mínimo em job confiável de release, nunca em PR não confiável, frontend ou bundle; sem conexão ao arquivo empresarial privado. Confirmar proteção de environment no plano GitHub; se indisponível, release manual autorizado com credencial restrita.

## Estados e proteção
PREVIEW: ambiente local enquanto proteção remota não comprovada. Antes de publicar conteúdo de preview, configurar Access e provar negação a anônimos em todos os endpoints: alias de branch, hash imutável, domínio raiz pages.dev e customizado quando servirem preview. Access de previews sozinho não protege raiz ou domínio próprio. Se não for possível provar proteção, manter preview local. Apenas dados sanitizados/sintéticos.
PRE_LAUNCH: público institucional autorizado, sem ofertas preliminares nem compra.
ACTIVE: catálogo e canais liberados e condições comerciais, legais e operacionais confirmadas. Mudanças de modo/canais exigem release explícito; não são flags runtime. Push/merge em main não autoriza venda.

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
