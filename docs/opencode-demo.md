# Roteiro de demonstração — OpenCode

## Objetivo

Demonstrar o OpenCode como agente de desenvolvimento, complementando o especialista de triagem construído com LangChain e Gemini.

## Pré-condições

- Repositório clonado e aberto na raiz do projeto.
- Dependências instaladas.
- OpenCode instalado.
- Variável de ambiente `GITHUB_TOKEN` definida na sessão, sem inserir o valor em prompts ou arquivos.
- GitHub MCP conectado em modo somente leitura (`opencode mcp list`).

## Etapa 1 — Reconhecer o projeto

Prompt:

> Analise a estrutura deste repositório. Explique a arquitetura atual, os componentes principais, como executar a aplicação e quais testes existem. Não altere nenhum arquivo ainda. Não leia nem exiba segredos.

O que demonstrar:
- leitura de arquivos do workspace;
- compreensão de arquitetura;
- distinção entre inspeção e edição.

## Etapa 2 — Receber o plano do especialista

No Dev Assistant, peça ao especialista LangChain/Gemini:
- análise das issues abertas;
- justificativa da prioridade escolhida;
- plano técnico com arquivos/componentes afetados e critérios de aceite.

Transfira o resultado para o OpenCode, sem incluir credenciais.

Prompt:

> Este é o plano técnico produzido pelo especialista de triagem: [cole o plano]. Inspecione o código e os testes antes de agir. Compare o plano com a implementação real. Apresente os passos e os riscos; aguarde minha confirmação antes de editar.

## Etapa 3 — Implementar

Depois de revisar o plano proposto pelo OpenCode, autorize a implementação.

Prompt:

> Implemente o plano aprovado com a menor alteração coesa possível. Adicione ou ajuste testes para os critérios de aceite. Não faça push, merge, deploy nem alterações remotas. Ao terminar, mostre o diff e liste os arquivos alterados.

## Etapa 4 — Testar e revisar

Prompt:

> Execute os testes relevantes. Se algum teste falhar, investigue e corrija apenas o que estiver relacionado à alteração aprovada. Informe os comandos executados e os resultados observados. Faça uma revisão final procurando bugs, regressões, problemas de segurança e critérios de aceite não atendidos. Não declare sucesso para verificações que não foram executadas.

## Etapa 5 — Fechar o ciclo

Peça ao OpenCode:
- resumo da implementação;
- arquivos alterados;
- testes executados e resultados;
- limitações ou riscos remanescentes;
- sugestão de título e descrição de PR (sem criar o PR).

Faça a revisão humana do diff. A criação de commit ou PR fica para uma etapa explicitamente autorizada.

## Mensagem-chave para a apresentação

**LangChain/Gemini decide o que merece atenção e propõe o caminho; OpenCode trabalha no código e valida a implementação; MCP disponibiliza ferramentas aos dois clientes.**
