# Definition of Done — preservação documental

A fase só poderá ser declarada concluída quando todos os itens necessários tiverem evidência:

1. Repositório e base SHA identificados.
2. Source Pack canônico completo e coerente com as fontes disponíveis.
3. Inventário de cada fonte selecionada com proveniência, versão/data, classificação, tamanho e SHA-256 quando bytes disponíveis.
4. Duplicatas identificadas sem apagar originais.
5. Originais comerciais e binários sensíveis preservados fora do repositório público.
6. Conteúdo público revisado para ausência de dados pessoais, contatos privados, cotações confidenciais, credenciais e planilhas comerciais.
7. Fontes ambíguas ou fora do escopo registradas, sem incorporação silenciosa.
8. Decisões aprovadas e decisões pendentes claramente separadas.
9. Workflow de CI com permissões mínimas e validação documental executada.
10. Links locais, estrutura obrigatória, hashes do inventário e regras de publicação verificados.
11. Pull Request com base/head SHA, lista de arquivos, testes e evidências.
12. Auditoria final sem risco HIGH/CRITICAL conhecido.
13. Checkpoint Delta proposto, sem promover aprovação antes da auditoria.
14. Nenhum planejamento ou desenvolvimento de site realizado nesta fase.

Não são critérios de conclusão: quantidade de arquivos criada, texto “completed” ou mera existência de uma PR.
