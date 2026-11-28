# Test Plan — documentação e preservação

## Checks locais/CI
1. Arquivos canônicos obrigatórios presentes.
2. Links relativos entre Markdown resolvidos.
3. SHA-256 no inventário em formato hexadecimal de 64 caracteres.
4. Ausência de extensões binárias/comerciais proibidas no repositório público.
5. Varredura de padrões conhecidos de credenciais e tokens.
6. Ausência de referências a caminhos sandbox locais.
7. `git diff --check`.
8. Compilação sintática do validador Python.
9. Actions externas fixadas por SHA imutável e permissões mínimas `contents: read`.

## Verificação de fontes
- Confirmar hash dos originais materializados.
- Comparar duplicatas por SHA-256.
- Verificar integridade dos ZIPs e listar seus membros.
- Abrir planilhas com biblioteca XLSX para inventariar abas e fórmulas; não publicar células comerciais.
- Confirmar documentos PDF/DOCX por extração de texto e inspeção.
- Registrar qualquer divergência entre arquivo avulso e membro de ZIP.

## Critério de aprovação
CI PASS é evidência de integridade documental do repositório, não validação de preço, fornecedor, receita, operação, legislação, licença ou segurança alimentar.
