# Técnico: endereço, canonical, robots, sitemap, 404, HTTPS e o Pages

Tudo aqui vale para toda mudança. Quando alguma coisa daqui quebra, o site perde indexação sem aviso, e a volta leva semanas.

## 1. O endereço oficial

**`https://www.projeto2050.com/`**: com `https`, com `www`, com barra no fim, minúsculo, sem acento, sem data no caminho.

- O apex `projeto2050.com` e o `http://` respondem 301 para o `www`. Um canonical que aponta para o endereço que redireciona dá ao buscador dois
  sinais que se contradizem, e ele pode escolher a versão sozinho.
- **Onde o endereço oficial aparece, sempre igual:** `<link rel="canonical">`, `og:url`, `og:image`, cada `<loc>` do sitemap, cada `@id` e `url` dos dados
  estruturados, a linha `Sitemap:` do `robots.txt`, e todo link de fora (bio de rede, descrição de vídeo, mensagem a jornalista).
  Link de fora com origem: `https://www.projeto2050.com/?utm_source=<rede>&utm_medium=bio`.
- **Link interno** é do tipo `/blog/<slug>/` (a partir da raiz, com barra no fim). O gerador recusa o link interno com endereço absoluto do
  próprio site, relativo, ou para pasta que o site não publica.
- **Caminho relativo quebra em subpasta.** `img/x.png` dentro de `/blog/<slug>/` aponta para o lugar errado. Fora da raiz e na `404.html`, só
  caminho a partir da raiz (`/img/x.png`). A `404.html` é servida em qualquer endereço quebrado.
- O arquivo **`CNAME`** (conteúdo `www.projeto2050.com`) é o domínio personalizado do Pages. **Nunca apague nem edite.**

Teste: `node _testes/testa-base-seo.js` confere canonical e `og:url` da página inicial, a ausência de `projeto2050.com` sem `www` no `<head>`,
o `robots.txt`, o `sitemap.xml` e a `404.html`.

## 2. Canonical, título e descrição

- **Um só canonical por página, apontando para ela mesma.** Artigo, página própria, índice e categoria saem do modelo em `_modelos/`, e o
  gerador preenche. Na página inicial é à mão, no `index.html`.
- **Parâmetro de origem não cria duplicata** (`?utm_source=...`), porque o canonical é fixo. Não ponha parâmetro no canonical.
- **`<title>`**: até 60 caracteres. No artigo e na página, o gerador junta ` | Projeto 2050` quando o total cabe em 60 e deixa sem o sufixo quando
  não cabe. O título do campo `titulo` tem de 20 a 60 caracteres, com a busca na frente (`pagina-e-artigo.md`).
- **`<meta name="description">`**: de 120 a 160 caracteres; no artigo vem do `resumo` (120 a 155). Igual ao `og:description`.
- **Prévia de compartilhamento**: `og:image` com endereço completo e **sem redirecionamento**. A página inicial e as páginas próprias usam
  `https://www.projeto2050.com/img/previa-2.jpg` (1.200 por 630); o artigo usa a capa `img/blog/<slug>.jpg` (1.200 por 675). Todo `og:image` leva
  `og:image:alt`. As páginas de produto usam a mesma `img/previa-2.jpg`. Trocou a imagem de uma prévia: o WhatsApp, o LinkedIn e o Facebook guardam a antiga em cache. Troque o endereço do arquivo ou
  peça a nova leitura nas ferramentas deles.
- **`<html lang="pt-BR">`** em toda página; `og:locale` `pt_BR`; `og:site_name` `Projeto 2050`.
- **Nenhum `noindex` no que deve ser achado.** Só a `404.html` leva `noindex`. Se um modelo ganhou `noindex` por engano, a página some do índice.

## 3. robots.txt

```
User-agent: Googlebot
User-agent: Google-Extended
User-agent: Bingbot
User-agent: OAI-SearchBot
User-agent: ChatGPT-User
User-agent: GPTBot
User-agent: Claude-SearchBot
User-agent: Claude-User
User-agent: ClaudeBot
User-agent: PerplexityBot
User-agent: Perplexity-User
User-agent: Applebot
User-agent: Applebot-Extended
Allow: /
Disallow: /receptor/

User-agent: *
Allow: /
Disallow: /receptor/

Sitemap: https://www.projeto2050.com/sitemap.xml
```

