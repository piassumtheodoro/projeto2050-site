# AEO e GEO: ser a resposta e ser citado

**AEO** é fazer a página responder a pergunta que o leitor digita, de um jeito que o buscador e o assistente possam mostrar como resposta.
**GEO** é ser a fonte que uma IA generativa (o resumo de IA do Google, o ChatGPT com busca, o Perplexity, o Claude, o Copilot) cita quando responde.
As duas dependem da mesma coisa: uma resposta completa e checável, numa página que o robô consegue ler.

**O que se sabe e o que não se sabe.** A leitura da primeira página do Google no Brasil (70 buscas, em 29/11/2026) e testes de respostas de IA mostraram:
o site novo ganha onde ninguém responde com a conta feita (custo de vida por país, "quanto preciso para viver de renda"); banco, corretora e fintech de
câmbio dominam "comprar dólar" e "dolarização"; escritório de advocacia domina "planejamento patrimonial"; o resumo de IA do Google apareceu nas 70 buscas
e cita sobretudo vídeo, rede social e portais grandes. **Isso não é volume de busca.** Nenhuma promessa de posição, de tráfego ou de citação entra no
texto nem na conversa com quem manda no site. Número de "ganho de visibilidade" de estudo ou de ferramenta não se repete: o estudo de Princeton
(2024) mostrou, num motor de laboratório, que citar fonte, trazer dado numérico e frase de especialista, em texto fluente, aumenta o quanto a fonte
aparece na resposta, e que **repetir a palavra de busca piora**. Use como direção, não como porcentagem.

## 1. O robô lê o HTML bruto

- **O fato que deve ser citado fica no HTML estático.** Os robôs de IA em geral não executam JavaScript. Por isso a tabela dos destinos está escrita no HTML
  (gerada do `PAISES` por `_ferramentas/gerar_tabela_destinos.js` e pelo bloco `destinos`) e não só dentro do simulador. O resultado do simulador não tem
  endereço: ninguém o cita. A resposta que importa vai em texto.
- **Os robôs podem ler tudo** (`tecnico.md`, seção 3). Para ser citado pelo ChatGPT, pelo Claude e pelo Perplexity, o robô de busca de cada um tem de poder
  rastrear a página; para o resumo de IA do Google, a página precisa estar indexada e elegível a snippet, sem requisito extra; o Copilot usa o índice do Bing.
  Por isso o sitemap e o pedido de indexação vão ao Search Console **e ao Bing** (`rotina.md`).
- **Não há como pedir citação.** Nenhum buscador de IA tem formulário. O caminho é página rastreável, boa resposta, fonte, autor e links apontando para ela.

## 2. A resposta curta: 40 a 60 palavras

É o trecho que o buscador e a IA copiam. Regras:

1. **Primeira frase: o número (artigo de "quanto") ou a definição (artigo de conceito).** "A conta do simulador dá cerca de US$ 2.349 por mês (R$ 12.680 no
   câmbio de referência)." ou "O dólar digital é um ativo digital que acompanha o valor do dólar." Não abra por notícia do dia, por anedota nem por "Neste artigo".
2. **Se entende sozinha**, sem o título e sem o resto: diz de qual vida (o padrão de vida no Brasil levado ao destino), de qual premissa (câmbio de referência,
   regra de retirada) e **quem diz** ("para o Tiago", "segundo a norma", "a conta do simulador dá").
3. **O número vem com a fonte ou a premissa**, no mesmo trecho. Aporte em dólar leva o valor em reais ao lado.
4. **Guarda a ressalva** ("por si só", "em regra", "na média nacional"). Corte enchimento, nunca a ressalva.
5. **O resultado é "a conta do simulador dá"**, nunca "o simulador indica" (lê como recomendação).
6. **Não repete o título** e não é frase de venda.

## 3. Perguntas no formato da busca

- A pergunta se escreve como a pessoa digita ("Quanto do patrimônio devo ter em dólar?"), não como o autor a formularia. Os `##` do corpo seguem a mesma lógica:
  cada um é uma pergunta do leitor, na ordem em que ele a faz, com a **resposta na primeira frase** da seção.
- No cabeçalho, de 3 a 6 `perguntas`, cada uma com resposta de 15 a 80 palavras, de uma a três frases, **sem fato novo** e legível solta (a IA a lê fora do artigo).
- **A palavra de busca** entra no título, na primeira frase do corpo, em dois ou três `##` e nas perguntas. Nas outras frases o assunto aparece por outro nome
  e a sigla é dita uma vez. Repetir cansa o leitor (já foi lido como cansativo) e não ajuda o buscador.
