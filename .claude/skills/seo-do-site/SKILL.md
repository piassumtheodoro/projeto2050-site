---
name: seo-do-site
description: Mantém o SEO, o AEO (respostas para buscadores e assistentes) e o GEO (ser citado por IAs generativas) do site do Projeto 2050 em dia e sem perder indexação. Use em QUALQUER mudança de conteúdo do site www.projeto2050.com, antes do commit, ou seja, mudança de texto, título, descrição, resposta curta, perguntas, endereço (slug), página nova, artigo novo ou editado, remoção ou troca de endereço de página, troca de imagem (capa, prévia de compartilhamento), mudança na página inicial, no menu, no rodapé, no robots.txt, no sitemap, na página 404 ou nos dados estruturados. Use também na rotina mensal (leitura do Search Console), na revisão trimestral e anual dos textos e quando uma página cair do índice. Cobre o fluxo de um artigo ou página nova (pauta, ficha de fatos, redação, revisão, conferência) e o que fazer depois do merge (sitemap, pedido de indexação, conferência no ar).
---

# SEO, AEO e GEO do site do Projeto 2050

O site é uma página estática no GitHub Pages, de um site novo e sem links de fora. O que ele tem para ganhar busca é o dado próprio (o
simulador e a tabela de destinos), a fonte oficial aberta no ponto da afirmação, o autor que assina e a data real. Uma mudança descuidada
custa caro e demora a voltar: endereço trocado sem redirecionamento, canonical errado ou HTML velho no ar tiram a página do índice.

**Esta skill é o fluxo. Os detalhes estão em `referencias/`, um arquivo por assunto.** Abra o arquivo no passo que o manda abrir.

## O que cada tipo de mudança toca

| A mudança | Leia (além do fluxo abaixo) |
|---|---|
| Texto, título, descrição, resposta curta ou perguntas de artigo ou página | `pagina-e-artigo.md`, `aeo-e-geo.md`, `texto.md` |
| Página de produto (`modelo: produto`: `/assinatura/`, `/consultoria-global/`, `/jovem-2050/`), texto ou página nova | `pagina-e-artigo.md` (coluna "Página de produto"), `texto.md`, `_ferramentas/LEIA-ME-blog.md` ("Como entra uma página de produto") |
| Arquivo de `js/` ou de `css/` | `tecnico.md` (seção 9) e `conferencia.md` |
| Artigo novo ou página nova | `fluxo-editorial.md`, e todas as de cima |
| Endereço (slug), troca ou remoção de página ou de artigo | `mudar-ou-tirar-pagina.md` **antes de tudo** |
| Imagem (capa, prévia de compartilhamento, imagem do corpo) | `pagina-e-artigo.md` (seção Imagens), `tecnico.md` |
| `index.html` (texto, título, descrição, menu, rodapé, perguntas) | `tecnico.md`, `dados-estruturados.md`, `texto.md` |
| `robots.txt`, `sitemap.xml`, `404.html`, `CNAME`, `_config.yml` | `tecnico.md` |
| Nome, logo, ícone ou prévia do site; cabeçalho e rodapé das páginas geradas | `tecnico.md` (seções 10 e 11), `dados-estruturados.md` |
| Dados estruturados (JSON-LD) | `dados-estruturados.md` |
| Rotina mensal, revisão vencida, página que caiu do índice | `rotina.md` |
| Conferir antes do commit ou no ar | `conferencia.md` |

## O fluxo

### 1. Antes de mexer

1. **Diga em uma frase o que muda e o que isso toca** (a tabela acima). Se toca endereço, pare e abra `mudar-ou-tirar-pagina.md`.
2. **Uma busca, uma página.** Veja o que já existe para a busca que você quer atender:
   `grep -h "^titulo:" _artigos/*.md _paginas/*.md`. Se já há página ou artigo para ela, atualize esse, não crie outro
   (duas páginas na mesma busca disputam entre si). O leitor pode ser mandado ao irmão por link interno.
3. **Garanta que o ponto de partida está verde.** `node _testes/testa-base-seo.js` e `node _testes/testa-pagina.js`
   (segundos). Se algo já falha antes de você mexer, diga e não conserte no meio.
4. **Fato novo precisa de fonte aberta no dia.** Número, lei, data e nome só entram com fonte oficial aberta e data de leitura
   (`aeo-e-geo.md`, `fluxo-editorial.md`). Fato de produto da Rivool só o que já está no site; o resto se pergunta a quem aprova.

### 2. Durante

5. **Edite a fonte, nunca o gerado.** Texto em `_artigos/<slug>.md` ou `_paginas/<slug>.md`; página inicial em `index.html`.
   O contrato dos campos e das faixas de tamanho está em `pagina-e-artigo.md`.
