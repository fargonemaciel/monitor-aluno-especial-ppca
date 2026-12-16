# CLAUDE.md — monitor-aluno-especial-ppca

## O que é o projeto
Monitor diário do site do PPCA/UnB (https://ppca.unb.br/) que avisa por e-mail quando sai
edital ou inscrição de **aluno especial**, com resumo da notícia gerado por um modelo no Amazon Bedrock.
Projeto de estudo, construído passo a passo, publicado em GitHub público e depois no LinkedIn.

## Arquitetura (fechada — não propor serviços novos)
```
EventBridge Scheduler (diário, 08:00 America/Sao_Paulo)
        └─► Lambda (Python: requests + BeautifulSoup + re)
               ├─► S3: links já vistos (não alertar duas vezes)
               ├─► Bedrock (Amazon Nova 2 Lite, in-region): resumo, só quando achar
               └─► SNS (e-mail): "achou" na hora; "nada novo" só às segundas
CloudWatch Logs: status_code e erros
```
- Conta AWS pessoal, região **sa-east-1 (São Paulo)**. Todo recurso recebe a tag `Projeto = monitor-ppca`.
- Fora de escopo: AgentCore, Selenium/Playwright, SES, bancos de dados, frameworks de agentes.
  Ideias novas vão para a seção "Ideias para v2" do README, não para o passo atual.

## Fluxo do scraper
1. Única URL fixa: `URL_BASE = 'https://ppca.unb.br/'`.
2. Na home, descobrir o link da categoria "Editais" (não fixar a URL da categoria).
3. Na categoria, ler os posts: título, link, resumo e data.
4. Filtrar com regex por "aluno especial" (sem diferenciar maiúsculas/minúsculas) no título ou no resumo.
5. Antes de cada acesso, consultar o robots.txt com `pode_acessar(rp, url)` (`src/verificar_robots.py`).
6. Sempre usar `headers=CABECALHOS` e `timeout=10`. No máximo 1 execução por dia.

## Roteiro (peso por esforço)
| Passo | Conteúdo | Peso | Status |
|---|---|---|---|
| 1 | Fundação: repositório, venv, robots.txt como função | 10% | concluído (home liberada pelo robots.txt) |
| 2 | Scraper local (home → Editais → posts → regex) | 20% | concluído (categoria via botão "Ver todos"; 7 posts lidos, 3 de aluno especial) |
| 3 | Memória no S3 (links já vistos) | 10% | pendente |
| 4 | Resumo com Bedrock (`boto3`, Nova 2 Lite) | 15% | pendente |
| 5 | E-mail com SNS | 5% | pendente |
| 6 | Lambda: empacotamento + role IAM | 25% | pendente |
| 7 | EventBridge Scheduler | 5% | pendente |
| 8 | README + post do LinkedIn | 10% | pendente |

Atualize a coluna Status desta tabela **somente** quando eu confirmar que executei e o resultado bateu.

## Modo de trabalho (obrigatório)
- **Modo assistido:** você escreve o código nos arquivos; eu leio, questiono e refatoramos juntos.
  Para cada bloco, nesta ordem, **sem me fazer perguntas de verificação nem pedir "ok" para seguir**:
  1. **Antes de escrever:** explique em até 5 linhas o que o bloco vai fazer e por quê.
  2. **Escreva** o código com comentários em português linha a linha, no estilo da disciplina.
  3. **Depois de escrever:** mostre o diff, explique os pontos-chave (o que cada parte faz, o que
     acontece nos casos de erro) e informe o comando e a saída esperada.
  4. **Refatoração:** quando eu propuser uma mudança, avalie com honestidade (pode discordar) e aplique.
- **Só pare para me perguntar** quando a decisão mudar a solução (ex.: duas abordagens com
  trade-off real) ou envolver AWS, commit/push ou apagar arquivos.
- **Acesso ao site:** você pode fazer requisições GET ao ppca.unb.br para inspecionar o HTML e testar
  o scraper, sempre com `CABECALHOS`, `timeout=10`, checando `pode_acessar` antes e no máximo
  ~10 requisições por sessão (sem laços de paginação agressivos). Salve HTML de inspeção em
  `amostras/` (ignorada pelo git) para não baixar a mesma página de novo.
- **Mostre o que descobriu:** ao inspecionar o HTML, me mostre o trecho relevante (tags e classes)
  e explique como chegou ao seletor, antes de escrevê-lo no código.
- **AWS é comigo:** comandos que criam, alteram ou apagam recursos na AWS eu executo e trago a saída.
- **Um bloco por vez.** Para cada bloco, informe: objetivo, arquivo/local, ação, resultado esperado e o que
  devo trazer de volta. Não avance para um bloco dependente sem eu trazer a saída real.
- **Incremental de verdade:** cada passo reaproveita o anterior (importar funções, não copiar).
  Ao alterar um arquivo existente, mostre **só o trecho novo** e diga onde entra (depois de qual linha/função),
  se é para **criar, acrescentar ou substituir**. Nunca reescreva um arquivo inteiro sem justificar.
- **Origem de cada orientação**, com os rótulos:
  - **Referência**: técnica vista na disciplina (lista abaixo).
  - **Exigência**: o que este arquivo define como requisito do projeto.
  - **Decisão nossa**: escolha nova, com a finalidade.
  Nunca apresente código criado por você como se fosse da disciplina.
- **Explique antes, código depois:** finalidade do bloco primeiro; ao final, cada comando ou função nova.
- **Ao fim de cada bloco validado**, informe o percentual acumulado do projeto, ponderado pela tabela.
  Código não executado não conta como validado.
- **Erros:** causa provável + correção + como verificar. Não troque a abordagem sem justificar.
- **Não invente resultados**, saídas ou status. Se não souber, diga.

## Estilo de código
- Segue o estilo da disciplina: laços `for` explícitos, comentários em português linha a linha,
  sem list comprehension nem idiomas avançados.
- Zen do Python (PEP 20): explícito, simples, plano, legível. Erros nunca silenciados
  (nada de `except:` vazio; registrar e relançar ou tratar de forma explícita).
- Funções pequenas com `return`; teste rápido sob `if __name__ == '__main__':`.
- Nomes de variáveis e funções em português, como no código existente.

## Referência: técnicas da disciplina "Coleta de Dados com Python via APIs e WebScraping"
- `requests.get(...)`, `status_code`, `if/elif` para tratar respostas; `timeout=`.
- `BeautifulSoup(html, 'html.parser')`, `find`, `find_all`, `select`, `get_text`, atributos (`['href']`).
- Expressões regulares com `re`.
- `urllib.robotparser.RobotFileParser`, `parse(texto.splitlines())`, `can_fetch('*', url)`.
- Diferença entre páginas SSR (HTML pronto) e CSR (conteúdo via JavaScript).
- pandas para organizar e exportar (`to_csv(..., encoding='utf-8-sig')`).
O que estiver fora desta lista é **Decisão nossa** e deve ser ensinado com mais detalhe
(boto3, S3, Bedrock, SNS, Lambda, IAM, EventBridge, git).

## Segurança e limites
- Nunca colocar credenciais, chaves, e-mails pessoais ou ARNs de conta no código ou no repositório.
  Configuração sensível vai em variáveis de ambiente (`.env` local, ignorado pelo git).
- Não executar comandos que criem, alterem ou apaguem recursos na AWS. Eu faço pelo console,
  com você explicando os botões.
- Não fazer `git commit` nem `git push` sem eu pedir. Sugira a mensagem de commit ao fim de cada passo.
- Não instalar pacotes sem avisar e atualizar o `requirements.txt` (`pip freeze > requirements.txt`).

## Ambiente
- Windows 11, VS Code, Python em `.venv` (ativar com `.venv\Scripts\activate`).
- Repositório: github.com/fargonemaciel/monitor-aluno-especial-ppca