- **Robô com grupo próprio ignora o `*`**, então toda proibição vai nos dois grupos. Nome de robô novo se confere na documentação da empresa antes de entrar.
- **Nunca `Disallow: /`** e nunca bloqueio por agente sem decisão de quem manda no site. Os robôs de busca e de resposta das IAs (o de busca do
  ChatGPT, o do Claude, o do Perplexity, o do Google e o do Bing) precisam ler a página para citar, e os de treino também estão liberados de propósito.
- `Disallow: /receptor/` só tira do rastreio a pasta do código do Apps Script; não a esconde (o repositório é público).
- **`llms.txt` existe**, na raiz, gerado pelo `gerar_blog.py` (nunca edite à mão). A parte escrita à mão mora em `_modelos/llms.txt`, e as listas saem do cabeçalho
  de cada página e artigo, com os mesmos endereços do `sitemap.xml`. Não se espera ganho medido dele.
- Mudar o `robots.txt` é rara e mexe em tudo: rode `testa-base-seo.js` e confira o arquivo no ar.

## 4. sitemap.xml

- **Gerado pelo `gerar_blog.py`. Não edite à mão**, o gerador reescreve o arquivo inteiro. Ordem: página inicial, `/privacidade/`, páginas
  próprias (em ordem de slug), `/blog/`, categorias, artigos.
- **`<loc>` sempre `https://www.projeto2050.com/...` com barra no fim.** O teste recusa qualquer outro.
- **`<lastmod>`**: artigo e página, o campo `atualizado`; a página inicial, o `dateModified` do JSON-LD do `index.html`; `/privacidade/`, a data de
  "Atualizada em" da política; o índice e a categoria, o maior `atualizado` dos artigos deles. A data só muda quando o texto muda. Data que muda
  sem motivo faz o Google ignorar o campo. Mexeu no conteúdo da página inicial: suba o `dateModified` e rode o gerador.
- **Só entra endereço que responde 200 e é indexável.** Nunca a `404.html`, nunca página antiga que virou redirecionamento.
- **A trava E4**: o gerador recusa se um `/blog/<slug>/` do sitemap atual sumiu. Endereço publicado não some.
- Sitemap é enviado no Search Console e no Bing quando muda (`rotina.md`). O arquivo só existe no ar depois do merge.

## 5. 404.html

- É a página de erro do Pages (`custom_404`). Tem `noindex`, título "Página não encontrada · Projeto 2050", um `h1` e um botão para a página inicial.
- **Só caminho absoluto** (`/fontes/...`, `https://www.projeto2050.com/...`): ela aparece em qualquer endereço. O teste acusa caminho relativo.
- Está fora do sitemap, e nenhum link do site aponta para ela.

## 6. HTTPS, o Pages e o que ele não faz

- O Pages está em modo `legacy` (Jekyll), publicando a branch `main`, pasta `/`. Confira o estado com `gh api repos/:owner/:repo/pages`
  (campos `build_type`, `https_enforced`, `https_certificate`, `cname`, `status`).
- **HTTPS obrigatório** ("Enforce HTTPS", em Configurações, Pages) pede conta de administrador do repositório. Se `https_enforced` está `false`,
  `http://www.projeto2050.com/` responde 200 sem redirecionar, e a mesma página existe em dois endereços. Peça a quem administra o repositório.
  Depois de ligado: `curl -sI http://www.projeto2050.com/` deve dar 301 para `https://www.projeto2050.com/`.
- **O que o GitHub Pages não faz**, e por isso não se promete: redirecionamento 301 do servidor (ver `mudar-ou-tirar-pagina.md`), cabeçalho HTTP
  próprio (HSTS, `X-Robots-Tag`, `Link`), cache maior que os 10 minutos que ele impõe, resposta diferente por país ou por robô.
- **Publicação**: o merge na `main` publica sozinho em alguns minutos. Acompanhe com `gh api repos/:owner/:repo/pages/builds/latest`
  (campo `status`: `built`). Cache de 10 minutos: confira no ar com `curl` e, se preciso, com `?x=1` no endereço.

## 7. O que o Pages publica e o que não publica

