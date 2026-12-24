# Projeto 2050: o site

Site do simulador "Sua vida global" e do blog do Tiago Piassum, em https://www.projeto2050.com/ (sempre com www, https e barra no fim).
É estático, publicado pelo GitHub Pages a partir da raiz da `main`, sem servidor e sem redirecionamento do lado do servidor.

- `index.html`: a página inicial e o simulador. **Não é gerado**; edita-se à mão.
- `_artigos/*.md` e `_paginas/*.md`: o texto do blog e das páginas próprias (`/dados/`, `/dolarizar-patrimonio/`) e das páginas de produto
  (`modelo: produto`: `/assinatura/`, `/consultoria-global/`, `/jovem-2050/`). Fonte.
- `blog/`, `/dados/`, `/dolarizar-patrimonio/`, `/assinatura/`, `/consultoria-global/`, `/jovem-2050/`, `sitemap.xml` e `llms.txt`: **gerados** por
  `_ferramentas/gerar_blog.py`. Nunca edite à mão.
- `js/` (`config.js`, `cadastro.js`, `movimento.js`, `medicao.js`) e `css/`: **não são gerados**; edita-se à mão. A home e as páginas de produto carregam os
  três primeiros. O `medicao.js` (Google Analytics 4, sem dado pessoal) vai, com `defer`, nos cinco modelos, no `index.html` e na `404.html`; a política
  de privacidade não leva script nenhum. O `CONFIG` do simulador está em `js/config.js`, não mais no `index.html`.
- `_modelos/`: os modelos das páginas geradas, inclusive `cabecalho.html` e `rodape.html` (o cabeçalho e o rodapé delas; o da inicial é à mão no `index.html`).
- `receptor/`: o Apps Script que recebe os leads. Não se mexe nele numa mudança de conteúdo.
- `.claude/skills/seo-do-site/`: a skill de SEO, AEO e GEO deste site.

## A regra principal

**Toda mudança de conteúdo, título, descrição, endereço, página, artigo, imagem de compartilhamento ou dado estruturado passa pela skill
`seo-do-site` antes do commit.** Abra `.claude/skills/seo-do-site/SKILL.md` e siga o fluxo. A mudança que só mexe em estilo ou no código
do simulador, sem tocar em texto, endereço, imagem ou dado estruturado, não precisa dela.

## Comandos

```
python -X utf8 _ferramentas/gerar_blog.py            # depois de mexer em _artigos/ ou _paginas/; rode duas vezes, a segunda não muda nada
python -X utf8 -m unittest discover _testes          # o gerador (demora cerca de um minuto)
node _testes/testa-base-seo.js                       # canonical, robots, sitemap, 404
node _testes/testa-pagina.js                         # a página inicial
node _testes/testa-cadastro.js                       # a janela de cadastro (js/cadastro.js)
python -X utf8 .claude/skills/seo-do-site/scripts/medir.py   # faixas de tamanho dos artigos e das páginas
```

Primeira vez: `pip install -r _ferramentas/requisitos.txt`.

## Regras do repositório

- **O repositório é público.** Nenhum dado pessoal, e-mail, credencial, valor interno, dúvida jurídica ou de produto, nem rascunho de
  ficha de fatos entra nele, nem em comentário, nem em mensagem de commit. Arquivo de trabalho fica fora do repositório.
- **Mudou um arquivo de `js/` ou de `css/`? Atualize o `?v=` dele no `index.html`** (os testes cobram). O do `medicao.js` está também na `404.html`. O `?v=` são os 8 primeiros caracteres do
  sha256 do arquivo, sem CR; o gerador carimba o das páginas que escreve, o `index.html` é à mão. Como calcular: seção "Os scripts comuns e a
  versão deles" de `_ferramentas/LEIA-ME-blog.md`.
- **Rode o gerador depois de mexer em `_artigos/` ou `_paginas/`** e commite a fonte e o gerado juntos. O Pages publica o que está na
  branch: sem o gerador, vai ao ar o HTML velho.
- **O nome do site é "Projeto 2050"** (`<title>`, `og:site_name`, `WebSite.name`, `Organization.name`); "2050 Wealth" é a logo e o `alternateName`. Não se troca um pelo outro sem decisão de quem manda no site. Ícone e prévia: `referencias/tecnico.md`, seção 11.
- **Endereço publicado não muda.** Artigo e página no ar mantêm o endereço. Troca ou remoção segue `referencias/mudar-ou-tirar-pagina.md`.
- **O formulário do site nunca se envia em teste.** No navegador, intercepte `script.google.com` antes de qualquer clique.
- Mexer em `receptor/`, inclusive no `LEIA-ME` dele, publica o receptor no merge, com a credencial guardada no repositório. Fora de uma tarefa do
  receptor, não toque.
- Texto do site: português do Brasil, "você", sem travessão, sem dois-pontos onde o gerador recusa, sem promessa. Regras em
  `referencias/texto.md`.
- Nunca faça push na `main`, merge ou PR sem pedido de quem manda no repositório.