- **Uma pergunta, uma página.** Duas páginas na mesma busca se enfraquecem. A pergunta que já é de um artigo é citada em uma ou duas frases nas outras páginas, com link.
- Sugestões do próprio buscador, "as pessoas também perguntam" e o Search Console (`rotina.md`) dão as perguntas. Sem ferramenta paga, não invente volume.

## 4. FAQPage, sem promessa de destaque

As `perguntas` viram o `FAQPage` nos dados estruturados e a seção visível "Perguntas frequentes". O Google parou de mostrar o resultado enriquecido de
perguntas em maio de 2026. O `FAQPage` continua útil para as máquinas que leem o dado e para descrever a página, **mas nunca se promete destaque no Google**.
Nenhum texto "dos dados estruturados" pode diferir do visível (`dados-estruturados.md`).

## 5. Fato com fonte e data

- **Cada número vem de uma fonte aberta no dia**, com link no ponto da afirmação e `lido_em` verdadeiro: o decreto, a resolução, a página do órgão, a do emissor,
  o conjunto de dados do Banco Mundial. Resumo de blog, página de concorrente e "estudo" sem link não são fonte. Quem cita "o estudo da FGV" sem endereço perde.
- **Norma e imposto só com a fonte oficial aberta**, o texto compilado, o artigo certo, a data de leitura e a observação de suspensão ou de ação, se houver.
  Fato que a fonte diz com "poderá" não vira "é".
- **Notícia antiga se conta no passado** ("a notícia dizia que seria analisada"), porque o andamento pode ter mudado.
- **Número que envelhece leva o ano e a premissa**: "do zero, em 24 anos, de 2026 a 2050, no câmbio de referência de R$ 5,40". Prazo escrito com os anos.
- **De quem é cada número.** O câmbio de referência, a retirada de 0,4% ao mês e os 4% ao ano acima da inflação são **hipóteses do simulador**, não dados de
  mercado; o texto diz isso uma vez. Os níveis de preços são do Banco Mundial (2024, com base no ciclo de 2021 do Programa de Comparação Internacional, pela série
  do Our World in Data).
- **O que não se confirmou fica fora do texto.** Texto com fato inventado é pior que texto sem o fato.

## 6. Frases citáveis

Uma IA cita uma **frase completa, com número, comparação de dois lados e fonte**, que se entende fora da página. Escreva assim:

- Certo (números de exemplo, refaça na conta do dia): "A vida que custa R$ 20.000 por mês no Brasil custa US$ 4.486 em Portugal pelo poder de compra, e US$ 3.704 se for convertida pelo câmbio de referência."
- Errado: "É bem mais caro", "o resultado", "isso" (pronome solto), "a vida global" sem dizer o que é (termo que só a página usa).
- **Definição no começo** de cada conceito (Wikipédia ganha citação por isso): o termo, o que é, em uma frase. Termo técnico definido na primeira vez.
- **Comparação diz os dois lados** (mais do que o quê, de quando para quando). Concreto antes de abstrato: "em R$ 10 mil, são R$ 110".
- **Não use frase de efeito** ("o erro que todos cometem"): não responde nada e a IA não a cita.

## 7. A página de dados como fonte

`/dados/` é o ativo mais citável do site: a tabela do custo de vida em dólar em cada destino (hoje 65), com método, premissas, fontes, data e endereço fixo.

- Os valores saem da conta do simulador (`PAISES` e `CONFIG` do `index.html`) por código; **nenhum número da tabela é digitado à mão**. O gerador recusa
  valor em dólar escrito pelo time na `/dados/` que a tabela não gera, e o número de destinos do título e da descrição tem de ser o da contagem de `PAISES`.
- Tem o nó `Dataset` nos dados estruturados e a linha "Como citar esta tabela?". A licença CC BY 4.0 é a dos dados de origem; ela não se estende à tabela do site.
- **Revisão anual**, quando o Banco Mundial passa a um dado novo. Os artigos de país e o de quanto preciso para viver de renda linkam para ela, e ela para eles.
- Outras páginas não criam tabela concorrente. Se precisam do número, citam a `/dados/` com link.

## 8. Autor e entidade

Uma IA só recomenda o que reconhece. O site deve dizer **o mesmo** em todo lugar:

