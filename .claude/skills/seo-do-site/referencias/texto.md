# Regras de texto do site

Valem para artigo, página própria, página inicial, descrição, resposta curta, perguntas, texto de botão, legenda de tabela, texto alternativo e mensagem de
commit que descreve conteúdo. Cada regra tem o motivo ao lado: o motivo é o que deixa decidir o caso que a regra não previu. O texto do site trata de dinheiro e
é lido por buscador e por IA fora de contexto, então a barra é alta.

## 1. As recusas do gerador (T1 a T7), em todo texto escrito

O gerador lê o cabeçalho e o corpo (título, resumo, resposta, perguntas, nomes das fontes, blocos, células de tabela), **menos os endereços**, com espaços normalizados.
Se achar, **sai com código 1 e não escreve nada**.

| Código | O que recusa | Como escrever |
|---|---|---|
| T1 | Travessão (o traço longo) e meia-risca (o traço médio) entre espaços | Vírgula, ponto ou parênteses. O leitor lê travessão como texto de IA |
| T2 | **Dois-pontos `:` em qualquer texto** (título, corpo, resposta, legenda, fonte) | Quebre em duas frases ou use vírgula. "Quanto do patrimônio ter em dólar", não "Dólar no patrimônio: quanto ter" |
| T3 | Promessa e garantia: `garantia`, `garantido`, `garante`, `sem risco`, `risco zero`, `baixo risco`, `como renda fixa`, `liquidez imediata`, `saque imediato`, `regulada pela CVM`, e `rende` ou `rendimento de` seguido de número | Rendimento só como "variável", sem número prometido. Quando uma norma "garante" algo, escreva "a norma prevê" |
| T4 | `para sempre`, `perpétuo`, `perpétua` | A regra de retirada se descreve como a página inicial a descreve (seção 6) |
| T5 | `66 países` e `66 destinos` | O número de destinos sai da contagem de `PAISES` (hoje 65) |
| T6 | `tu`, `teu`, `tua`, `teus`, `tuas`, `contigo` | O site fala "você" |
| T7 | `eu`, `meu`, `minha`, `meus`, `minhas`, `comigo` fora de título de seção, de pergunta e de citação | A posição do Tiago se escreve em terceira pessoa |

Também recusa (E5) HTML cru, `#` e `####`, tabela em barras, bloco com nome que não existe; (E7) mais de um bloco `rivool` e `rivool.finance` fora dele.
Os motivos de cada código e os testes estão em `_ferramentas/LEIA-ME-blog.md`.

## 2. Idioma e tratamento

- **Português do Brasil, "você".** O Instagram do Tiago fala "tu", mas quem chega dele ao site entra num site que fala "você", e o blog segue o site.
- **Sem travessão, sem dois-pontos** (acima). A regra vale também para o commit que descreve conteúdo.
- **Título é a pergunta como o leitor a digita**, com a busca na frente. Sem metáfora, sem ano que envelhece, sem pergunta retórica de clique, sem "o erro que todos cometem".

## 3. Educativo, nunca ordem ao leitor

**Por quê.** É conteúdo educativo sobre dinheiro. O aviso "não é recomendação" não basta quando o verbo é assertivo: o verbo é que carrega a regra.

- Verbos de explicar: entender, medir, calcular, decidir, comparar, mostrar. **Nunca** compre, invista, tenha, aplique, dolarize, "você deve", "não deixe de",
  "recomendamos", "o melhor é".
- Certo: "O simulador calcula quanto patrimônio a sua vida exige." Errado: "Tenha pelo menos 20% em dólar."
- Certo: "Quem decide comprar aos poucos costuma fazer isso todo mês." Errado: "Compre dólar todo mês."
- "Aos poucos, todo mês" é **o método que o simulador calcula** (quanto guardar por mês), não momento de compra. Nenhum texto prevê câmbio, diz que o dólar está barato
  ou caro, ou que "é a hora".
- **Promessa disfarçada também barra**: "protege o patrimônio", "blinda", "tranquilidade", "dormir em paz", "sem preocupação", "capital protegido". O FGC só aparece
  como aviso de que a conta **não** tem FGC, nunca como argumento. Cartão só "em breve", sem data nem taxa.
- O resultado do simulador é "a conta do simulador dá", nunca "o simulador indica".

## 4. A posição do Tiago

- **É dele, em terceira pessoa, de caráter geral, ao lado da conta.** Atribuir a uma pessoa e não à empresa evita que vire recomendação.
- Frase aprovada do mínimo de 20%, inteira, quando é o caso: "Para o Tiago, 20% do patrimônio em dólar é o mínimo como ponto de partida. O seu número depende
  da sua vida, e o simulador calcula quanto patrimônio a sua vida exige." O piso vale mesmo quando a conta do leitor der menos (o texto diz que o piso do Tiago continua sendo 20%).
- **Não use a FGV como apoio do 20%**: o dado dela (a cesta de consumo impactada pelo dólar) é outro. O 20% é posição dele e aparece como tal.
- Errado: "Tenha 20% em dólar", "o Tiago recomenda" para um caso individual, "eu defendo", "segundo a FGV, 20% é o ideal".
- Posição nova do Tiago só com a fala dele conferida; não se inventa posição.