O Jekyll **não publica** arquivo nem pasta que começa com `_` ou `.` (por isso `_artigos/`, `_paginas/`, `_ferramentas/`, `_modelos/`, `_testes/`,
`.github/`, `.claude/` e `.gitignore` dão 404 no site). **Publica todo o resto da raiz**, e um `.md` sem cabeçalho YAML é publicado como está
e também convertido em `.html` (por isso `receptor/LEIA-ME.md` e `receptor/LEIA-ME.html` respondem 200).

- Arquivo na raiz ou em pasta sem `_` é **público e rastreável**. Tudo no repositório já é público de qualquer jeito (o repositório é público).
- O `_config.yml` da raiz lista em `exclude` o `CLAUDE.md` e o `.claude`, para o `CLAUDE.md` não sair em `/CLAUDE.md` e `/CLAUDE.html`. Se criar
  outro `.md` na raiz que não deva ser público, ponha o nome lá. Depois do merge, confira: `curl -s -o /dev/null -w "%{http_code}" https://www.projeto2050.com/CLAUDE.md`
  tem de dar 404.
- Pasta nova com página própria: só quando o gerador a cria. Pasta solta com `index.html` à mão é a exceção do redirecionamento
  (`mudar-ou-tirar-pagina.md`).

## 8. O que quebra indexação

Se a mudança faz qualquer item abaixo, pare.

| O que | Por que quebra |
|---|---|
| Mudar ou apagar o endereço de página no ar sem redirecionamento | O índice e os links apontam para um endereço que passa a dar 404 |
| Canonical ou `og:url` sem `www`, com `http`, sem barra, ou apontando para outra página | O buscador escolhe a versão sozinho |
| `noindex` ou `Disallow: /` fora da 404 | A página sai do índice |
| Sitemap com endereço que dá 404, redireciona, ou tem `noindex` | Sinal contraditório; o Search Console acusa |
| Página que existe e nenhum link interno leva a ela (órfã) | O robô não a descobre |
| HTML gerado velho (merge sem rodar o gerador) | O texto novo não vai ao ar, ou vai metade |
| Texto que só existe em JavaScript | Robô de IA lê o HTML bruto e não vê |
| Dados estruturados que dizem outra coisa que o texto visível | O buscador desconfia da página inteira |
| `CNAME` alterado ou apagado | O domínio personalizado cai |
| `og:image` relativo, quebrado ou com redirecionamento | A prévia some no WhatsApp, no Instagram e no LinkedIn |
| Script novo e pesado no `<head>` da inicial | O celular passa do limite do LCP (de 2,5 s) e perde nota |
| Título repetido ou descrição repetida em duas páginas | As duas disputam a mesma busca |
| Mudar o endereço de um arquivo de imagem em uso sem trocar as referências | Imagem quebrada em página e prévia |

## 9. Velocidade e peso, o suficiente

- O celular é o que importa (o tráfego vem do Instagram). A página inicial fica perto do limite do LCP no celular; nada de peso novo nela.
- Imagem nova: `webp` ou `jpg` otimizado, com `width` e `height`, `loading="lazy"` (menos a primeira da tela), e `srcset` quando há versão pequena.
- Medição de visitas: `js/medicao.js` (Google Analytics 4), em todas as páginas menos a política de privacidade, com `defer` e menos de 3 KB; o `gtag.js` do Google só é baixado depois do
  `load`, e só em projeto2050.com. Do endereço vão ao Google apenas os parâmetros de campanha (`utm_*`, `gclid`, `gbraid`, `wbraid`), nunca o `ref_lead`; com `utm_source` `blog` ou `site` (link
  interno), nenhum `utm_*` vai. Endereço e página anterior entram por `gtag("set", ...)`, o primeiro item da fila: no `config` a tag do Google ignora.
  Evento novo entra pela função `evento()` de `js/cadastro.js` e pelo mapa do `medicao.js`; a política de privacidade acompanha o que o site carrega.
- O CSS da inicial está dentro do `index.html`. O estilo comum das outras páginas está em `css/site.css` (extraído do `<style>` da inicial,
  com teste que compara os tokens), `css/blog.css` e `css/produto.css`. Mudou o estilo da inicial: a extração acompanha, e o teste `test_15_1_03` diz de que lado mudou.