- **Assinatura**: "Por Tiago Piassum", com bloco do autor no fim (posto pelo gerador), link para o perfil e para as redes, e o nó `Person` nos dados estruturados.
  O nome completo (Tiago Piassum Theodoro) só no dado estruturado; no texto, "Tiago Piassum".
- **Um cargo só**: CEO da Rivool, descrita como `texto.md` manda, e a mesma frase sobre ela em toda parte. O vínculo com a Rivool é dito, com a frase de
  transparência, antes do link de indicação.
- **A posição do Tiago é dele**, em terceira pessoa, e aparece como tal ao lado da conta. Isso também protege: o número é de uma pessoa, não da empresa.
- **Nunca invente credencial, prêmio, cobertura de imprensa nem avaliação**, e nenhum `AggregateRating` ou `Review`. O livro tem coautores, e se escreve assim.
- **Entidade fora do site é trabalho do dono**: bios das redes com o mesmo nome, cargo e link para o site, vídeos com título no formato da busca e o simulador
  na descrição (o YouTube e o Instagram estão entre as fontes que o resumo de IA do Google mais cita), uma página sobre o fundador no site da Rivool linkando para
  este site. Wikipédia e Wikidata só quando houver cobertura independente sobre ele. Não compre link, não troque link em rede, não publique texto de IA em escala.

## 9. Consistência de números entre páginas

O mesmo número tem de ser o mesmo em toda página que o cita: a inicial, `/dados/`, os artigos de país, o de "quanto preciso para viver de renda", as perguntas e
os dados estruturados. Número divergente entre duas páginas faz a IA citar uma ou outra, e o leitor desconfiar das duas.

- A fonte do número é uma só: a conta do simulador (`CONFIG` e `PAISES`). O bloco `conta` e os blocos de destinos a calculam; o gerador e `testa-pagina.js`
  refazem a conta e comparam.
- **Número escrito à mão no texto é do redator.** Só se revê pelo aviso de premissa do gerador e pela revisão. Antes do commit, para cada número digitado
  (dólar, real, porcentagem, quantidade de destinos), refaça a conta com a fonte aberta ou com `python` e anote de onde veio.
- Mudou `CAMBIO`, `PPC`, `RETORNO_REAL_ANO`, `RETIRADA_MES` ou um nível de `PAISES`: rode `gerar_tabela_destinos.js`, o gerador e os testes; **releia todo
  número escrito à mão** nos artigos e nas páginas (`grep -n "US\$\|R\$" _artigos/*.md _paginas/*.md`) e atualize `atualizado` e `mudanca` de cada um que mudou.
- A **quantidade de destinos** sai da contagem de `PAISES` (hoje 65), nunca "66 países" nem outro número de memória.

## 10. O que as IAs tendem a citar, e o que o site faz com isso

| O que se vê nas respostas | O que o site faz |
|---|---|
| Página com **definição no primeiro parágrafo** e fórmula explícita | Resposta curta com a definição ou o número; conta passo a passo no bloco `conta` |
| **Um endereço por pergunta**, com a pergunta no título | Um artigo por busca, título na forma da busca |
| **Tabela estática** que se lê sem interagir | Bloco `tabela` e a tabela de `/dados/`, em HTML |
| **Fonte oficial com link**, data e autor com nome | `fontes` com `lido_em`, bloco do autor, `Person` |
| **Vídeo com título em forma de pergunta** (YouTube) e rede social | Vídeos do Tiago com o título da busca e o link do site (fora do repositório) |
| **Portal grande com matéria datada** | Data real e revisão por trimestre; o site não tenta ser portal |

## 11. O que não fazer

- Repetir a palavra de busca para "otimizar". Piora.
- Criar `llms.txt`, página de "perguntas para a IA" ou texto escondido para robô.
- Prometer posição, destaque, "ser a primeira resposta da IA", ou número de ganho de tráfego.
- Texto genérico de IA em escala. Cada página tem dado e texto próprios; 60 versões da mesma frase com o nome do país trocado são conteúdo duplicado.
- Criar página só para pegar uma busca que o site não consegue responder bem (ranking de conta, notícia de câmbio, assunto de advogado).
- Mudar `atualizado` sem mudar o texto.

## 12. Como saber se funcionou

Pelo **Search Console** (impressões, cliques, posição e as buscas que trazem gente, e o relatório de IA, quando existir) e pelo teste das perguntas nas IAs, na
`rotina.md`. O resultado de uma mudança de texto aparece em semanas, não em dias; não conclua nada antes de duas a quatro semanas.