6. **Título, descrição e resposta curta como a busca é digitada** (`pagina-e-artigo.md` e `aeo-e-geo.md`): a busca na frente, o número ou a
   definição na primeira frase, sem repetir a palavra de busca frase após frase.
7. **Escreva dentro das regras de texto** (`texto.md`): "você", verbo de explicar, sem travessão, sem dois-pontos, sem promessa,
   termo técnico definido na primeira vez.
8. **Fonte com link no ponto da afirmação** e `lido_em` verdadeiro. Número que o simulador calcula sai do bloco `conta`, não de digitação.
9. **Links internos** de 3 a 6 quando há irmãos, só para páginas que existem; o simulador como `[texto](/#sim)`.
10. **Datas reais.** `atualizado` só muda quando o texto mudou e alguém conferiu os números, e então `mudanca` diz o que mudou.
11. **Imagem nova ou trocada** com texto alternativo que descreve a cena, nos tamanhos de `pagina-e-artigo.md`. Imagem de compartilhamento
    com endereço completo e sem redirecionamento (`tecnico.md`).
12. **Rode o gerador** depois de qualquer mudança em `_artigos/` ou `_paginas/`; se mexeu em `PAISES` do `index.html` ou no `CONFIG` de `js/config.js`, rode antes
    `node _ferramentas/gerar_tabela_destinos.js`, e se mexeu nas perguntas de `#faq`, `node _ferramentas/gerar_dados_estruturados.js`.

### 3. Antes do commit

13. **A checagem completa** de `conferencia.md`: gerador duas vezes sem diferença, os testes (inclusive `testa-cadastro.js`), `medir.py`, grep de travessão,
    e o roteiro no navegador (1.280 e 390 px, sem janela, `script.google.com` interceptado; nas páginas de produto, também a janela de cadastro). **Olhe cada print**, página inteira.
14. **Dados estruturados** batem com o texto visível (`dados-estruturados.md`): mesma pergunta, mesma resposta, mesma data.
15. **Sitemap**: o gerador reescreve; confira que a página nova entrou e que nenhum endereço publicado saiu.
16. **Repositório público.** Nada de dado pessoal, credencial, e-mail, valor interno, dúvida jurídica ou de produto no texto, no commit
    nem em arquivo novo. Arquivo de trabalho (ficha de fatos, revisões) fica fora do repositório.
17. **Um commit** com a fonte e o gerado juntos. A mensagem diz o que mudou no conteúdo e por quê, em português, no estilo do histórico
    (`git log --oneline -10`).

### 4. Depois do merge

18. **Espere o Pages publicar** (alguns minutos; o cache do servidor é de 10 minutos) e confira no ar com `conferencia.md`: status 200 de
    cada endereço novo ou mudado, canonical, sitemap, a página de erro.
19. **Mande o sitemap** quando ele mudou e **peça indexação** da página nova ou muito mudada no Search Console e no Bing (`rotina.md`).
20. **Anote a data** da próxima revisão (`revisao`: trimestral ou anual) e, se a mudança era de uma busca importante, a data de olhar o
    Search Console (de 2 a 4 semanas depois).

## Regras que não se negociam

Cada uma protege algo na indexação ou na citação por IA; o motivo está ao lado.

- **Endereço oficial com `https://www.projeto2050.com/`**: o endereço sem www redireciona; canonical que aponta para ele dá sinal contraditório.
- **Endereço publicado não muda e não some sem redirecionamento**: o link, o índice e as citações apontam para ele.
- **O gerador roda em toda mudança de fonte**: o Pages publica o que está na branch, e o HTML velho vai ao ar sem aviso.
- **Um só `h1`, um só canonical, um só bloco de dados estruturados por página**: sinal duplicado confunde o buscador.
- **Resposta curta de 40 a 60 palavras, completa sozinha**: é o trecho que o buscador e a IA citam.
- **Número digitado igual ao da conta**: dois números diferentes para a mesma pergunta tiram a confiança do site e a citação.
- **Fato que deve ser citado fica no HTML**, nunca só em JavaScript: robô de IA lê o HTML bruto.
- **Data real**: atualização em lote, sem mudança de texto, tira a credibilidade da data.
- **Nenhuma promessa, garantia, previsão de câmbio ou ordem ao leitor**: é tema de dinheiro, e o texto é citado fora de contexto.
- **O formulário nunca se envia em teste.**

## Erros que já aconteceram

Estão aqui para não se repetirem. Cada um virou teste ou regra.

1. **Canonical e `og:url` sem `www`.** A página inicial apontava para o endereço que redireciona. O Lighthouse deu 100 em SEO e
   escondeu o erro, porque só confere se o endereço é válido. Hoje `testa-base-seo.js` confere.