## 5. A Rivool e o Tiago

- **A Rivool é uma plataforma de dólar e ativos digitais.** Numa conta só, no nome do cliente: conta em dólar digital que recebe por Pix, renda em dólar com rendimento variável,
  mais de 400 ações e ETFs americanos tokenizados (ativos digitais que acompanham o preço de cada ação ou ETF) e, em breve, cartão internacional. O patrimônio fica em
  autocustódia: é do cliente, e só ele assina cada transação.
- **Nunca**: "empresa de tecnologia que oferece conta em dólar" (reduz a Rivool a uma conta), banco, gestora, "instituição financeira", custodiante, "regulada pela CVM",
  "mais de 440" ou "439" no lugar de "mais de 400", cartão com data, taxa ou nível de bandeira, "você compra a ação", "acionista", "1:1", "24/7", "em segundos",
  parceiro ou protocolo nomeado sem confirmação escrita de quem manda.
- **Citação da Rivool** pelo nome onde o assunto pede; o artigo que a cita leva o bloco `rivool` (de preferência logo depois do parágrafo que a cita pela primeira vez), com
  a frase de transparência que o gerador põe: "Tiago Piassum é CEO da Rivool, plataforma de dólar e ativos digitais. O link para a Rivool nesta página é um link de indicação
  dele. O simulador é gratuito e não exige conta na Rivool." O **link** só vai pelo bloco (E7). O texto do bloco não leva percentual de custo nem comparação.
- **Fato de produto da Rivool só o que já está no site** (o bloco do autor que o gerador monta, os artigos publicados). Fato novo se pergunta a quem aprova: nunca
  de memória, nem de página de concorrente.
- **Quem assina**: "Tiago Piassum" (o nome completo, Tiago Piassum Theodoro, só nos dados estruturados), economista pela FURG, CEO da Rivool, fundou a Marco
  Investimentos, autor do livro "Declare Independência". Não cite CNPJ nem empresa do Projeto 2050.
- **O simulador é gratuito e não exige conta na Rivool.** Diga assim, e nunca como condição.

## 6. Custo, IOF e dólar digital

**Por quê.** Regra de imposto muda. Uma frase sem data fica errada sem ninguém ver, e o texto é citado fora de contexto.

