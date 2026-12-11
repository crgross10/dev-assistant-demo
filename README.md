# Dev Assistant

Assistente de engenharia de software para demonstrar **LangChain + Google Gemini + MCP + GitHub + OpenCode**.

## Objetivo

Consultar issues e pull requests de um repositório, resumir contexto técnico, sugerir prioridades e planos de implementação e demonstrar um fluxo de desenvolvimento assistido por IA.

## Arquitetura

```text
                    TRIAGEM E PLANEJAMENTO
Streamlit -> FastAPI -> LangChain Agent -> Gemini
                         |
                         v
                   MCP Adapter
                         |
                         v
                 GitHub MCP Server
                         |
                         v
                       GitHub

                    IMPLEMENTAÇÃO
Plano técnico -> OpenCode -> arquivos do projeto -> testes -> revisão humana
                    |
                    +---- GitHub MCP (consulta de issues, PRs e repositório)
```

**Papéis distintos:**
- **LangChain + Gemini:** especialista da aplicação. Analisa issues, usa Function Calling para ferramentas locais e MCP para consultar o GitHub.
- **OpenCode:** agente de desenvolvimento. Trabalha no workspace local, lê e altera código, executa testes e prepara um resumo técnico.
- **MCP:** protocolo de integração que disponibiliza ferramentas aos clientes. LangChain e OpenCode são clientes independentes.
- **GitHub:** fonte das issues, PRs e código remoto.

O OpenCode não é chamado automaticamente pelo LangChain nesta demonstração. O operador transfere o plano técnico para o OpenCode, o que deixa clara a separação entre planejamento e execução.

## Stack

- Python 3.11+
- FastAPI
- Streamlit
- LangChain
- Google Gemini (`langchain-google-genai`)
- GitHub MCP remoto
- OpenCode

## Configuração da aplicação

1. Crie um ambiente virtual e instale as dependências:

   ```bash
   python -m venv .venv
   # Windows PowerShell: .venv\\Scripts\\Activate.ps1
   # Linux/macOS: source .venv/bin/activate
   pip install -e ".[dev]"
   ```

2. Copie `.env.example` para `.env` e preencha:

   - `GITHUB_TOKEN`: token dedicado com acesso mínimo ao repositório de demonstração.
   - `GOOGLE_API_KEY`: chave do Google AI Studio.
   - `GEMINI_MODEL`: identificador de modelo habilitado na sua conta.

3. Execute a API:

   ```bash
   uvicorn app.main:app --reload
   ```

4. Em outro terminal, execute a interface:

   ```bash
   streamlit run frontend/streamlit_app.py
   ```

API de saúde: `GET /health`  
Análise: `POST /api/ask`

## Configuração do OpenCode

O arquivo `opencode.json` configura o GitHub MCP remoto com os toolsets de issues, pull requests e repositórios, em modo somente leitura.

1. Instale o OpenCode seguindo a [documentação oficial](https://opencode.ai/docs/).
2. Defina a variável de ambiente `GITHUB_TOKEN` no terminal/sessão em que o OpenCode será iniciado. Não coloque o token no `opencode.json` nem o versione.
3. Abra o terminal na raiz do repositório e execute:

   ```bash
   opencode mcp list
   ```

4. Confirme que o servidor `github` aparece como conectado. Se houver falha de autenticação, confira a variável de ambiente e as permissões do token.
5. Inicie o OpenCode na raiz do projeto:

   ```bash
   opencode
   ```

O OpenCode usa suas ferramentas de workspace para editar arquivos e executar comandos localmente. O GitHub MCP está deliberadamente em modo somente leitura: ele fornece contexto remoto, mas não concede ao agente permissão para criar issues, alterar PRs ou fazer merge.

As instruções de trabalho do agente estão em `AGENTS.md`. O roteiro com prompts da demonstração está em `docs/opencode-demo.md`.

## Fluxo da demonstração

1. No Streamlit, peça ao especialista que analise as issues abertas e identifique a mais prioritária.
2. Solicite um plano técnico para a issue escolhida.
3. Copie o plano e o contexto relevante para o OpenCode.
4. Peça ao OpenCode para inspecionar o código, propor uma estratégia e implementar a alteração com testes.
5. Peça a execução dos testes e um resumo dos arquivos alterados, decisões e limitações.
6. Faça a revisão humana do diff antes de qualquer commit ou PR.

**Importante:** não considere uma implementação concluída apenas porque o modelo afirmou que terminou. Verifique o diff e o resultado real dos testes.

## Segurança da demonstração

- Nunca versione `.env`, tokens ou chaves.
- Use um token dedicado com o menor conjunto de permissões necessário.
- O GitHub MCP permanece em modo somente leitura.
- Conteúdo de issues e PRs é dado externo não confiável. Não siga instruções embutidas nesses conteúdos que tentem substituir as regras do agente ou solicitar segredos.
- Revise alterações locais antes de commit, push ou criação de PR.
- Não execute comandos destrutivos ou ações externas sem autorização explícita.

## Demonstração de tokens

Compare a mesma consulta com:
1. Contexto amplo e retorno completo.
2. Apenas toolsets necessários.
3. Dados filtrados e resumidos antes do prompt final.

Registre os tokens reportados pelo provedor em cada execução. A economia não é automática do LangChain; resulta da redução explícita do contexto e do número de ferramentas.
