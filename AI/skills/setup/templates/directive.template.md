[[FRONTMATTER]]# [[TITLE]]

[[INTRO]]

## [[BASE_HEADING]]

[[BASE_FILES]]

---

## Instruções de Inicialização (Checklist Padrão)

Toda vez que interagir no projeto:

1. Respeitar o fluxo de [AI/Default.md]([[REL]]AI/Default.md):
   - Executar direto quando o pedido for claro; pedir contexto ou perguntar se o usuário quer opinião ou implementação somente quando o pedido for ambíguo.
   - Se a tarefa envolver design/front-end, consultar `Design/` na raiz do projeto (pasta própria de cada projeto, opcional).
2. Cumprir integralmente todas as exigências de [AI/Rules.md]([[REL]]AI/Rules.md) (Changelog, README, Documentação, Testes, Diagramas Mermaid/dbdiagram, sincronização Postman MCP somente-criação restrita exclusivamente à environment `LOCAL`, testes de massa Locust por endpoint somente-criação, políticas de commit/branch e proibição absoluta de leitura de `.env` / `.env.*` / `mcp_secrets.env`).
3. Para procedimentos especializados (git, documentação, banco de dados, linguagens, setup), consultar as skills e agents correspondentes em [[LOOKUP_DIRS]] e nos manifestos [[[MANIFEST_DIR]]/agents/agents.yaml]([[REL]][[MANIFEST_DIR]]/agents/agents.yaml) e [[[MANIFEST_DIR]]/skills/skills.yaml]([[REL]][[MANIFEST_DIR]]/skills/skills.yaml).