- **O caminho de sempre, com fonte oficial**: o imposto da remessa e do cartão se dá **só com o texto compilado do Decreto 6.306 aberto no dia**, o artigo certo, o link
  do Planalto (https://www.planalto.gov.br/ccivil_03/_ato2007-2010/2007/decreto/d6306.htm), a data de leitura e a observação de suspensão ou de ação, se houver. O custo de comprar
  dólar tem duas partes, o imposto e a diferença de preço (o spread), e se compara pelo valor total antes de confirmar. Alíquota vinda de blog não entra.
- **O dólar digital, como o Tiago o diz, com mês e ano**: "No dólar digital, o Pix vira dólar numa conta no seu nome, não tem IOF, e todo custo aparece na tela antes de você
  confirmar", sempre com o mês e o ano em que foi escrita ("em novembro de 2026"). **"Mais barato" vale por comparação de estrutura** (sem IOF, custo à vista), nunca por um número.
  O artigo que traz essa frase é de **revisão trimestral**.
- **Nunca**: percentual de custo da Rivool, comparação de custo, taxa ou spread com **concorrente pelo nome**, "a Receita liberou", "dólar digital nunca paga IOF" como regra geral. Compara-se o
  mecanismo, não o preço de uma marca.
- Frase de custo e de imposto sempre com a data: o texto diz o que vale **na data**.

## 7. Vocabulário

- **Pode**: dólar digital, stablecoin, tokenização, ativo tokenizado, autocustódia, chave, on-chain, ativos digitais, e a Rivool pelo nome. **Todo termo técnico se define na
  primeira vez, em uma frase**, para quem nunca ouviu. Quem busca "stablecoin" ou "tokenização" precisa achar a palavra; quem nunca ouviu precisa da definição junto.
- Certo: "A stablecoin, um ativo digital que acompanha o valor de uma moeda como o dólar, é o que está por trás do dólar digital." Errado: "Compre stablecoin on-chain para ter autocustódia."
- **Não use "cripto" como rótulo do produto.** Diga "ativos digitais".
- **A definição não estreita o termo**: "IOF, o imposto sobre câmbio" estreita, porque o IOF incide sobre outras operações; "stablecoin acompanha o dólar" estreita, porque há de outras moedas.
- "USDC", "USDT" e nome de rede ou protocolo só quando o artigo trata do ativo e o define.
- Sigla dita uma vez; na frase seguinte, "esse imposto", "essa taxa", "isso".

## 8. Números

- **Número só do simulador, da fonte oficial aberta no dia ou da página, com a data.** Número de blog de quem vende produto, faixa de concorrente ("o mercado fala em 15% a 30%")
  e estudo que ninguém abriu não entram. Estudo de terceiro só com link para o estudo, nunca para página de cadastro.
- **Número que envelhece leva o ano e a premissa**: "do zero, em 24 anos, de 2026 a 2050, com câmbio de referência de R$ 5,40". Prazo com os anos, nunca "até 2050" solto. Prazo de exemplo se escreve "num prazo de 24 anos, de 2026 a 2050", nunca "24 anos pela frente", que envelhece em janeiro. O câmbio é
  "o câmbio de referência do simulador, premissa fixa dele", sem data de leitura. Hoje R$ 5,40; a fonte é `CONFIG.CAMBIO` do `index.html`.
- **Fórmula escrita fecha em "cerca de"** (a conta usa o custo sem arredondar): "cerca de US$ 1,12 milhão". O valor exato fica no resultado e na tabela.
- **O custo do simulador é o do padrão de vida no Brasil levado ao destino.** Nunca "uma vida de R$ 20.000 por mês no Paraguai", "o mesmo gasto" nem "a mesma renda": quem gasta
  R$ 20.000 morando lá precisa de outro número. Escreva "o mesmo padrão de vida" ou "a vida que custa R$ 20.000 por mês no Brasil, levada ao Paraguai".
- **Exemplo de parte da vida diz que é parte** e dá a soma. Quem dá o valor de metade dá também a outra metade.
- **De quem é cada número.** O câmbio de referência, a retirada de 0,4% ao mês e os 4% ao ano acima da inflação são **hipóteses do simulador**, não dados de mercado. Diga isso uma vez.
- **A regra de retirada se descreve como a página inicial a descreve** (o custo mensal dividido por 0,4% ao mês, com 4% ao ano acima da inflação). **Sem converter** para taxa anual e sem
  "para sempre" nem "perpétuo": o risco é uma IA resumir como renda eterna. Não diga por quanto tempo o patrimônio dura se a página não diz.
- **A origem do nível de preços**: "níveis de preços de 2024, do Banco Mundial, com base no Programa de Comparação Internacional de 2021, na série aberta do Our World in Data". Nunca "ICP 2024"
  (o ciclo de 2024 não foi publicado). O endereço do Banco Mundial é o do glossário do indicador.
- **Quem fica no Brasil também quer o número dele.** O artigo de "quanto" dá o exemplo do Brasil antes do destino e diz por que a conta é em dólar (a mesma moeda para todos os destinos).
- Número de destino, "65 destinos", sai da contagem (seção 1, T5).

## 9. Estilo que a casa já corrigiu

- **A palavra de busca não se repete frase após frase.** Entra no título, na primeira frase, em dois ou três `##` e nas respostas curtas. Nas outras frases, o assunto aparece por outro nome.
- **Cada frase se entende sozinha.** Toda comparação diz os dois lados (mais do que o quê, de quando para quando). Sem pronome nem número solto. "A operação" e "o resultado" viram a coisa que se vê.
- **Frase direta.** Se não acrescenta informação, apague. Sem lista de três adjetivos, sem parágrafo que só anuncia o próximo, sem "vale ressaltar", "em suma", "no mundo de hoje",
  sem aberturas todas iguais, sem exclamação.
- **Concreto.** Cada abstração vira algo que se vê, se pega ou se paga: "em R$ 10 mil, são R$ 110".
- **Termo da página que ninguém digita** ("vida global") só com a explicação junto. Ele nomeia o simulador; não é a busca do leitor.
- **Leia em voz alta antes de fechar.** Frase que só funciona no papel sai.
- **Título de seção não diz "que o Tiago indica"**: lê-se como recomendação. Se é da Rivool, o título diz "da Rivool".
- **O texto não diz "os documentos lidos não dizem" sobre a Rivool**, porque quem assina é o CEO dela. Escreva "este texto não descreve".
- **Empresa citada num caso não fica ao lado de uma regra** sem fonte que diga que ela a descumpriu. O caso se descreve pelo que a fonte conta, com a data de cada número.
- **Tabela de texto tem célula curta** (a coluna do artigo tem 680 px): até 3 colunas, cabeçalho curto, para caber no celular.

## 10. O que nunca se escreve

Promessa, garantia, rendimento com número, liquidez imediata, "como renda fixa". Percentual de custo da Rivool, comparação de custo com concorrente pelo nome, frase de IOF sem mês e ano.
Ordem ao leitor, previsão de câmbio, cotação do dia. Termo técnico sem definição. "Cripto" como rótulo. A Rivool como banco, gestora ou custodiante. Ranking de conta, "melhor conta global",
comparação de marcas. Offshore (é do advogado e do contador). Holding, herança e sucessão, que só a `/consultoria-global/` trata, com a validação do advogado e do contador, e nenhum artigo (a frase que convida para a Consultoria pode citar os temas, sem explicar). Eleição, lado político, crítica a governo. Número sem fonte, fonte sem link, data que não é real.
Travessão. Dois-pontos. Dado pessoal, e-mail, credencial, valor interno e dúvida jurídica ou de produto (o repositório é público).