- **Os scripts da inicial e das páginas de produto estão em `js/`** (`config.js` com o `CONFIG`, `cadastro.js` com o formulário, `movimento.js` com a animação),
  fora do `index.html`. Texto que deve ser citado continua no HTML: o script só abre a janela e anima.
- **Cache e `?v=`.** O Pages guarda arquivo por 10 minutos, então todo `<script src>` e todo `<link>` de CSS levam `?v=` com os 8 primeiros caracteres do sha256 do
  arquivo (fim de linha LF). O gerador carimba as páginas que escreve; **no `index.html` o `?v=` dos scripts é à mão** (o do `medicao.js`, também na `404.html`), e o teste falha enquanto não bate com o
  arquivo. Mexeu em `js/` ou `css/`: atualize o `?v=` no `index.html` e rode o gerador de novo (o comando para ver o valor está no LEIA-ME do gerador, seção "Os scripts comuns e a versão deles").

## 10. O que muda quando se mexe no `index.html`

O `index.html` é a única página escrita à mão. O gerador **lê** dele o menu, o rodapé, o `PAISES` e o `dateModified`, lê o `CONFIG` de `js/config.js` e recusa quando
não acha uma dessas partes.

- Menu de sete itens e o corte de 1.220 px em `css/site.css` andam juntos.
- **O cabeçalho e o rodapé das páginas geradas vêm de `_modelos/cabecalho.html` e `_modelos/rodape.html`**; o rodapé da inicial continua à mão no `index.html`. As colunas de links do rodapé são fixas nos dois
  lugares: link novo ali pede a mesma mudança no `index.html` e em `_modelos/rodape.html` (o teste `test_links_das_colunas_do_rodape_batem_com_os_da_pagina_inicial` confere). O `rodape_html` do gerador só
  monta o fim do rodapé (©, "Voltar ao topo"), a política e as redes.
- `PAISES` (no `index.html`) ou `CONFIG` (em `js/config.js`: câmbio, paridade, retorno, retirada) mudou: rode `node _ferramentas/gerar_tabela_destinos.js`, o gerador, e os testes. Os
  números digitados nos textos que dependem deles se revisam (o gerador avisa "a conta mudou com as premissas").
- Perguntas de `#faq` mudaram: `node _ferramentas/gerar_dados_estruturados.js`, porque o `FAQPage` do JSON-LD tem de ser igual às perguntas visíveis.
- **`_testes/testa-pagina.js` guarda os textos finais da inicial** (título, descrição, títulos de seção). Mudar um deles pede mudar o teste junto, de
  propósito, para a mudança ser vista. Mudança de escopo da inicial (seções, tabela, perguntas) é decisão de quem manda no site, não de quem edita.

## 11. Marca, ícone e prévia

- **O nome do site é "Projeto 2050"**: `<title>`, `og:site_name`, `WebSite.name` e `Organization.name` (o nó `#projeto2050`) dizem "Projeto 2050". **"2050 Wealth" é a empresa do Tiago que faz a Consultoria Global, a logo e o `alternateName`**
  do `Organization` (na inicial e no `publisher` das páginas geradas). Não se troca um pelo outro sem decisão de quem manda no site, porque muda o nome que o buscador mostra nos resultados.
- **Os arquivos de hoje**: `img/icone-2050.png` (ícone da aba), `img/icone-2050-180.png` (`apple-touch-icon` e `logo` do `Organization`) e `img/previa-2.jpg` (prévia de compartilhamento, 1.200 por 630).
  Toda página escrita à mão (`index.html`, `privacidade/`, `404.html`) e todo modelo de `_modelos/` cita o ícone; a `404.html` leva `noindex` e não leva `og:`.
- **Trocar um desses arquivos**: o recomendado é **manter o arquivo antigo no ar** (a URL velha continua valendo para quem a guardou em cache, em marcador ou em dado estruturado indexado). Se ele sair,
  renove a prévia nos depuradores de compartilhamento (Facebook, LinkedIn) e peça de novo a indexação da inicial no Search Console. O teste de `testa-base-seo.js` cobra que todo ícone e toda imagem
  de prévia citados (nas páginas, nos modelos e no JSON-LD da inicial) existam no repositório.