2. **HTML do blog velho no ar** porque o merge saiu sem rodar o gerador. Hoje o teste "o repositório está gerado" acusa.
3. **Número digitado que diverge da tabela.** Um texto dizia "uma vida de R$ 20.000 no Paraguai", que contradizia o número da conta: o
   custo do simulador é o do padrão de vida no Brasil levado ao destino. Na página `/dados/` o gerador agora recusa valor em dólar
   que a tabela não gera.
4. **`<` num título apagava a página.** O JSON-LD ficava quebrado. O gerador escapa `<` como `<`; mesmo assim, evite `<`, `>` e `&`
   em título e descrição e confira o HTML gerado.
5. **Número de tabela convertido pelo YAML** (célula que parece número virava número, e perdia a forma escrita) e **célula com vírgula
   quebrando a linha**. O gerador agora lê tabela e números como texto; célula com vírgula vai entre aspas duplas.
6. **Constante do simulador lida errado, em silêncio.** Hoje o gerador recusa o `CONFIG` ou o `PAISES` que não consegue ler.
7. **Slug `blog` substituiu o índice**, e um nome que só muda de caixa quebrava a escrita no Windows e no Mac. Hoje há lista de nomes
   reservados e comparação sem diferenciar caixa.
8. **Dois-pontos e travessão no corpo e no cabeçalho** barraram artigos na revisão. O gerador recusa (T1 e T2).
9. **"66 países"** no lugar da contagem de `PAISES`. O número de destinos sai da contagem, nunca de memória.
10. **"ICP 2024" como fonte.** O ciclo de 2024 do Programa de Comparação Internacional não foi publicado: os níveis de 2024 do Banco
    Mundial têm como base o de 2021. Escreva como `texto.md` manda.
11. **Caminho relativo na página de erro.** A `404.html` é servida em qualquer endereço quebrado, e `img/x.png` apontava para o lugar
    errado. Na `404.html` e em tudo que vive em subpasta, caminho absoluto a partir da raiz.
12. **Frase de custo ou de IOF sem mês e ano** e percentual de custo da Rivool: barram na revisão (`texto.md`).
13. **Atualização em lote.** Mudar `atualizado` em vários artigos sem mudar o texto. Só o texto conferido muda a data.
14. **Duas páginas para a mesma busca** (comum em concorrentes). Uma pergunta, um artigo.
15. **Promessa disfarçada**: "protege o patrimônio", "tranquilidade", "dormir em paz", "como renda fixa".
16. **`index.html` mudou e o `dateModified` ficou velho.** O sitemap leva a data de lá. Mudou conteúdo da inicial, atualize o `dateModified`.
17. **Mapa do site enviado antes de existir.** O `/sitemap.xml` só existe no ar depois do merge; envie depois.
18. **Cache do script e do CSS.** Um `.js` ou `.css` sem `?v=` (ou com o `?v=` velho no `index.html`) fica 10 minutos em cache no Pages, e um HTML novo
    com o arquivo velho quebrava a home e a janela de cadastro. Hoje o `?v=` é o começo do sha256 do arquivo, o gerador carimba o das páginas
    geradas, e o do `index.html`, à mão, é cobrado por teste (`tecnico.md`, seção 9).
19. **O botão principal ou o título do topo dependendo de JavaScript.** O botão "Fazer meu planejamento global" estava num cartão `hidden` que só o script do globo mostrava: sem JavaScript, ou com o script falhando antes, o topo ficava sem botão. Regra: **o H1 e o botão principal existem visíveis no HTML**; o script só preenche o que enfeita (hoje, o país em foco e a lista). Hoje `testa-pagina.js` (grupo S1) cobra.

## Referências

| Arquivo | O que tem |
|---|---|
| `referencias/tecnico.md` | Endereço oficial, canonical, robots, sitemap, 404, HTTPS, o que o Pages publica, o que quebra indexação |
| `referencias/pagina-e-artigo.md` | O contrato de artigo, de página própria e de página de produto: campos, faixas, corpo, blocos, links, imagens, datas, revisão |
| `referencias/aeo-e-geo.md` | Resposta curta, perguntas, FAQPage, fatos citáveis, a página de dados, autor, consistência, o que as IAs citam |
| `referencias/dados-estruturados.md` | Os nós usados e quando cada um entra; como validar |
| `referencias/mudar-ou-tirar-pagina.md` | Trocar endereço, redirecionar no Pages, tirar página |
| `referencias/texto.md` | Tom, proibições, como descrever a Rivool e o Tiago, regras T1 a T7 |
| `referencias/conferencia.md` | Testes, gerador, navegador, o que olhar no print, o que conferir no ar |
| `referencias/rotina.md` | Pós-merge, leitura mensal, revisão trimestral e anual, perguntas nas IAs, página que caiu |
| `referencias/fluxo-editorial.md` | Como um artigo ou página nasce, e qual modelo faz cada papel |
| `scripts/` | `medir.py` (faixas), `roteiro_navegador.py` (navegador sem janela), `compor_capa.py` (capa) |
