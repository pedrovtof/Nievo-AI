# Diretrizes Obrigatórias do Projeto

Em toda inicialização e execução neste projeto (OpenAI Codex CLI, DeepSeek via OpenCode/Cline/Roo Code, Cursor, GitHub Copilot, Windsurf, Gemini e demais agentes compatíveis com `AGENTS.md`), o agente DEVE ler obrigatoriamente e considerar ativas as regras e instruções dos seguintes arquivos essenciais:

## Arquivos Base e Regras Globais (Leitura Obrigatória)

- [AI/Start-here.md](AI/Start-here.md)
- [AI/Default.md](AI/Default.md)
- [AI/Rules.md](AI/Rules.md)

---

## Instruções de Inicialização (Checklist Padrão)

Toda vez que interagir no projeto:

1. Respeitar o fluxo de [AI/Default.md](AI/Default.md):
   - Executar direto quando o pedido for claro; pedir contexto ou perguntar se o usuário quer opinião ou implementação somente quando o pedido for ambíguo.
   - Se a tarefa envolver design/front-end, consultar `Design/` na raiz do projeto (pasta própria de cada projeto, opcional).
2. Cumprir integralmente todas as exigências de [AI/Rules.md](AI/Rules.md) (Changelog, README, Documentação, Testes, Diagramas Mermaid/dbdiagram, sincronização Postman MCP somente-criação restrita exclusivamente à environment `LOCAL`, testes de massa Locust por endpoint somente-criação, políticas de commit/branch e proibição absoluta de leitura de `.env` / `.env.*` / `mcp_secrets.env`).
3. Para procedimentos especializados (git, documentação, banco de dados, linguagens, setup), consultar as skills e agents correspondentes em `AI/skills/`, `AI/agents/`, `.agents/` e nos manifestos [manifest/agents/agents.yaml](manifest/agents/agents.yaml) e [manifest/skills/skills.yaml](manifest/skills/skills.yaml).
