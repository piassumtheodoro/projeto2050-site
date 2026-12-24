# Conferência: antes do commit e no ar

Nada disto corrige. Cada passo traz um comando, a saída esperada e o que fazer se não for essa. Rode na raiz do repositório. Windows e Git Bash: `python -X utf8`.

Primeira vez na máquina: `pip install -r _ferramentas/requisitos.txt` (Markdown, PyYAML, Pillow) e, para o navegador, `pip install playwright && playwright install chromium`.

## 1. Antes do commit

### 1.1 O gerador, duas vezes

```
python -X utf8 _ferramentas/gerar_blog.py
git add -A
python -X utf8 _ferramentas/gerar_blog.py
git diff --stat      # tem de sair vazio: a segunda rodada não mudou nenhum byte
```

- A saída diz "gerado: N página(s) do blog e N página(s) própria(s), sitemap.xml". **Uma recusa** vem como `_artigos/<slug>.md: <mensagem>` (ou `_paginas/...`) e **o gerador não escreve nada**:
  corrija o arquivo apontado. A tabela de códigos (E1 a E9, T1 a T7, P1) está em `_ferramentas/LEIA-ME-blog.md`.
- No Windows, com `core.autocrlf=true`, o gerador escreve o fim de linha LF e o `git status` lista como modificado o gerado que não mudou de conteúdo. **O que vale é `git diff --stat`** (sem os avisos de fim de linha: `2>/dev/null`), que sai vazio quando não há mudança de verdade.
- O `git add -A` só prepara o commit; leia `git diff --cached --stat` e `git status` antes de seguir (seção 1.6).
- Os **avisos** não barram, mas se leem: "revisão vencida" (atualize o texto conferido, `atualizado` e `mudanca`) e "a conta mudou com as premissas do simulador" (revise os números
  escritos à mão).
- O que mudou tem de ser só o que você esperava: o `.md` da fonte, o HTML dele, as páginas que o citam (índice, categoria, "Continue lendo"), o `sitemap.xml` e o `llms.txt`. Se mudou HTML de
  artigo que você não tocou, descubra por quê (muitas vezes uma mudança de `index.html` no menu ou no rodapé, que é intencional).

### 1.2 Os testes

```
node _testes/testa-base-seo.js            # canonical, robots, sitemap, 404
node _testes/testa-pagina.js              # a página inicial
node _testes/testa-cadastro.js            # a janela de cadastro (js/cadastro.js)
python -X utf8 -m unittest discover _testes   # o gerador, cerca de um minuto
python -X utf8 .claude/skills/seo-do-site/scripts/medir.py   # faixas de tamanho
```

Esperado: "N de N passaram" nos três primeiros, `OK` no quarto, `ok` em cada arquivo no quinto (o `medir.py` mede artigo, página própria e página de produto). Os testes mudam de número quando alguém acrescenta; o que importa é zero falha.
Teste que falha por texto que você mudou **de propósito** (título ou descrição da inicial, rodapé, número de destinos) se atualiza junto com a mudança, no mesmo commit, e não se apaga.

### 1.3 Texto

```
grep -rn $'\xe2\x80\x94' _artigos _paginas index.html CLAUDE.md .claude   # travessão: tem de voltar vazio
```

O gerador recusa dois-pontos, travessão e as outras regras T1 a T7 nos artigos e nas páginas; na página inicial (`index.html`) elas **não** são conferidas, então leia o que você mudou.

Confira à mão o que o gerador não pega: palavra de busca em frases seguidas, sigla repetida, "indica" no lugar de "dá", ordem ao leitor, promessa disfarçada
(`texto.md`, seções 3 e 9), a posição do Tiago em terceira pessoa, a Rivool descrita certo, a frase de IOF com mês e ano.

### 1.4 Números

Para cada número digitado à mão (dólar, real, porcentagem, quantidade de destinos, ano), anote de onde veio e refaça: a conta do simulador (`CONFIG` e `PAISES` do `index.html`),
a tabela de `/dados/` ou a fonte aberta com a data. Número que diverge de outra página do site é erro, mesmo que ambos pareçam razoáveis (`aeo-e-geo.md`, seção 9).

### 1.5 O roteiro no navegador, sem janela

```
python -X utf8 .claude/skills/seo-do-site/scripts/roteiro_navegador.py --saida <pasta fora do repositório> /blog/<slug>/ /dados/
```

- Sem argumento abre **todas** as páginas do sitemap mais a `/404.html`, em **1.280 e 390 px**, e leva alguns minutos. Nas rodadas do dia a dia passe os caminhos tocados; no fechamento,
  rode tudo (a mudança no menu, no rodapé ou no estilo afeta todas).
- O script serve a raiz do repositório numa porta local e **corta `script.google.com`, o pixel da Meta e os de medição antes de qualquer clique**: o formulário nunca é enviado.
- **Páginas de produto** (`/assinatura/`, `/consultoria-global/`, `/jovem-2050/`) e a inicial: o script também **abre a janela de cadastro** (o primeiro `data-abrir`) e
  fecha com Esc, sem digitar nem enviar nada. O `script.google.com` fica cortado em todo contexto, antes de qualquer clique, e é o que garante que nenhum envio sai.
  Se você for além disso à mão (preencher, clicar no envio), só com `script.google.com` interceptado antes, e só para ver a tela: nunca um envio de verdade.
- Confere em cada página: um só `h1`, canonical igual ao endereço do sitemap, JSON-LD que abre, nenhum erro de console, nenhum pedido que falhou ou deu 4xx e 5xx, nenhuma imagem quebrada,
  nenhuma rolagem horizontal. Saída `ok` ou `FALHOU` com o motivo, e a pasta dos prints.
- **Olhe cada print, página inteira**, em 1.280 e em 390 px (abra a imagem). O script não vê o que um humano vê. Procure:
  - a versão antiga solta embaixo da página (uma troca de seção já deixou resto de HTML velho que o print só da seção não mostrou);
  - texto cortado, tabela que estoura a coluna, botão que cai fora da tela, sobreposição, título que quebra mal, capa errada, espaço vazio estranho;
  - a resposta curta no topo, o sumário (aberto a 1.280 e recolhido a 390 em artigo), os botões "Fazer meu planejamento global", o bloco da Rivool com a frase de transparência, o aviso das contas
    no fim, a seção "Fontes", as perguntas e o bloco do autor;
  - o menu de sete itens inteiro a 1.280 px e o rodapé a 390 px;
  - o texto da tela igual ao que você escreveu (sem `\n`, `**` ou caractere estranho).
- **Usar a tela** quando a mudança mexe em comportamento: clique no botão de um artigo e confira que chega a `/?utm_source=blog&utm_medium=artigo&utm_campaign=<slug>#sim` com o simulador à vista; abra e feche
  uma pergunta com clique e com teclado (Tab, Enter, Esc); veja o foco visível. **Nunca preencha nem envie o formulário** (na página de produto, o da janela de cadastro).
- Se quiser investigar um achado (rede, console, layout), o Chrome DevTools, quando houver, serve para isso.

### 1.6 O que entra no commit

`git status` deve mostrar só: a fonte (`_artigos/`, `_paginas/`, `index.html`, imagens), o gerado (`blog/`, pastas das páginas, `sitemap.xml`, `llms.txt`) e arquivos de código ou teste se a tarefa os pedia.
Nada de `__pycache__`, ficha de fatos, revisão, print, `.env`, e-mail ou dado pessoal. `git diff --cached` lido de ponta a ponta antes do commit.

## 2. No ar, depois do merge

Espere o Pages terminar (alguns minutos):

```
gh api repos/:owner/:repo/pages/builds/latest --jq '.status'      # built
```

Para cada endereço novo ou mudado (troque `<slug>`):

```
curl -s -o /dev/null -w "%{http_code} %{url_effective}\n" https://www.projeto2050.com/blog/<slug>/        # 200
curl -s https://www.projeto2050.com/blog/<slug>/ | grep -o '<link rel="canonical"[^>]*>'                    # www, https, barra no fim
curl -s https://www.projeto2050.com/blog/<slug>/ | grep -c '<h1'                                             # 1
curl -sI http://www.projeto2050.com/blog/<slug>/ | head -3                                                   # 301 para https, se o HTTPS obrigatório estiver ligado
curl -s -o /dev/null -w "%{http_code}\n" https://www.projeto2050.com/CLAUDE.md                               # 404
curl -s -o /dev/null -w "%{http_code}\n" https://www.projeto2050.com/uma-pagina-que-nao-existe/              # 404, com a página de erro própria
```

O sitemap e o robots:

```
curl -s https://www.projeto2050.com/sitemap.xml | grep -c '<loc>'                  # igual ao número de <url> do sitemap do repositório
curl -s https://www.projeto2050.com/sitemap.xml | grep -o '<loc>[^<]*' | sed 's/<loc>//' | while read u; do printf '%s %s\n' "$(curl -s -o /dev/null -w '%{http_code}' "$u")" "$u"; done
curl -s https://www.projeto2050.com/robots.txt                                      # Allow: /, Disallow: /receptor/, Sitemap com www
```

Todo endereço do sitemap tem de dar **200**. Qualquer 301, 404 ou 5xx é erro: o sitemap não pode listar o que não responde 200 direto. O cache do servidor é de 10 minutos; se a página ainda é a velha,
espere ou confira com `?x=1` no endereço.

Se a mudança mexeu em página de redirecionamento: `curl -s https://www.projeto2050.com/<antigo>/` mostra o canonical e o `refresh` para o novo (`mudar-ou-tirar-pagina.md`).

No Search Console e no Bing (`rotina.md`, seção 1): envie o sitemap, inspecione o endereço novo e peça a indexação. A inspeção mostra o **canonical escolhido pelo Google**: se for outro endereço que o seu,
há sinal contraditório (canonical, redirecionamento, sitemap) para achar. No Search Console, a página só aparece no relatório de indexação depois de dias.

O Teste de Resultados Avançados do Google (https://search.google.com/test/rich-results) abre o endereço **no ar** e mostra os dados estruturados que ele leu.

## 3. Se algo falhar no ar

| O que | Primeira coisa a olhar |
|---|---|
| 404 numa página nova | O gerador rodou e o gerado foi commitado? O Pages terminou (`builds/latest`)? Barra no fim do endereço? |
| Texto velho no ar | Gerado velho (commit sem rodar o gerador) ou cache de 10 minutos |
| Canonical errado | O modelo ou o `index.html`; `testa-base-seo.js` |
| Sitemap sem a página | A fonte tem erro que o gerador recusou? O gerador recusado não escreve nada |
| `CLAUDE.md` com 200 | O `_config.yml` não está na raiz da `main` ou perdeu o `exclude` |
| Imagem de prévia quebrada | Caminho relativo; nome trocado; arquivo não commitado |

Corrija num novo commit, pelo mesmo caminho (PR), nunca editando o gerado à mão.
