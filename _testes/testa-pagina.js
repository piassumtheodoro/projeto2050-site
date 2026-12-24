// A página inicial fala do alvo (PRD 7, seção 10). Uso: node _testes/testa-pagina.js [--so=A1|A2|A3]
// Cada verificação leva o número da seção 10 do PRD e a tarefa dona (A1, A2 ou A3). Com --so=A1 roda só as da tarefa A1.
const fs = require('fs'), path = require('path');
const raiz = path.join(__dirname, '..');
const so = (process.argv.find(a => a.startsWith('--so=')) || '').slice(5);
const ler = f => fs.existsSync(path.join(raiz, f)) ? fs.readFileSync(path.join(raiz, f), 'utf8') : null;

let feitos = 0, falhas = 0;
const t = (grupo, msg, fn) => {
  if (so && so !== grupo) return;
  feitos++;
  let r, erro = '';
  try { r = fn(); } catch (e) { r = false; erro = ' (erro: ' + e.message + ')'; }
  if (!r) falhas++;
  console.log((r ? '  ✓ ' : '  ✗ FALHOU: ') + grupo + ': ' + msg + erro);
};
const titulo = x => console.log('\n=== ' + x + ' ===');

// ---------- leitura da página ----------
const index = ler('index.html') || '';
const privacidade = ler('privacidade/index.html');
const sitemap = ler('sitemap.xml') || '';
const semComentario = index.replace(/<!--[\s\S]*?-->/g, '');
const head = (semComentario.match(/<head>[\s\S]*?<\/head>/) || [''])[0];
const cadastro = ler('js/cadastro.js') || '', configJs = ler('js/config.js') || '';   // o formulário e o CONFIG saíram do index.html (PRD 10, seção 8)
const scriptPrincipal = (index.match(/<script>\s*\(function\(\)\{[\s\S]*?<\/script>/) || [''])[0] + '\n' + cadastro;   // o código da página: o script da home e o do cadastro
const codigoDoFormulario = index + '\n' + cadastro;
const corpo = semComentario.replace(head, '').replace(/<script[\s\S]*?<\/script>/g, '').replace(/<style[\s\S]*?<\/style>/g, '');
const entidades = { '&nbsp;': ' ', '&amp;': '&', '&quot;': '"', '&#39;': "'", '&lt;': '<', '&gt;': '>' };
const norm = s => s.replace(/&nbsp;|&amp;|&quot;|&#39;|&lt;|&gt;/g, e => entidades[e]).replace(/[ \s]+/g, ' ').trim();
const texto = html => norm(html.replace(/<[^>]*>/g, ' ').replace(/ +/g, ' ').replace(/ ([.,;!?])/g, '$1'));
const secao = id => (corpo.match(new RegExp('<section[^>]*\\bid="' + id + '"[\\s\\S]*?</section>')) || [''])[0];
const rodape = (corpo.match(/<footer[\s\S]*?<\/footer>/) || [''])[0];
const elementos = (html, tag, filtro) => [...html.matchAll(new RegExp('<' + tag + '\\b([^>]*)>([\\s\\S]*?)</' + tag + '>', 'g'))].filter(m => !filtro || filtro.test(m[1])).map(m => ({ attrs: m[1], html: m[2], txt: texto(m[2]) }));
const evalBloco = (nome, fonte = index) => new Function('return ' + fonte.match(new RegExp('const ' + nome + ' = (\\{[\\s\\S]*?\\n\\});'))[1])();
const CONFIG = evalBloco('CONFIG', configJs), PAISES = evalBloco('PAISES');
const TEXTO_ACEITE = (cadastro.match(/const TEXTO_ACEITE = "([^"]*)"/) || [])[1], TEXTO_ACEITE_CONS = (cadastro.match(/const TEXTO_ACEITE_CONS = "([^"]*)"/) || [])[1];

// ---------- as contas, refeitas do código ----------
const inteiro = n => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, '.');
const mesUsd = (custo, nivel) => custo / CONFIG.PPC * nivel;
const N_DESTINOS = Object.keys(PAISES).length;
const iMes = Math.pow(1 + CONFIG.RETORNO_REAL_ANO, 1 / 12) - 1;
const fatorAporte = anos => (Math.pow(1 + iMes, 12 * anos) - 1) / iMes;
const esperado = (() => {
  const prt = mesUsd(20000, PAISES.PRT[2]), usa = mesUsd(20000, PAISES.USA[2]), cambio = 20000 / CONFIG.CAMBIO;
  const aporteUsd = prt / CONFIG.RETIRADA_MES / fatorAporte(24);
  return {
    prt: inteiro(prt), usa: inteiro(usa), cambio: inteiro(cambio),
    nivelPrt: (PAISES.PRT[2] * 100).toFixed(2).replace('.', ',') + '%',
    abaixoDoCambio: Object.values(PAISES).filter(p => mesUsd(20000, p[2]) <= cambio).length,
    aporteUsd: inteiro(aporteUsd), aporteBrl: inteiro(Math.round(aporteUsd * CONFIG.CAMBIO / 10) * 10),
    numeroPrt: (prt / CONFIG.RETIRADA_MES / 1e6).toFixed(2).replace('.', ',') + ' milhão',
    cambioTxt: 'R$ ' + CONFIG.CAMBIO.toFixed(2).replace('.', ','),
    retirada: (CONFIG.RETIRADA_MES * 100).toLocaleString('pt-BR') + '%', retorno: (CONFIG.RETORNO_REAL_ANO * 100).toLocaleString('pt-BR') + '%'
  };
})();

// ---------- os textos finais (copiados do PRD) ----------
const TITULO = 'Planejamento patrimonial em dólar, simulador | Projeto 2050';
const DESCRICAO = 'Planeje o patrimônio em dólar. Veja quanto custa a sua vida em 65 países pelo poder de compra e quanto guardar por mês. Simulador gratuito.';
const IMG_ALT = 'Planeje sua vida global. Quanto você precisa poupar ao mês para atingir sua independência em dólar? Projeto 2050.';
const H2 = ['Quanto patrimônio a sua vida exige', 'Do simulador gratuito ao plano patrimonial', '20 trilhas. Um plano até 2050.', 'Consultoria de planejamento patrimonial', 'Atendemos você em qualquer instituição', 'Como a conta é feita', 'Como dolarizar o patrimônio', 'Quem faz a conta com você', 'Perguntas frequentes', 'Qual é o seu número?'];
const MENU = [['#simulador', 'Simulador', '01'], ['#produtos', 'Produtos', '02'], ['#consultoria', 'Consultoria', '03'], ['#conta', 'A conta', '04'], ['#sobre', 'Sobre', '05'], ['#faq', 'Perguntas', '06']];
const FX = 'Câmbio de referência de ' + esperado.cambioTxt + ', premissa fixa do simulador.';
const TRANSPARENCIA = 'Tiago Piassum é CEO da Rivool, plataforma de dólar e ativos digitais. O link para a Rivool nesta página é um link de indicação dele. O simulador é gratuito e não exige conta na Rivool.';
const LINKS = { owid: 'https://ourworldindata.org/grapher/gdp-price-levels-relative-to-the-us', bm: 'https://data.worldbank.org/indicator/PA.NUS.PPPC.RF' };
// as 17 perguntas da seção 3.11 do PRD, na ordem, como estão lá (o texto, sem as marcas de link)
const PERGUNTAS = [
  ["O que é dolarizar o patrimônio?",
   "É manter parte do que você tem em dólar, em vez de tudo em reais. Não exige morar fora. O simulador mede quanto a sua vida custa em dólar e quanto patrimônio em dólar paga essa vida, e esse número ajuda a decidir quanto manter na moeda americana."],
  ["Preciso morar fora para dolarizar o patrimônio?",
   "Não. O lugar escolhido no simulador serve para medir a sua vida em dólar. O relatório mostra o valor para o Brasil e para o país escolhido."],
  ["Quanto do patrimônio ter em dólar?",
   "Para o Tiago, 20% do patrimônio em dólar é o mínimo como ponto de partida. O seu número depende da sua vida, e o simulador calcula quanto patrimônio a sua vida exige. É a posição dele, de caráter geral, e não uma recomendação para o seu caso."],
  ["Comprar dólar e investir em dólar é a mesma coisa?",
   "Não. Comprar dólar é trocar reais por dólar. Investir em dólar é aplicar esse dinheiro em algo cotado em dólar, com o risco do que foi escolhido. Para o Tiago, o assunto é a dolarização do patrimônio, que vai além dos investimentos e começa por medir quanto a sua vida custa em dólar. É essa conta que o simulador faz."],
  ["Como comprar dólar para investir?",
   "Há dois caminhos. No caminho de sempre, o custo tem duas partes, o imposto e a diferença entre o preço cobrado e a cotação de referência. A transferência para fora do país com finalidade de investimento paga 1,1% de IOF, e a compra de dólar em espécie, o cartão no exterior e o cartão pré-pago de viagem pagam 3,5%. O outro é o dólar digital, um ativo digital que acompanha o valor do dólar, que no mercado se chama stablecoin. Em novembro de 2026, como o Tiago explica, no dólar digital o Pix vira dólar numa conta no seu nome, não tem IOF, e todo custo aparece na tela antes de você confirmar. Sem o IOF e com o custo à vista, ele sai mais barato que o caminho de sempre. A Rivool é uma das plataformas que fazem isso. Tiago Piassum é CEO da Rivool, plataforma de dólar e ativos digitais. O link para a Rivool nesta página é um link de indicação dele. O simulador é gratuito e não exige conta na Rivool."],
  ["Comprar dólar de uma vez ou aos poucos?",
   "O simulador não escolhe o momento de comprar. Ele calcula quanto guardar por mês até a idade em que você quer viver de renda. Para o Tiago, o caminho é aos poucos, todo mês. É a posição dele, de caráter geral, e não uma recomendação para o seu caso. A conta não tenta prever o câmbio."],
  ["Quanto guardar por mês para viver de renda em dólar?",
   "Para a vida de R$ 20.000 por mês em Portugal, na média do Brasil, partindo do zero e com 24 anos até a meta, a conta do simulador dá cerca de US$ 2.349 por mês, ou cerca de R$ 12.680 pelo câmbio de referência de R$ 5,40, com a hipótese de retorno de 4% ao ano acima da inflação, em dólar. Rendimento variável, não garantido. O seu número sai das sete perguntas, aparece em reais e muda com o estado onde você mora."],
  ["Quanto preciso ter investido para viver de renda em dólar?",
   "O simulador divide o custo mensal em dólar por 0,4% ao mês, a regra de retirada. Uma vida que custa US$ 4.486 por mês em Portugal pede cerca de US$ 1,12 milhão. O seu número sai das sete perguntas. É uma simulação educativa, não uma promessa de retorno."],
  ["O que é a regra de retirada de 0,4% ao mês?",
   "É a regra que o simulador usa para chegar à sua vida global, o patrimônio que paga o seu custo mensal em dólar tirando 0,4% por mês. A conta é o custo mensal em dólar dividido por 0,4%. O simulador também usa a hipótese de retorno de 4% ao ano acima da inflação, em dólar, e as duas premissas aparecem no relatório. Rendimento variável, não garantido."],
  ["Quanto custa viver em Portugal em dólar?",
   "Quem gasta R$ 20.000 por mês no Brasil, na média nacional, precisa de cerca de US$ 4.486 por mês em Portugal, pela paridade de poder de compra. Pelo câmbio de referência de R$ 5,40, seriam US$ 3.704. A diferença existe porque o nível de preços de Portugal é 55,85% do americano, acima do brasileiro. Os dados são do Banco Mundial, Programa de Comparação Internacional, 2024, via Our World in Data."],
  ["Por que converter o custo de vida pelo câmbio dá errado?",
   "Converter pelo câmbio supõe que o real compra o mesmo em qualquer lugar. Não compra. Com o câmbio de referência de R$ 5,40, R$ 20.000 viram US$ 3.704, mas só 21 dos 65 destinos do simulador custam isso ou menos. Nos Estados Unidos, a mesma vida custa US$ 8.032."],
  ["Qual a diferença entre câmbio e poder de compra?",
   "O câmbio converte pela cotação. O poder de compra mede o que o dinheiro compra em cada lugar. Por isso a mesma vida de R$ 20.000 por mês custa US$ 4.486 em Portugal e US$ 8.032 nos Estados Unidos, e não US$ 3.704 nos dois."],
  ["De onde vêm os dados?",
   "O nível de preços dos 65 destinos e a paridade de poder de compra do Brasil vêm do Banco Mundial, Programa de Comparação Internacional (2024), via Our World in Data. O câmbio de referência de R$ 5,40 é uma premissa fixa do simulador. A tabela com os 65 destinos está em Como a conta é feita, e as demais premissas aparecem no relatório."],
  ["O simulador é gratuito mesmo?",
   "Sim. Você responde sete perguntas e vê a sua vida global na hora. Para liberar o relatório completo, com o plano mensal e as alavancas, pedimos seu nome e e-mail. O WhatsApp é opcional."],
  ["Isso é recomendação de investimento?",
   "Não. Tudo no Projeto 2050 é conteúdo educativo. O simulador tem hipóteses de retorno e de retirada que ficam à vista, e as posições do Tiago citadas aqui são de caráter geral. O Projeto 2050 não faz custódia, não executa ordens e não dá recomendação individual de investimento."],
  ["O que é o Projeto 2050?",
   "Uma comunidade por assinatura com 20 trilhas de formação, o Plano de Voo até 2050, orçamento, patrimônio consolidado e comunidade. Abre em breve. Quem faz a simulação entra na lista de espera e recebe o aviso primeiro. Os detalhes estão na página da assinatura."],
  ["O que acontece com os meus dados?",
   "Usamos seu nome, e-mail e WhatsApp para enviar seu plano, avisar sobre o lançamento do Projeto 2050 e mandar conteúdos. Os dados ficam numa planilha do Google do Tiago Piassum, com uma cópia no sistema da Rivool, onde quem tem acesso à área de vendas vê a lista. Não vendemos seus dados. Para sair ou pedir a exclusão, responda qualquer e-mail do Projeto 2050. A política de privacidade explica o resto."]
];
const AMAZON = 'https://www.amazon.com.br/Declare-independ%C3%AAncia-matem%C3%A1tica-vidas-Brasil/dp/6586788072';

// ========== 1 e 2: o cabeçalho ==========
titulo('1 e 2. O cabeçalho');
const meta = (attr, nome) => (head.match(new RegExp('<meta ' + attr + '="' + nome + '" content="([^"]*)"')) || [])[1];
t('A1', '1. <title> exato e com até 60 caracteres; og:title igual', () => {
  const ti = (head.match(/<title>([^<]*)<\/title>/) || [])[1];
  return ti === TITULO && ti.length <= 60 && meta('property', 'og:title') === ti;
});
t('A1', '2. description exata, de 120 a 160 caracteres; og:description igual', () => {
  const d = meta('name', 'description');
  return d === DESCRICAO && d.length >= 120 && d.length <= 160 && meta('property', 'og:description') === d;
});
t('A1', '3.1 og:image:alt é o novo', () => meta('property', 'og:image:alt') === IMG_ALT);

// ========== 3: os títulos ==========
titulo('3. Títulos');
const main = (corpo.match(/<main>[\s\S]*<\/main>/) || [''])[0];
const h2Main = elementos(main, 'h2').map(e => e.txt);
t('A1', '3. um só <h1>; os <h2> do <main> na ordem, sem a seção nova; o rodapé sem <h2>', () => {
  const sem = H2.filter(x => x !== 'Como dolarizar o patrimônio');
  return elementos(corpo, 'h1').length === 1 && JSON.stringify(h2Main.filter(x => x !== 'Como dolarizar o patrimônio')) === JSON.stringify(sem) && elementos(rodape, 'h2').length === 0;
});
t('A2', '3. os <h2> do <main>, na ordem, incluem "Como dolarizar o patrimônio"', () => JSON.stringify(h2Main) === JSON.stringify(H2));

// ========== 4: termos proibidos ==========
titulo('4 e 5. Termos proibidos e dois-pontos');
const L = '(?<![\\p{L}\\p{N}])', R = '(?![\\p{L}\\p{N}])';
const PROIBIDOS = [
  ...['oferece conta em dólar', 'regulada pela CVM', 'liquidez imediata', 'cripto', 'garantido', 'sem risco', '66 países', '66 destinos', 'para sempre', 'compre', 'invista'].map(p => new RegExp(L + p + R, 'iu')),
  /(?<![\p{L}\p{N}])garant/iu, /(?<![\p{L}\p{N}])perpétu/iu,   // radicais
  ...['USDC', 'FGV', 'Stellar', 'Base', 'Blend', 'Morpho'].map(p => new RegExp(L + p + R, 'u')),   // nomes próprios, com maiúscula
  /—/
];
const EXCECOES = [/não garantido/gi, /não garante rentabilidade futura/gi];
const semComentarioJs = s => s.replace(/\/\*[\s\S]*?\*\//g, '').replace(/(^|[^:"'\w])\/\/.*$/gm, '$1');
const corpoSemFaq = corpo.replace(secao('faq'), '');   // as perguntas são da tarefa A3: as verificações da A1 não as leem, as da A3 sim
const fontesDeTexto = faq => {
  const f = { 'index.html (texto visível)': texto(faq ? corpo : corpoSemFaq), 'script principal': semComentarioJs(scriptPrincipal) };
  const ld = (index.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/) || [])[1];
  if (ld) f['dados estruturados'] = ld;
  if (privacidade) f['privacidade'] = texto(privacidade.replace(/<style[\s\S]*?<\/style>/g, ''));
  return f;
};
const termos = faq => {
  const achados = [];
  for (const [onde, txt] of Object.entries(fontesDeTexto(faq))) {
    const limpo = EXCECOES.reduce((a, e) => a.replace(e, ''), txt);
    for (const re of PROIBIDOS) { const m = limpo.match(re); if (m) achados.push(onde + ': "' + m[0] + '"'); }
  }
  if (achados.length) console.log('      ' + achados.join('\n      '));
  return achados.length === 0;
};
t('A1', '4. nenhum termo proibido da seção 8 no texto visível (sem as perguntas), no script, nos dados estruturados e na política', () => termos(false));
t('A2', '4. nenhum termo proibido da seção 8 no texto visível inteiro, com a seção de dolarização e as perguntas', () => termos(true));
t('A1', '5. nenhum dois-pontos em <h1>, <h2>, <h3>, <summary>, .btn e .olho (no HTML e nos modelos do script)', () => {
  const alvos = html => [...elementos(html, 'h1'), ...elementos(html, 'h2'), ...elementos(html, 'h3'), ...elementos(html, 'summary'),
    ...elementos(html, 'a', /class="[^"]*\bbtn\b/), ...elementos(html, 'button', /class="[^"]*\bbtn\b/), ...elementos(html, 'p', /class="[^"]*\bolho\b/), ...elementos(html, 'span', /class="[^"]*\bolho\b/)];
  const semExpressao = js => { let a = js, b; while ((b = a.replace(/\$\{[^{}]*\}/g, '§')) !== a) a = b; return a; };   // o que está em ${...} é código, não texto
  const ruins = [...alvos(corpo), ...alvos(semExpressao(scriptPrincipal))].map(e => e.txt).filter(x => x.includes(':') && !/^Em § anos:$/.test(x));
  if (ruins.length) console.log('      ' + ruins.join('\n      '));
  return ruins.length === 0;
});

// ========== 6: links das fontes ==========
titulo('6. Links das fontes');
const fontesComLink = html => {
  const ancoras = elementos(html, 'a');
  const certas = ancoras.filter(a => /Our World in Data|Banco Mundial/.test(a.txt));
  const bom = a => {
    const href = (a.attrs.match(/href="([^"]*)"/) || [])[1], rel = (a.attrs.match(/rel="([^"]*)"/) || [])[1] || '';
    const esp = a.txt === 'Our World in Data' ? LINKS.owid : a.txt === 'Banco Mundial' ? LINKS.bm : null;
    return href === esp && /target="_blank"/.test(a.attrs) && /\bnoopener\b/.test(rel) && /\bnoreferrer\b/.test(rel) && !/nofollow/.test(rel);
  };
  const solto = texto(html.replace(/<a\b[\s\S]*?<\/a>/g, ' '));
  return certas.length > 0 && certas.every(bom) && !/Our World in Data|Banco Mundial/.test(solto);
};
t('A1', '6. todo "Our World in Data" e "Banco Mundial" do texto visível (sem as perguntas) está num <a> com o endereço certo, target e rel sem nofollow', () => fontesComLink(corpoSemFaq));
t('A2', '6. o mesmo no texto visível inteiro, com as respostas 10 e 13', () => fontesComLink(corpo));

// ========== 7 e 8: Rivool e livro ==========
titulo('7 e 8. Rivool e livro');
t('A1', '7. todo <a> para rivool.finance é igual a CONTA_GLOBAL_URL, com rel sponsored e noopener; vazio, nenhum link nem segunda frase', () => {
  const rv = elementos(corpo, 'a').filter(a => /rivool\.finance/.test(a.attrs));
  if (!CONFIG.CONTA_GLOBAL_URL) return rv.length === 0 && !/O link para a Rivool/.test(texto(corpo));
  return rv.length > 0 && rv.every(a => { const h = (a.attrs.match(/href="([^"]*)"/) || [])[1], rel = (a.attrs.match(/rel="([^"]*)"/) || [])[1] || ''; return h === CONFIG.CONTA_GLOBAL_URL && /\bsponsored\b/.test(rel) && /\bnoopener\b/.test(rel); });
});
t('A1', '7. #sobre contém a frase de transparência inteira', () => texto(secao('sobre')).includes(TRANSPARENCIA));
t('A2', '7. #dolarizar contém a frase de transparência inteira', () => texto(secao('dolarizar')).includes(TRANSPARENCIA));
t('A2', '7. o <details> da pergunta "Como comprar dólar para investir?" contém a frase de transparência inteira', () => {
  const d = elementos(corpo, 'details').find(e => /Como comprar dólar para investir\?/.test(e.txt));
  return !!d && d.txt.includes(TRANSPARENCIA);
});
t('A3', '7. o trecho do PDF contém a versão do PDF da frase', () => { const i = index.indexOf('/* PDF-INICIO */'), f = index.indexOf('/* PDF-FIM */'); return /O botão ao lado/.test(index.slice(i, f)); });
t('A1', '8. todo link para o livro é igual a LIVRO_URL, e LIVRO_URL é o endereço da Amazon', () => {
  const lv = elementos(corpo, 'a').filter(a => /amazon\./.test(a.attrs));
  return CONFIG.LIVRO_URL === AMAZON && lv.length > 0 && lv.every(a => (a.attrs.match(/href="([^"]*)"/) || [])[1] === CONFIG.LIVRO_URL);
});

// Endereço vazio (PRD 7, seções 8 e 10): quem esvazia CONTA_GLOBAL_URL ou LIVRO_URL tira também os links e a segunda frase de transparência que dependem dele.
// As duas conferências abaixo são as dos testes 7 e 8, aplicadas a um HTML e um endereço de exemplo.
const sobraRivool = (html, url) => !url && (elementos(html, 'a').some(a => /rivool\.finance/.test(a.attrs)) || /O link para a Rivool/.test(texto(html)));
const sobraLivro = (html, url) => !url && elementos(html, 'a').some(a => /amazon\./.test(a.attrs));
t('A1', '7 e 8. com CONTA_GLOBAL_URL ou LIVRO_URL vazio, a conferência acusa o link e a frase que sobraram, e aceita a página sem eles', () => {
  const semRivool = corpo.replace(/<a [^>]*rivool\.finance[^>]*>([\s\S]*?)<\/a>/g, '$1').replace(/O link para a Rivool[^<]*?indicação dele./g, '');
  const semLivro = corpo.replace(/<a [^>]*amazon\.[^>]*>([\s\S]*?)<\/a>/g, '$1');
  return sobraRivool(corpo, '') === true && sobraRivool(semRivool, '') === false && sobraRivool(corpo, CONFIG.CONTA_GLOBAL_URL) === false &&
    sobraLivro(corpo, '') === true && sobraLivro(semLivro, '') === false && sobraLivro(corpo, CONFIG.LIVRO_URL) === false;
});
t('A1', '8. sem LIVRO_URL o botão do livro continua escondido e sem endereço: começa hidden com href "#" e só aparece pelo liga() com endereço', () =>
  /<div class="acao" id="livro-acao" hidden><a class="link" id="livro-link" href="#"/.test(index) &&
  /const liga = \(id, url, pai\) => \{ if \(!url\) return;/.test(index) && /if \(CONFIG\.LIVRO_URL\) \$\("#livro"\)\.classList\.add\("clicavel"\)/.test(index));

// ========== 9: a tabela ==========
titulo('9. A tabela dos destinos');
const bloco = (index.match(/<!-- TABELA-DESTINOS-INICIO -->([\s\S]*?)<!-- TABELA-DESTINOS-FIM -->/) || [])[1] || '';
const linhasTabela = [...bloco.matchAll(/<tr><th scope="row">([^<]*)<\/th><td>([^<]*)<\/td><td>([^<]*)<\/td><td>([^<]*)<\/td><\/tr>/g)].map(m => m.slice(1, 5).map(norm));
const linhasEsperadas = Object.values(PAISES).map(p => ({ nome: p[0], nivel: p[2], mes: mesUsd(20000, p[2]) }))
  .sort((a, b) => a.mes - b.mes || a.nome.localeCompare(b.nome, 'pt-BR'))
  .map(p => [p.nome, p.nivel.toFixed(4).replace('.', ','), inteiro(p.mes), inteiro(p.mes / CONFIG.RETIRADA_MES)]);
t('A1', '9. a tabela tem uma linha por destino de PAISES, cada uma com nível, custo e patrimônio refeitos do código, na ordem crescente do custo', () => linhasTabela.length === N_DESTINOS && JSON.stringify(linhasTabela) === JSON.stringify(linhasEsperadas));
t('A1', '9. o resumo diz "Ver os N destinos" com o mesmo N das linhas; é um <details class="tabela"> fechado dentro de #conta, antes de #fontes', () => {
  const c = secao('conta'), i = c.indexOf('<details class="tabela'), f = c.indexOf('id="fontes"');
  return i > c.indexOf('class="tres"') && f > i && !/<details class="tabela[^>]* open/.test(c) && texto(c.slice(i)).includes('Ver os ' + linhasTabela.length + ' destinos') && texto(c.slice(i)).includes('Fechar a tabela');
});
t('A1', '9. as quatro colunas, a legenda e a nota de baixo são as da seção 4', () => {
  const tx = texto(bloco);
  return ['Destino', 'Nível de preços (EUA = 1)', 'Custo por mês, US$', 'Patrimônio, US$'].every(c => tx.includes(c)) &&
    tx.includes('Quanto custa por mês, em dólar, a vida de quem gasta R$ 20.000 por mês no Brasil, na média nacional, e o patrimônio que paga essa vida pela regra de retirada de ' + esperado.retirada.replace('.', ',') + ' ao mês. Do menor custo ao maior.') &&
    tx.includes('sob licença CC BY 4.0. O nível de preços é o da economia inteira de cada país, em média nacional, sem o ajuste por estado que o simulador faz. ' + FX + ' Pelo câmbio, a mesma vida custaria US$ ' + esperado.cambio + ' em qualquer destino.') &&
    /creativecommons\.org\/licenses\/by\/4\.0\/deed\.pt-br/.test(bloco);
});
t('A1', '9. rodar _ferramentas/gerar_tabela_destinos.js sobre o arquivo não muda nada', () => require('../_ferramentas/gerar_tabela_destinos.js').gerar(index) === index);
t('A1', '9. o bloco que rola a tabela é uma região com nome e entra na ordem do teclado, e o foco dele aparece', () =>
  /<div class="tabela-rolo" role="region" aria-label="Tabela dos 65 destinos" tabindex="0">/.test(bloco) && /(^|[;}\s]):focus-visible\{outline:3px/.test(index));
t('A1', '9. os links das redes do bloco do Tiago têm 44 px de altura de toque sem mudar o espaço que ocupam', () =>
  /\.sobre-redes a\{[^}]*display:inline-block;padding:13px 4px;margin:-13px -4px/.test(index));
t('A1', '9. o gerador da tabela escapa & < > do nome do país, e o apóstrofo fica como está', () => {
  const html = 'const CONFIG = {\n  PPC: 2, RETIRADA_MES: 0.004, CAMBIO: 5\n};\nconst PAISES = {\n  X: ["Côte d\'Ivoire & <b>Cia</b>", "XX", 0.5]\n};\n<!-- TABELA-DESTINOS-INICIO -->\n<!-- TABELA-DESTINOS-FIM -->';
  const feito = require('../_ferramentas/gerar_tabela_destinos.js').gerar(html);
  return feito.includes('<th scope="row">Côte d\'Ivoire &amp; &lt;b&gt;Cia&lt;/b&gt;</th>') && !feito.slice(feito.indexOf('TABELA-DESTINOS-INICIO')).includes('<b>');
});

// ========== 10: os números do texto ==========
titulo('10. Números do texto estático');
t('A1', '10. a frase da introdução traz ' + ['US$ ' + esperado.prt, 'US$ ' + esperado.usa, 'US$ ' + esperado.cambio].join(', ') + ' e "65 destinos" é o número de chaves de PAISES', () => {
  const intro = texto(elementos(corpo, 'section', /class="bloco intro"/)[0].html);
  return intro.includes('US$ ' + esperado.prt) && intro.includes('US$ ' + esperado.usa) && intro.includes('US$ ' + esperado.cambio) && intro.includes('para ' + N_DESTINOS + ' destinos');
});
t('A1', '10. todo "N destinos" do texto visível e do script tem N igual ao de PAISES (ou ao da tabela); todo "Câmbio de referência de R$ x" é o CAMBIO', () => {
  const tudo = texto(corpo) + ' ' + scriptPrincipal;
  const ns = [...tudo.matchAll(/(\d+) destinos/g)].map(m => +m[1]);
  const cambios = [...tudo.matchAll(/Câmbio de referência de (R\$[\s ]*\d+,\d\d)/g)].map(m => norm(m[1]));
  return ns.length > 0 && ns.every(n => n === N_DESTINOS || n === linhasTabela.length) && cambios.every(c => c === esperado.cambioTxt);
});
t('A2', '10. a seção de dolarização traz US$ ' + esperado.aporteUsd + ', R$ ' + esperado.aporteBrl + ', "cerca de US$ ' + esperado.numeroPrt + '", ' + esperado.retorno, () => {
  const d = texto(secao('dolarizar'));
  return d.includes('US$ ' + esperado.aporteUsd) && d.includes('R$ ' + esperado.aporteBrl) && d.includes('US$ ' + esperado.numeroPrt) && d.includes(esperado.retorno);
});
t('A2', '10. as perguntas trazem ' + [esperado.prt, esperado.usa, esperado.cambio, esperado.nivelPrt, '21 dos 65', esperado.aporteUsd, esperado.aporteBrl].join(', '), () => {
  const f = texto(secao('faq'));
  return [esperado.prt, esperado.usa, esperado.cambio, esperado.nivelPrt, esperado.aporteUsd, esperado.aporteBrl].every(x => f.includes(x)) && f.includes(esperado.abaixoDoCambio + ' dos ' + N_DESTINOS);
});
// Guarda dos números digitados: o texto de #dolarizar e do FAQ é escrito à mão, e a tabela é gerada. Todo valor em US$ e R$ desses textos
// tem de ser um dos que a conta dá hoje, e as premissas citadas (câmbio, retirada, retorno, 24 anos, R$ 20.000, 1,12 milhão) têm de bater com CONFIG.
t('A2', '10. todo US$ e R$ de #dolarizar e do FAQ é um valor que a conta de CONFIG e PAISES dá hoje, e as premissas citadas batem', () => {
  const okUsd = ['US$ ' + esperado.prt, 'US$ ' + esperado.usa, 'US$ ' + esperado.cambio, 'US$ ' + esperado.aporteUsd, 'US$ ' + esperado.numeroPrt];
  const okBrl = ['R$ 20.000', 'R$ ' + esperado.aporteBrl, esperado.cambioTxt];
  const cita = x => [...x.matchAll(/(US\$|R\$) [\d.,]+(?: milhão)?/g)].map(m => m[0].replace(/[.,]$/, ''));
  const textos = [texto(secao('dolarizar')), texto(secao('faq'))];
  const valores = textos.flatMap(cita);
  const desconhecidos = valores.filter(v => !(v.startsWith('US$') ? okUsd : okBrl).includes(v));
  if (desconhecidos.length) console.log('      valores sem conta: ' + desconhecidos.join(', '));
  return valores.length > 10 && desconhecidos.length === 0 &&
    textos.every(x => x.includes('24 anos') && x.includes('R$ 20.000') && x.includes('retorno de ' + esperado.retorno + ' ao ano')) &&
    textos[1].includes(esperado.cambioTxt) && textos[1].includes('por ' + esperado.retirada + ' ao mês') && textos[1].includes('US$ ' + esperado.numeroPrt) && textos[0].includes('cerca de US$ ' + esperado.numeroPrt);
});

// ========== 11: a premissa de câmbio ==========
titulo('11. Frases repetidas');
t('A1', '11. "' + FX + '" está igual na legenda da introdução, em #fontes e na nota da tabela, sem data', () => {
  const intro = texto(elementos(corpo, 'section', /class="bloco intro"/)[0].html), fontes = texto((corpo.match(/<p[^>]*id="fontes"[\s\S]*?<\/p>/) || [''])[0]);
  return intro.includes(FX) && fontes.includes(FX) && texto(bloco).includes(FX);
});
t('A2', '11. "novembro de 2026" na seção de dolarização, e o decreto e o Planalto não aparecem na página inicial', () => {
  const d = texto(secao('dolarizar'));
  return /novembro de 2026/.test(d) && !/Decreto|6\.306|Planalto|planalto\.gov/.test(index) && !new RegExp('Le' + 'ão Ser' + 'va|Tha' + 'les').test(index);
});

t('A2', '11. a pergunta 5 (Como comprar dólar para investir?) traz "novembro de 2026"', () => {
  const d = elementos(secao('faq'), 'details').find(e => /Como comprar dólar para investir?/.test(e.txt));
  return !!d && /novembro de 2026/.test(texto(d.html));
});

// ========== 16: o menu ==========
titulo('16. O menu');
const menu = elementos((corpo.match(/<nav class="menu"[\s\S]*?<\/nav>/) || [''])[0], 'a').map(a => [(a.attrs.match(/href="([^"]*)"/) || [])[1], texto(a.html.replace(/<sup>[\s\S]*<\/sup>/, '')), texto((a.html.match(/<sup>([\s\S]*)<\/sup>/) || [])[1] || '')]);
t('A1', '16. o menu tem os seis itens da seção 3.2 (o rótulo de #conta é "A conta", para os sete caberem numa linha em 1280 px), na ordem e com o número em <sup>, e o sétimo é o Blog, em /blog/; cada href com # aponta para um id que existe', () =>
  JSON.stringify(menu) === JSON.stringify(MENU.concat([['/blog/', 'Blog', '07']])) &&
  menu.filter(m => m[0].startsWith('#')).every(m => new RegExp('\\bid="' + m[0].slice(1) + '"').test(corpo)));
t('A1', '16. #conta e #faq têm data-menu; #dolarizar e a introdução não têm', () => /id="conta"[^>]*data-menu="conta"/.test(corpo) && /id="faq"[^>]*data-menu="faq"/.test(corpo) && !/id="dolarizar"[^>]*data-menu/.test(corpo));

// ========== 17: os aceites ==========
titulo('17. Os aceites');
t('A3', '17. TEXTO_ACEITE e TEXTO_ACEITE_CONS são os da seção 3.15', () =>
  TEXTO_ACEITE === 'Aceito receber meu plano e conteúdos do Projeto 2050 por e-mail e WhatsApp, e que meus dados fiquem também no sistema da Rivool, como explica a política de privacidade. Posso sair quando quiser.' &&
  TEXTO_ACEITE_CONS === 'Aceito ser contatado pela equipe do Tiago Piassum por e-mail e WhatsApp sobre a Consultoria Global, e que meus dados fiquem também no sistema da Rivool, como explica a política de privacidade. Posso sair quando quiser.');

// ========== 12 a 15: dados estruturados, perguntas, privacidade e medição ==========
titulo('12 a 15. Dados estruturados, perguntas, privacidade e medição');
const ld = (index.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g) || []);
const grafo = () => JSON.parse(ld[0].replace(/<\/?script[^>]*>/g, ''));
t('A2', '12. o bloco ld+json existe uma vez, é JSON válido, sem "66" nem legalName, Person.name "Tiago Piassum Theodoro", todo @id com www, dateModified igual ao lastmod da página inicial', () => {
  if (ld.length !== 1) return false;
  const g = grafo(), s = JSON.stringify(g), nos = g['@graph'], pessoa = nos.find(n => n['@type'] === 'Person');
  const ids = [...s.matchAll(/"@id":"([^"]*)"/g)].map(m => m[1]);
  const lastmod = (sitemap.match(/<loc>https:\/\/www\.projeto2050\.com\/<\/loc>\s*<lastmod>([^<]*)<\/lastmod>/) || [])[1];
  return !/66/.test(s) && !/legalName|FinancialService|aggregateRating|ProfilePage/.test(s) && pessoa.name === 'Tiago Piassum Theodoro' && ids.every(i => i.startsWith('https://www.projeto2050.com/')) && nos.find(n => n['@type'] === 'WebPage').dateModified === lastmod;
});
t('A2', '13. o FAQPage tem as mesmas perguntas e respostas do #faq, na mesma ordem', () => {
  const faq = grafo()['@graph'].find(n => n['@type'] === 'FAQPage').mainEntity;
  const det = elementos(secao('faq'), 'details').map(d => [texto(d.html.match(/<summary[^>]*>([\s\S]*?)<\/summary>/)[1]), texto(d.html.replace(/<summary[\s\S]*?<\/summary>/, '').replace(/<\/p>\s*<p/g, '</p> <p'))]);
  return faq.length === det.length && faq.every((q, i) => q.name === det[i][0] && norm(q.acceptedAnswer.text) === det[i][1]);
});
t('A3', '14. privacidade/index.html existe, com lang, description, canonical, sem noindex, no sitemap; POLITICA_URL é /privacidade/', () =>
  !!privacidade && /<html lang="pt-BR">/.test(privacidade) && /<meta name="description"/.test(privacidade) && /<link rel="canonical" href="https:\/\/www\.projeto2050\.com\/privacidade\/">/.test(privacidade) && !/noindex/.test(privacidade) &&
  /<loc>https:\/\/www\.projeto2050\.com\/privacidade\/<\/loc>/.test(sitemap) && CONFIG.POLITICA_URL === '/privacidade/');
t('A2', '14. a resposta 17 termina em "A política de privacidade explica o resto." na tela, com o link para /privacidade/, e no bloco', () => {
  const d = elementos(secao('faq'), 'details').pop(), q = grafo()['@graph'].find(n => n['@type'] === 'FAQPage').mainEntity.pop();
  return /A <a href="\/privacidade\/">política de privacidade<\/a> explica o resto\.<\/p>/.test(d.html) && q.acceptedAnswer.text.endsWith('A política de privacidade explica o resto.');
});
t('A3', '15. a política só diz "não usa ferramenta de medição" se a página não carrega nenhuma', () => {
  const carrega = !!CONFIG.META_PIXEL_ID || /<script[^>]*src="[^"]*(plausible\.io|static\.cloudflareinsights\.com|gc\.zgo\.at)/.test(index);
  return !!privacidade && /não usa ferramenta de medição/.test(texto(privacidade)) === !carrega;
});

t('A3', '15. a política cita o Google Analytics se, e só se, o site o carrega', () => {
  const carrega = /googletagmanager\.com\/gtag/.test(ler('js/medicao.js') || '') && /<script src="\/js\/medicao\.js\?v=/.test(index);
  return !!privacidade && /Google Analytics/.test(texto(privacidade)) === carrega;
});

// ========== o que as seções 3.3 a 3.13 mandam e o §10 não numera ==========
titulo('Textos das seções 3.3 a 3.13');
const txtDe = (html, re) => (elementos(html, 'p', re)[0] || {}).txt;
t('A1', '3.3 a linha de apoio do herói e o título principal', () => txtDe(secao('inicio'), /class="olho"/) === 'Planejamento patrimonial em dólar, de quanto custa a sua vida a quanto guardar por mês' && elementos(secao('inicio'), 'h1')[0].txt === 'Planeje sua vida global');
t('A1', '3.4 a introdução diz 65 destinos e a legenda é a nova, com os links', () => {
  const i = elementos(corpo, 'section', /class="bloco intro"/)[0].html;
  return texto(i).includes('O simulador faz essa conta para 65 destinos e devolve três coisas') &&
    txtDe(i, /class="legal"/) === 'Poder de compra pelo Banco Mundial, Programa de Comparação Internacional, 2024, via Our World in Data. Média nacional de cada país; capitais costumam custar mais. ' + FX;
});
t('A1', '3.5 título e passo 01 do simulador, e o rótulo do destino no modelo do script', () => {
  const s = secao('simulador');
  return elementos(s, 'h2')[0].txt === 'Quanto patrimônio a sua vida exige' && /<span>No mundo todo, 65 destinos e os estados americanos\.<\/span>/.test(s) &&
    /<label for="s-pais">Ou escolha entre 65 destinos<\/label>/.test(scriptPrincipal);
});
t('A1', '3.6 e 3.7 os títulos de produtos e da consultoria; LIVRO_URL ligado', () => elementos(secao('produtos'), 'h2')[0].txt === 'Do simulador gratuito ao plano patrimonial' && elementos(secao('consultoria'), 'h2')[0].txt === 'Consultoria de planejamento patrimonial' && /Consultoria Global<\/span><span>03<\/span>/.test(secao('consultoria')));
t('A1', '3.8 #fontes tem o texto novo e o script acrescenta um nó, sem reescrever textContent', () => {
  const f = texto((corpo.match(/<p[^>]*id="fontes"[\s\S]*?<\/p>/) || [''])[0]);
  return f === 'Nível de preços e paridade de poder de compra pelo Banco Mundial, Programa de Comparação Internacional, 2024, via Our World in Data. O nível de preços é a média nacional de cada país; capitais costumam custar mais. ' + FX &&
    !/\$\("#fontes"\)\.textContent\s*\+=/.test(scriptPrincipal) && /\$\("#fontes"\)\.append\(/.test(scriptPrincipal);
});
t('A1', '3.10 o bloco do Tiago: rótulo, dois parágrafos, três fatos com links, redes e transparência', () => {
  const s = secao('sobre'), ps = elementos(s, 'p', /class="txt"/).map(p => p.txt), fatos = elementos(s, 'li').map(l => l.txt);
  const redes = elementos(s, 'a', /rel="me noopener"/).map(a => [a.txt, (a.attrs.match(/href="([^"]*)"/) || [])[1], /target="_blank"/.test(a.attrs)]);
  return /<span>Tiago Piassum, economista<\/span><span>05<\/span>/.test(s) &&
    ps[0] === 'Tiago Piassum é economista pela FURG e CEO da Rivool, plataforma de dólar e ativos digitais. Numa conta só, no nome do cliente, ela reúne conta em dólar digital que recebe por Pix, renda em dólar com rendimento variável, mais de 400 ações e ETFs americanos tokenizados (ativos digitais que acompanham o preço de cada ação ou ETF) e, em breve, cartão internacional. O patrimônio fica em autocustódia, isto é, é do cliente, e só ele assina cada transação.' &&
    ps[1] === 'Fundou a Marco Investimentos, assessoria que saiu do zero ao bilhão de custódia em três anos. É autor do livro “Declare Independência” e criou o Projeto 2050 para dar método a quem quer planejar a vida e o patrimônio em mais de uma moeda, com 20 trilhas até 2050. Em 2026 abriu a 2050 Wealth, a empresa que faz a Consultoria Global, com sede em Florianópolis.' &&
    JSON.stringify(fatos) === JSON.stringify(['R$ 1 bilhão sob custódia em três anos, na Marco Investimentos', 'Rivool CEO da plataforma de patrimônio global em dólar', 'Declare Independência autor do livro sobre como a matemática muda vidas no Brasil']) &&
    JSON.stringify(redes) === JSON.stringify([['Instagram', 'https://www.instagram.com/tiagopiassum/', true], ['LinkedIn', 'https://www.linkedin.com/in/tiagopiassum/', true], ['YouTube', 'https://www.youtube.com/@TiagoPiassumCanal', true]]);
});
t('A1', '3.10 sem "fintech global" no bloco, e o nome completo só no dado estruturado', () => !/fintech global/.test(texto(corpo)) && !/Tiago Piassum Theodoro/.test(texto(corpo)));
t('A1', '3.12 a frase do rodapé é <p>; o rodapé não tem <h2>; o link da política abre na mesma aba e POLITICA_URL aponta para /privacidade/', () => {
  const p = elementos(rodape, 'p', /class="[^"]*rodape-t/)[0];
  const pol = rodape.match(/<a [^>]*id="politica-link"[^>]*>/)[0];
  return !!p && p.txt === 'Planejamento global das suas finanças' && elementos(rodape, 'h2').length === 0 && !/target=/.test(pol) && CONFIG.POLITICA_URL === '/privacidade/';
});

// ========== 3.9 e 3.11: a seção de dolarização e as 17 perguntas, como o PRD escreve ==========
titulo('3.9 e 3.11. Dolarização e perguntas');
const atr = (a, n) => (a.match(new RegExp('\\b' + n + '="([^"]*)"')) || [])[1];
t('A2', '3.9 #dolarizar: section.bloco entre #conta e #sobre, fundo papel, sem data-menu, rótulo "Dolarização" sem número, H2 em duas partes, dois H3, botão para #sim, fio no fim', () => {
  const m = index.match(/<section class="bloco" id="dolarizar"([^>]*)>/), s = secao('dolarizar');
  const h2 = elementos(s, 'h2')[0], h3 = elementos(s, 'h3').map(e => e.txt), btn = elementos(s, 'a', /class="[^"]*\bbtn\b/);
  return !!m && /aria-labelledby="dolar-titulo"/.test(m[1]) && /data-fundo="papel"/.test(m[1]) && !/data-menu/.test(m[1]) &&
    index.indexOf('id="conta"') < index.indexOf('id="dolarizar"') && index.indexOf('id="dolarizar"') < index.indexOf('id="sobre"') &&
    /<div class="rotulo"><span>Dolarização<\/span><\/div>/.test(s) &&
    !!h2 && /<span class="t-forte">Como dolarizar<\/span> <span class="t-virada">o patrimônio<\/span>/.test(h2.html) && /id="dolar-titulo"/.test(h2.attrs) &&
    JSON.stringify(h3) === JSON.stringify(['Comprar dólar para investir não é comprar dólar para viajar', 'Quanto guardar por mês']) &&
    btn.length === 1 && btn[0].txt === 'Calcular o meu número' && atr(btn[0].attrs, 'href') === '#sim' && /class="fio rev"/.test(s);
});
t('A2', '3.9 #dolarizar: os parágrafos são os do PRD (com os números refeitos do código), sem o decreto; a Rivool é link; o aviso .legal da Rivool fica fora do details; os dois "Ver mais" são details.mais', () => {
  const s = secao('dolarizar'), ps = elementos(s, 'p').map(p => p.txt);
  const riv = elementos(s, 'a').find(a => a.txt === 'Rivool');
  const mais = elementos(s, 'details', /class="mais"/), sumarios = mais.map(d => elementos(d.html, 'summary')[0].txt);
  const fora = s.replace(/<details class="mais"[\s\S]*?<\/details>/g, '');
  const esperados = [
    'Dolarizar o patrimônio é manter parte do que você tem em dólar, em vez de tudo em reais. Não exige morar fora. A conta começa pela sua vida, e o simulador mede quanto ela custa em dólar e quanto patrimônio em dólar paga essa vida. Entenda o que é dolarizar e como começar.',
    'Para o Tiago, 20% do patrimônio em dólar é o mínimo como ponto de partida. O seu número depende da sua vida, e o simulador calcula quanto patrimônio a sua vida exige.',
    'Quem compra dólar para investir mantém o dinheiro em dólar, como parte do patrimônio. No caminho de sempre, paga IOF e a diferença de câmbio. Em novembro de 2026, como o Tiago explica, no dólar digital o Pix vira dólar numa conta no seu nome, sem IOF e com todo custo na tela antes de você confirmar.',
    'Quem compra dólar para viajar gasta o dinheiro lá fora, em espécie ou no cartão. Quem compra dólar para investir mantém esse dinheiro em dólar, como parte do patrimônio.',
    'No caminho de sempre, o custo tem duas partes, o imposto e a diferença entre o preço cobrado e a cotação de referência. A transferência para fora do país com finalidade de investimento paga 1,1% de IOF, e a compra de dólar em espécie, o cartão no exterior e o cartão pré-pago de viagem pagam 3,5%.',
    'O dólar digital é um ativo digital que acompanha o valor do dólar, que no mercado se chama stablecoin. Sem o IOF e com o custo à vista, ele sai mais barato que o caminho de sempre.',
    'A Rivool é uma das plataformas que fazem isso, com o real entrando por Pix numa conta no nome do cliente.',
    TRANSPARENCIA,
    'O simulador calcula quanto guardar por mês para chegar à sua vida global na idade que você escolher, com a hipótese de retorno de ' + esperado.retorno + ' ao ano acima da inflação, em dólar, que pode não se confirmar. É o método que o Tiago defende, aos poucos, todo mês.',
    'A conta não tenta prever o câmbio.',
    'Um exemplo. Para a vida de R$ 20.000 por mês em Portugal, na média do Brasil, partindo do zero e com 24 anos até a meta, são cerca de US$ ' + esperado.aporteUsd + ' por mês, ou cerca de R$ ' + esperado.aporteBrl + ' pelo câmbio de referência, para chegar a cerca de US$ ' + esperado.numeroPrt + '.',
    'Conteúdo educativo. Não é recomendação de investimento, não promete retorno e não substitui consultoria regulada.'
  ];
  const dentro = mais.map(d => elementos(d.html, 'p').map(p => p.txt));
  return JSON.stringify(ps) === JSON.stringify(esperados) &&
    JSON.stringify(sumarios) === JSON.stringify(['Ver mais', 'Ver um exemplo']) &&
    JSON.stringify(dentro) === JSON.stringify([esperados.slice(3, 7), esperados.slice(9, 11)]) &&
    !/Decreto|Planalto/.test(s) &&
    !!riv && atr(riv.attrs, 'href') === CONFIG.CONTA_GLOBAL_URL && atr(riv.attrs, 'rel') === 'sponsored noopener' && atr(riv.attrs, 'target') === '_blank' &&
    mais.length === 2 && !/<summary[^>]*>[\s\S]*<\/summary>[\s\S]*<p class="legal"/.test(mais[0].html) &&
    elementos(fora, 'p', /class="legal\b/).map(p => p.txt).join('|') === TRANSPARENCIA + '|' + esperados[11] &&
    elementos(mais[0].html, 'p', /class="legal\b/).length === 0 && elementos(mais[1].html, 'a').length === 0;
});
t('A2', '3.9 #dolarizar: "Ver um exemplo" abre só o exemplo, e o botão "Calcular o meu número" fica fora do details', () => {
  const s = secao('dolarizar'), mais = elementos(s, 'details', /class="mais"/);
  return mais.length === 2 && !/class="btn"/.test(mais[1].html) && /class="btn"/.test(s.replace(/<details class="mais"[\s\S]*?<\/details>/g, '')) && /<article class="passo rev">[\s\S]*<details class="mais">/.test(s);
});
const detFaq = elementos(secao('faq'), 'details').map(d => ({ attrs: d.attrs, pergunta: texto(d.html.match(/<summary[^>]*>([\s\S]*?)<\/summary>/)[1]), html: d.html.replace(/<summary[\s\S]*?<\/summary>/, '') }))
  .map(d => ({ ...d, resposta: texto(d.html.replace(/<\/p>\s*<p/g, '</p> <p')) }));
t('A2', '3.11 as 17 perguntas, na ordem do PRD, cada pergunta e cada resposta como está lá, e só a primeira com open', () => {
  const ruins = detFaq.map((d, i) => d.pergunta !== PERGUNTAS[i][0] || d.resposta !== norm(PERGUNTAS[i][1]) ? i + 1 : 0).filter(Boolean);
  if (ruins.length) console.log('      diferem do PRD: ' + ruins.join(', '));
  return detFaq.length === 17 && PERGUNTAS.length === 17 && ruins.length === 0 && detFaq.every((d, i) => /\bopen\b/.test(d.attrs) === (i === 0));
});
t('A2', '3.11 os links das respostas: 5 (Rivool, transparência em segundo <p class="legal">), 10 e 13 (fontes, no teste 6), 13 (#conta), 17 (/privacidade/); "e-mail" em nq', () => {
  const a = (i, nome) => elementos(detFaq[i].html, 'a').find(x => x.txt === nome);
  const p5 = elementos(detFaq[4].html, 'p');
  return atr(a(4, 'Rivool').attrs, 'href') === CONFIG.CONTA_GLOBAL_URL && /\bsponsored\b/.test(atr(a(4, 'Rivool').attrs, 'rel')) &&
    elementos(detFaq[4].html, 'a').length === 1 && p5.length === 2 && /class="legal"/.test(p5[1].attrs) && p5[1].txt === TRANSPARENCIA && !p5[0].txt.includes('O simulador é gratuito e não exige') &&
    atr(a(12, 'Como a conta é feita').attrs, 'href') === '#conta' && atr(a(16, 'política de privacidade').attrs, 'href') === '/privacidade/' &&
    [13, 16].every(i => /<span class="nq">e-mail<\/span>/.test(detFaq[i].html));
});
t('A2', '3.11 sai o que o PRD manda tirar: "Muita gente usa o número", "66 países" e "Não vendemos nem compartilhamos"', () => !/Muita gente usa o número|66 países|Não vendemos nem compartilhamos/.test(texto(secao('faq'))));
t('A2', '6. nenhum fato do bloco que a página não mostre: a descrição e o cargo da Rivool e do Tiago, o livro, os perfis e os endereços batem com o texto visível e a configuração', () => {
  const g = grafo()['@graph'], v = texto(corpo);
  const no = tipo => g.find(n => n['@type'] === tipo), rivool = g.find(n => n['@id'].endsWith('#rivool')), tiago = no('Person'), livro = no('Book');
  const redes = elementos(secao('sobre'), 'a', /rel="me noopener"/).map(x => atr(x.attrs, 'href'));
  const sobre = texto(secao('sobre')).replace(/^.*?Tiago Piassum é economista/, 'Tiago Piassum é economista');
  return JSON.stringify(tiago.sameAs) === JSON.stringify(redes) && livro.url === CONFIG.LIVRO_URL && livro.isbn === CONFIG.LIVRO_URL.match(/(\d{10})$/)[1] &&
    sobre.includes('economista pela FURG e CEO da Rivool, plataforma de dólar e ativos digitais') && tiago.description.startsWith('Economista pela FURG e CEO da Rivool, plataforma de dólar e ativos digitais.') &&
    ['mais de 400 ações e ETFs americanos tokenizados', 'em breve, cartão internacional', 'autocustódia', 'conta em dólar digital que recebe por Pix'].every(f => v.includes(f) && rivool.description.includes(f)) &&
    no('WebApplication').featureList.some(f => f.includes(N_DESTINOS + ' destinos')) && no('Organization').description.includes('20 trilhas') && v.includes('20 trilhas') &&
    no('Service').description.includes('patrimônio a partir de R$ 1 milhão') && v.includes('patrimônio a partir de R$ 1 milhão') &&
    new RegExp(esperado.retirada.replace('.', ',') + ' ao mês').test(no('WebApplication').featureList.join(' ')) && v.includes('regra de retirada de ' + esperado.retirada);
});
t('A2', '6. o gerador dos dados estruturados decodifica entidades (&eacute;, &rsquo;, &#8212;, &amp;lt;), escapa todo < do JSON e recusa entidade que não conhece', () => {
  const { gerar } = require('../_ferramentas/gerar_dados_estruturados.js');
  const modelo = r => '<script type="application/ld+json">{"@graph":[{"@type":"FAQPage","mainEntity":[]}]}</script>\n<section id="faq"><details><summary>P&eacute;? &lt;b&gt;</summary><p>Voc&ecirc; d&rsquo;&#233; &#x2014; &amp;lt; &lt;/script&gt;</p>' + r + '</details></section>';
  const feito = gerar(modelo(''));
  const bloco = feito.slice(feito.indexOf('>') + 1, feito.indexOf('</script>'));
  const q = JSON.parse(bloco)['@graph'][0].mainEntity[0];
  let recusou = false; try { gerar(modelo('<p>&naoexiste;</p>')); } catch (e) { recusou = true; }
  return q.name === 'Pé? <b>' && q.acceptedAnswer.text === 'Você d’é — &lt; </script>' && !bloco.includes('<') && recusou;
});
t('A2', '6. as perguntas do bloco são idênticas às do #faq, e rodar _ferramentas/gerar_dados_estruturados.js sobre o arquivo não muda nada', () => require('../_ferramentas/gerar_dados_estruturados.js').gerar(index) === index);

t('A1', '3.12 o link da política está no HTML do rodapé, com o endereço de /privacidade/ e sem hidden, para quem não tem JavaScript', () => {
  const pol = (index.match(/<footer[\s\S]*?<\/footer>/) || [''])[0].match(/<a [^>]*id="politica-link"[^>]*>/);
  return !!pol && atr(pol[0], 'href') === '/privacidade/' && !/\bhidden\b/.test(pol[0]);
});

// ========== A3: a política, o aceite e o PDF (seções 3.14, 3.15, 5 e 7 do PRD) ==========
titulo('A3. Política, aceites, texto de dados e PDF');
const POLITICA = [   // o texto inteiro da seção 5, na ordem: h1, h2 e p
  ['h1', 'Política de privacidade'],
  ['p', 'Esta página explica o que o site projeto2050.com faz com os seus dados. Quem responde por eles é Tiago Piassum, pessoa física. O Projeto 2050 é um projeto dele, sem empresa própria. Atualizada em 24 de dezembro de 2026.'],
  ['h2', 'O que guardamos'],
  ['p', 'Quando você preenche um formulário do site (o simulador, a lista de espera, o Jovem 2050 ou a aplicação à Consultoria Global), guardamos o seu nome, o seu e-mail e o seu WhatsApp, que é opcional no simulador e nas listas e pedido na aplicação à Consultoria Global, junto com o texto do aceite que você marcou e as datas.'],
  ['p', 'Do simulador, guardamos as respostas e o resultado da conta, como onde você mora, quanto custa a sua vida, para onde quer ir, a sua idade, quanto já investiu, quanto guarda por mês e se baixou o relatório em PDF. Na aplicação à Consultoria Global, guardamos também a faixa de patrimônio e a mensagem que você escreve.'],
  ['p', 'Guardamos ainda de onde você chegou ao site, como o link de origem, quem indicou, a página anterior, o tipo de aparelho e se você abriu o site dentro do Instagram.'],
  ['h2', 'Para que usamos'],
  ['p', 'Para mandar o seu plano por e-mail, com o relatório em PDF, avisar do lançamento do Projeto 2050 e mandar conteúdos do Projeto 2050 por e-mail e WhatsApp. As respostas do simulador ficam guardadas para montar o seu Plano de Voo quando o Projeto 2050 abrir. Se você aplicou à Consultoria Global, a equipe usa os dados para falar com você sobre ela.'],
  ['p', 'Os formulários só enviam com o aceite marcado.'],
  ['h2', 'Onde ficam'],
  ['p', 'Numa planilha do Google, na conta do Tiago Piassum. Uma cópia vai para o sistema interno da Rivool, plataforma de dólar e ativos digitais de que o Tiago é CEO. Quem aplica à Consultoria Global vira também um contato no sistema comercial da Rivool.'],
  ['p', 'O seu navegador guarda o seu contato e de onde você chegou ao site até você apagar os dados do site, e as respostas da simulação até você fechar a aba. Se um envio falhar, ele guarda uma cópia desse envio para tentar de novo na sua próxima visita. É para você não precisar digitar de novo, e isso fica só no seu aparelho.'],
  ['h2', 'Quem vê'],
  ['p', 'O Tiago e a equipe dele, pela planilha e pelo aviso por e-mail que chega a cada contato novo. É a equipe dele que fala com quem aplica à Consultoria Global. Quem tem acesso à área de vendas do sistema da Rivool também vê a lista de quem se registrou, com as respostas da simulação.'],
  ['p', 'Não vendemos os seus dados. Alguns serviços passam por eles para o site funcionar. O Google guarda a planilha e envia os e-mails. O GitHub hospeda o site e registra o endereço IP de quem visita, por segurança. O cdnjs, da Cloudflare, entrega duas bibliotecas de código que a página usa, a da animação das bandeiras, quando a página abre, e a que monta o relatório em PDF, quando você pede o PDF. A Cloudflare também confere, no formulário de quem ainda não deixou contato neste navegador, se quem preenche é uma pessoa e não um robô, e para isso recebe o seu endereço IP e dados do navegador.'],
  ['h2', 'Por quanto tempo'],
  ['p', 'Enquanto você estiver na lista, ou até pedir para sair.'],
  ['h2', 'Como ver, corrigir ou apagar os seus dados'],
  ['p', 'Responda qualquer e-mail do Projeto 2050. Pelo mesmo caminho você pede para parar de receber mensagens. Quando você pede para apagar, os dados que vieram do site saem da planilha e do sistema da Rivool.'],
  ['h2', 'Medição e cookies'],
  ['p', 'O site usa o pixel da Meta, a empresa do Facebook e do Instagram, para medir as visitas e o resultado dos anúncios do Projeto 2050. Ele carrega na página inicial e nas páginas da Assinatura, da Consultoria Global e do Jovem 2050, e avisa a Meta quando você abre uma dessas páginas, clica em um botão, usa o simulador ou envia um formulário. Para isso a Meta grava cookies no seu navegador e recebe o endereço da página e o seu endereço IP. Quando você envia um formulário, o pixel pode mandar à Meta dados de contato que você digitou, como nome, e-mail e telefone, transformados em código, para ela reconhecer a sua conta.'],
  ['p', 'O site também usa o Google Analytics, do Google, para contar as visitas e saber quais páginas são lidas e quais formulários são enviados. Ele carrega em todas as páginas, menos nesta, grava cookies no seu navegador e recebe o endereço da página, a página de onde você veio, o tipo de aparelho, a região aproximada, tirada do seu endereço IP, e o que você faz na página, como abrir o simulador ou enviar um formulário. O Google Analytics não recebe o seu nome, o seu e-mail, o seu telefone nem os valores que você digita. Os cookies dele duram até dois anos, conforme o navegador, e os dados ligados ao seu navegador ficam guardados por 14 meses.'],
  ['p', 'Com a medição do pixel da Meta, o Projeto 2050 pode mostrar anúncios no Facebook e no Instagram a quem visitou o site. Você escolhe os anúncios que vê nas preferências de anúncios da sua conta da Meta, e pode recusar os cookies da Meta e do Google bloqueando os cookies no seu navegador.']
];
const privMain = privacidade ? (privacidade.match(/<main>[\s\S]*<\/main>/) || [''])[0] : '';
t('A3', '5. a política tem o título, a descrição, o texto inteiro do PRD e o link "Voltar ao simulador" para /', () => {
  if (!privacidade) return false;
  const feitos = [...privMain.matchAll(/<(h1|h2|p)\b[^>]*>([\s\S]*?)<\/\1>/g)].map(m => [m[1], texto(m[2])]);
  const iguais = JSON.stringify(feitos) === JSON.stringify(POLITICA);
  if (!iguais) console.log('      o texto da política difere do PRD');
  const voltar = elementos(privMain, 'a')[0];
  return iguais && (privacidade.match(/<title>([^<]*)<\/title>/) || [])[1] === 'Política de privacidade · Projeto 2050' &&
    (privacidade.match(/<meta name="description" content="([^"]*)"/) || [])[1] === 'Como o site do Projeto 2050 guarda e usa os dados de quem preenche o simulador e os formulários, e como pedir para ver, corrigir ou apagar.' &&
    elementos(privMain, 'a').length === 1 && voltar.txt === 'Voltar ao simulador' && atr(voltar.attrs, 'href') === '/';
});
t('A3', '14. a política não tem src, href ou url() relativo, nem JavaScript, nem endereço de fora do domínio, nem colchete no texto', () => {
  if (!privacidade) return false;
  const relativos = [...privacidade.matchAll(/(?:\bsrc|\bhref)="([^"]*)"|url\(\s*["']?([^"')]*)/g)].map(m => m[1] ?? m[2]).filter(u => !/^(\/|#|data:|https:\/\/www\.projeto2050\.com)/.test(u));
  const fora = [...privacidade.matchAll(/https?:\/\/[^"'\s)<]+/g)].map(m => m[0]).filter(u => !u.startsWith('https://www.projeto2050.com'));
  if (relativos.length || fora.length) console.log('      relativos: ' + JSON.stringify(relativos) + ' fora: ' + JSON.stringify(fora));
  return relativos.length === 0 && fora.length === 0 && !/<script|\bon[a-z]+="/i.test(privacidade) && !/[\[\]]/.test(texto(privMain));
});
t('A3', '14. o <lastmod> da política no sitemap é a data de "Atualizada em"', () => {
  const m = (privacidade || '').match(/Atualizada em (\d+) de dezembro de (\d{4})/), lm = (sitemap.match(/<loc>https:\/\/www\.projeto2050\.com\/privacidade\/<\/loc>\s*<lastmod>([^<]*)<\/lastmod>/) || [])[1];
  return !!m && lm === m[2] + '-12-' + m[1].padStart(2, '0');
});
t('A3', '3.14 TEXTO_DADOS é o da seção 3.14 e o link da política aparece no formulário com POLITICA_URL', () => {
  const dados = (index.match(/const TEXTO_DADOS = "([^"]*)"/) || [])[1];
  return dados === 'Usamos seu nome, e-mail e WhatsApp para enviar seu plano, avisar sobre o lançamento do Projeto 2050 e mandar conteúdos. Suas respostas ficam guardadas para montar seu Plano de Voo quando você entrar. Os dados ficam numa planilha do Google do Tiago Piassum, com uma cópia no sistema da Rivool, onde quem tem acesso à área de vendas vê a lista. Não vendemos seus dados. Para sair ou pedir a exclusão, responda qualquer e-mail do Projeto 2050.' &&
    /CONFIG\.POLITICA_URL \? ` <a href="\$\{esc\(CONFIG\.POLITICA_URL\)\}" target="_blank" rel="noopener">Política de privacidade<\/a>\.`/.test(index);
});

// o envio leva o aceite que a pessoa marcou: a montagem do payload, extraída do index.html e rodada com contatos de exemplo
const montar = contato => {
  const src = (cadastro.match(/function payload\(modo\)\{[\s\S]*?\r?\n\}/) || [])[0];
  if (!src) throw new Error('não achei function payload(modo) em js/cadastro.js');
  const faz = new Function('contato', 'leadId', 'origem', 'urlBase', 'ganchos', 'navigator', src + '; return payload;');
  return faz(contato, 'S1', { utm_source: '', utm_medium: '', utm_campaign: '', utm_content: '', ref: '', indicado_por: '', referrer: '' }, () => 'https://www.projeto2050.com/', {}, { userAgent: 'teste' });
};
const base = { nome: 'Teste', email: 'teste@exemplo.com', whatsapp: '', aceites: [] };
const extrai = (nome, params, fonte = index) => new Function(...params, 'return ' + (fonte.match(new RegExp('const ' + nome + ' = ([^;\r\n]*);')) || [, 'undefined'])[1]);
const comAceite = extrai('comAceite', [], cadastro)(), aceitesDe = extrai('aceitesDe', [], cadastro)();
const aceiteAtual = c => extrai('aceiteAtual', ['contato', 'TEXTO_ACEITE'])(c, TEXTO_ACEITE)();
t('A3', '3.15 payload: com o aceite atual guardado, consentimento "sim" e o texto atual', () => {
  const p = montar({ ...base, aceites: [TEXTO_ACEITE] })('simulador');
  return p.consentimento === 'sim' && p.consentimento_texto === TEXTO_ACEITE && p.modo === 'simulador';
});
t('A3', '3.15 payload: com o aceite da consultoria guardado, leva o texto da consultoria e não o do simulador', () => {
  const p = montar({ ...base, aceites: [TEXTO_ACEITE_CONS] })('consultoria global');
  return p.consentimento === 'sim' && p.consentimento_texto === TEXTO_ACEITE_CONS;
});
t('A3', '3.15 payload: contato guardado antes do texto (só aceite: true) não afirma aceite nenhum, nem apaga o que a planilha tem', () => {
  const p = montar({ ...base, aceite: true, aceites: aceitesDe({ aceite: true }) })('simulador');
  return !('consentimento' in p) && !('consentimento_texto' in p);
});
t('A3', '3.15 simulador e depois Consultoria: o envio leva os dois textos na ordem em que foram marcados, e o aceite do simulador continua valendo', () => {
  const aceites = comAceite(comAceite([], TEXTO_ACEITE), TEXTO_ACEITE_CONS);
  const p = montar({ ...base, aceites })('consultoria global');
  return p.consentimento === 'sim' && p.consentimento_texto === TEXTO_ACEITE + ' | ' + TEXTO_ACEITE_CONS && aceiteAtual({ email: 'a@b.co', aceites }) === true;
});
t('A3', '3.15 Consultoria sozinha não libera o plano; o mesmo texto marcado de novo não duplica na lista', () => {
  const soCons = comAceite([], TEXTO_ACEITE_CONS), dois = comAceite(comAceite([], TEXTO_ACEITE), TEXTO_ACEITE);
  return aceiteAtual({ email: 'a@b.co', aceites: soCons }) === false && dois.length === 1 && comAceite(comAceite(soCons, TEXTO_ACEITE), TEXTO_ACEITE_CONS).length === 2;
});
t('A3', '3.15 o receptor corta consentimento_texto em 500 caracteres: os textos de aceite e os separadores juntos cabem', () => {
  const todos = [...cadastro.matchAll(/const (TEXTO_ACEITE\w*) = "([^"]*)";/g)].map(m => m[2]);
  return todos.length >= 2 && todos.join(' | ').length <= 500;
});
t('A3', '3.15 quem já tinha aceitado versões antigas: o texto novo toma o lugar do antigo do mesmo formulário, e o registro cabe nos 500', () => {
  const planoVelho = 'Aceito receber meu plano e conteúdos do Projeto 2050 por e-mail e WhatsApp. Posso sair quando quiser.';
  const consVelho = 'Aceito ser contatado pela equipe do Tiago Piassum e pelo time da Rivool por e-mail e WhatsApp sobre a Consultoria Global. Posso sair quando quiser.';
  const r = comAceite([planoVelho, TEXTO_ACEITE, consVelho], TEXTO_ACEITE_CONS), so = comAceite([planoVelho], TEXTO_ACEITE_CONS);
  return JSON.stringify(r) === JSON.stringify([TEXTO_ACEITE, TEXTO_ACEITE_CONS]) && r.join(' | ').length <= 500 && JSON.stringify(so) === JSON.stringify([planoVelho, TEXTO_ACEITE_CONS]);
});
t('A3', '3.15 o aceite guardado: lista sem repetição, gravada por formulário; contato do formato anterior migra; aceite: true sem texto não vale', () => {
  const ligar = [...codigoDoFormulario.matchAll(/ligarForm\("([clk])-", \{([^}]*?)(?:, extra:[^}]*)?\}, async/g)];
  const textos = Object.fromEntries(ligar.map(m => [m[1], (m[2].match(/texto: (\w+)/) || [])[1]]));
  return textos.c === 'TEXTO_ACEITE' && textos.l === 'TEXTO_ACEITE' && textos.k === 'TEXTO_ACEITE_CONS' &&
    /Object\.assign\(contato, \{[^}]*aceites: comAceite\(contato\.aceites, o\.texto\)[^}]*\}\);/.test(cadastro) && /gravar\("p2050_lead", \{[^}]*aceites: contato\.aceites \} \}\);/.test(cadastro) &&
    /contato\.aceites = aceitesDe\(contato\);/.test(cadastro) &&
    /plano: aceiteAtual\(\)/.test(index) && /btnSeguir\(true, aceiteAtual\(\) \? "Ver meu relatório completo" : "Receber meu relatório completo", aceiteAtual\(\) \? "plano" : "contato"\)/.test(index) &&
    JSON.stringify(aceitesDe({ aceiteTexto: 'x' })) === '["x"]' && JSON.stringify(aceitesDe({ aceites: ['a', 'b'] })) === '["a","b"]' &&
    aceitesDe({ aceite: true }).length === 0 && aceitesDe({}).length === 0 &&
    aceiteAtual({ email: 'a@b.co', aceites: [TEXTO_ACEITE] }) === true &&
    aceiteAtual({ email: 'a@b.co', aceites: [TEXTO_ACEITE_CONS] }) === false &&                       // aceitou só em outro formulário
    aceiteAtual({ email: 'a@b.co', aceites: ['Aceito receber meu plano e conteúdos do Projeto 2050 por e-mail e WhatsApp. Posso sair quando quiser.'] }) === false &&   // o texto antigo
    aceiteAtual({ aceites: [TEXTO_ACEITE] }) === false;                                               // sem e-mail
});
t('A3', '3.15 enviarSimulacao só envia com o aceite atual do simulador, e nenhum payload() leva o texto de outro formulário por argumento', () =>
  /async function enviarSimulacao\(\)\{\s*if \(!aceiteAtual\(\) \|\| !simulacaoCompleta\(\)\) return;/.test(index) && !/payload\([^)]*TEXTO_ACEITE/.test(index));
t('A3', '7. a frase do PDF é a do PRD, só desenhada quando o botão leva à Rivool, no trecho comum e no Pdf.gs gerado', () => {
  const FRASE = 'Tiago Piassum é CEO da Rivool, plataforma de dólar e ativos digitais. O botão ao lado é um link de indicação dele. O simulador é gratuito e não exige conta na Rivool.';
  const i = index.indexOf('/* PDF-INICIO */'), f = index.indexOf('/* PDF-FIM */'), pdfGs = ler('receptor/Pdf.gs') || '';
  const regra = /if \(d\.ctaUrl !== "https:\/\/" \+ d\.site\) quebra\(transparencia, "texto", 5\.6, lf\)\.slice\(0, 2\)\.forEach\(\(l, i\) => txt\(l, M, 292\.2 \+ i \* 2\.2, \{ s:5\.6, c:C\.apoioT \}\)\);/;
  return [index.slice(i, f), pdfGs].every(c => c.includes('const transparencia = "' + FRASE + '";') && regra.test(c) && c.includes('caber(frase, M, 282.6,') && c.includes('caber(refaz, M, 288,') && c.includes('doc.link(M, 284.7, lf, 4.6'));
});

t('A3', 'PRD 10, 8: nenhuma função de js/cadastro.js é declarada no index.html, o CONFIG e o movimento saíram dele, e os três arquivos vêm antes do script da home', () => {
  const nomes = [...cadastro.matchAll(/^(?:async )?function (\w+)\(/gm)].map(m => m[1]).concat([...cadastro.matchAll(/^const (\w+) = (?:async )?(?:\([^)]*\)|\w+) =>/gm)].map(m => m[1]));
  const repetidas = nomes.filter(n => new RegExp('^\\s*(?:async\\s+)?function\\s+' + n.replace('$', '\\$') + '\\s*\\(|^\\s*(?:const|let|var)\\s+' + n.replace('$', '\\$') + '\\s*=', 'm').test(index));
  if (repetidas.length) console.log('      repetidas no index.html: ' + repetidas.join(', '));
  const fonteIndex = index.replace(/\r\n/g, '\n');   // os três com / na frente e ?v= (o hash é conferido em testa_gerador.py)
  const ordem = [/<script src="\/js\/movimento\.js\?v=[0-9a-f]{8}"><\/script>/, /<script src="\/js\/config\.js\?v=[0-9a-f]{8}"><\/script>/, /<script src="\/js\/cadastro\.js\?v=[0-9a-f]{8}"><\/script>/, /<script>\n\(function\(\)\{\n"use strict";/].map(x => fonteIndex.search(x));
  return nomes.length >= 15 && ['payload', 'enviar', 'ligarForm', 'abrirLista', 'abrirConsultoria', 'camposContato', 'campoAceite', 'fecharDlg', 'evento'].every(n => nomes.includes(n)) && repetidas.length === 0 &&
    !/\bconst CONFIG = /.test(index) && !/classList\.add\("mov"\)/.test(index) && ordem.every((x, i) => x >= 0 && (i === 0 || x > ordem[i - 1]));
});

// ========== PRD 10, seção 9: o que muda na página inicial (tarefa T5) ==========
titulo('PRD 10, 9. A página inicial leva às páginas de produto');
const SETA_BTN = /<svg class="seta"[^>]*aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"\/><\/svg>/;
t('T5', '9.1 o botão de cada cartão de produto é um link para a página, o cartão continua clicável e o do simulador não muda', () => {
  const cartoes = elementos(secao('produtos'), 'article', /class="cartao clicavel/), por = h3 => cartoes.find(c => elementos(c.html, 'h3')[0].txt === h3);
  const quer = [['Projeto 2050', '/assinatura/', 'Conhecer a assinatura'], ['Consultoria Global', '/consultoria-global/', 'Conhecer a Consultoria'], ['Jovem 2050', '/jovem-2050/', 'Conhecer o Jovem 2050']];
  const sim = por('Simulador Sua vida global');
  return cartoes.length === 4 && quer.every(([h3, href, rotulo]) => {
    const c = por(h3), acao = c && { html: (c.html.match(/<div class="acao">([\s\S]*?)<\/div>/) || [, ''])[1] };
    return !!acao && !/<button/.test(c.html) && elementos(acao.html, 'a').length === 1 && elementos(acao.html, 'a')[0].attrs.includes('class="link"') && atr(elementos(acao.html, 'a')[0].attrs, 'href') === href && elementos(acao.html, 'a')[0].txt === rotulo;
  }) && !!sim && elementos(sim.html, 'a')[0].txt === 'Fazer meu planejamento global' && atr(elementos(sim.html, 'a')[0].attrs, 'href') === '#sim';
});
t('T5', '9.2 #projeto encurta: título, um parágrafo, o preço, o botão-link "Conhecer a assinatura" e a frase legal; saem os pilares e o desenho do método 20/50', () => {
  const s = secao('projeto'), a = elementos(s, 'a', /class="btn/)[0];
  return elementos(s, 'h2')[0].txt === '20 trilhas. Um plano até 2050.' && elementos(s, 'p', /class="txt/).length === 1 && elementos(s, 'p', /class="txt/)[0].txt.startsWith('Uma comunidade por assinatura que junta educação') &&
    /class="preco[^"]*"><b class="num">R\$&nbsp;149<\/b><span>por mês · assinatura única · abre em breve<\/span>/.test(s) &&
    !!a && atr(a.attrs, 'href') === '/assinatura/' && a.txt === 'Conhecer a assinatura' && SETA_BTN.test(a.html) && elementos(s, 'button').length === 0 &&
    elementos(s, 'p', /class="legal/)[0].txt === 'O Projeto 2050 é educação e acompanhamento: não faz custódia, não executa ordens e não dá recomendação individual de investimento.' &&
    !/pilares|class="metodo|class="seg|class="trilho|Academia 2050|7 de 20 trilhas|Valores de exemplo/.test(s) && /class="colagem/.test(s);
});
t('T5', '9.3 #consultoria encurta: título, subtítulo, o primeiro parágrafo e dois botões ("Conhecer a Consultoria" é link, "Quero aplicar" abre a janela); saem as três etapas e o segundo parágrafo', () => {
  const s = secao('consultoria'), ps = elementos(s, 'p', /class="txt/), link = elementos(s, 'a', /class="btn/)[0], abre = elementos(s, 'button')[0];
  return elementos(s, 'h2')[0].txt === 'Consultoria de planejamento patrimonial' && elementos(s, 'p', /class="sub2/)[0].txt === 'Do número ao plano de vida' &&
    ps.length === 1 && ps[0].txt.startsWith('Para empresários e investidores com patrimônio a partir de R$ 1 milhão') &&
    !!link && atr(link.attrs, 'href') === '/consultoria-global/' && link.txt === 'Conhecer a Consultoria' && SETA_BTN.test(link.html) &&
    !!abre && abre.txt === 'Quero aplicar' && atr(abre.attrs, 'data-abrir') === 'consultoria' && atr(abre.attrs, 'type') === 'button' && elementos(s, 'button').length === 1 &&
    !/<ol|class="etapas|Aplicação|Entrevista|Encontros|O simulador dá o número/.test(s);
});
t('T5', '9.4 nada na home abre a lista nem o Jovem; a janela da consultoria (o botão da seção e o do relatório) e o formulário do simulador ficam', () => {
  const abrir = [...index.matchAll(/data-abrir="([^"]*)"/g)].map(m => m[1]);
  return !abrir.includes('lista') && !abrir.includes('jovem') && abrir.length === 2 && abrir.every(a => a === 'consultoria') && /data-abrir="consultoria">Quero aplicar<\/button>/.test(index) &&
    /ligarForm\("c-"/.test(index) && /function abrirLista\(/.test(cadastro) && /function abrirConsultoria\(/.test(cadastro);
});
t('A3', 'PRD 18: o #f-contato leva campoCaptcha("c-") por último e repassa a prova ao envio; a chave pública do Turnstile está em js/config.js; a janela e a home usam o mesmo campo', () => {
  const form = (index.match(/<form id="f-contato"[\s\S]*?<\/form>/) || [''])[0];
  return /\$\{campoCaptcha\("c-"\)\}\s*<\/form>$/.test(form) && /\bcampoCaptcha\b[^}]*\} = Cadastro;/.test(index) && /ligarForm\("c-", \{[^}]*\}, async prova => \{[\s\S]*?enviar\(payload\("simulador"\), prova\)/.test(index) &&
    CONFIG.TURNSTILE_SITEKEY === '0x4AAAAAAGk4dADIjiLW-o7o' && /\$\{campoCaptcha\("l-"\)\}\s*<div class="acao-fixa">/.test(cadastro) && /\$\{campoCaptcha\("k-"\)\}\s*<div class="acao-fixa">/.test(cadastro) &&
    /\.captcha\{[^}]*min-height:65px/.test(index) && /\.captcha\{[^}]*min-height:65px/.test(ler('css/site.css'));
});
t('A3', 'PRD 18: o ?v= de js/config.js e de js/cadastro.js no index.html é o começo do sha256 do arquivo (sem CR)', () => {
  const hash = f => require('crypto').createHash('sha256').update((ler(f) || '').replace(/\r\n/g, '\n')).digest('hex').slice(0, 8);
  return ['config', 'cadastro'].every(n => index.includes('<script src="/js/' + n + '.js?v=' + hash('js/' + n + '.js') + '"></script>'));
});

t('T5', '9.5 o link "Conhecer o Projeto 2050" do relatório leva a /assinatura/, e nada na página leva mais a #projeto', () =>
  /<a class="link" href="\/assinatura\/">Conhecer o Projeto 2050<span aria-hidden="true">\$\{SETA16\}<\/span><\/a>/.test(index) && !/href="#projeto"|href="\/#projeto"/.test(index));
t('T5', '9.6 as colunas do rodapé trazem os produtos (Assinatura, Consultoria Global e Jovem 2050) antes do conteúdo (Blog, Dados, Dolarização e Perguntas)', () => {
  const cols = elementos(rodape, 'div', /class="rodape-cols"/)[0], ls = elementos(cols.html, 'a').map(a => [a.txt, atr(a.attrs, 'href')]);
  return JSON.stringify(ls.slice(0, 7)) === JSON.stringify([['Assinatura', '/assinatura/'], ['Consultoria Global', '/consultoria-global/'], ['Jovem 2050', '/jovem-2050/'], ['Blog', '/blog/'], ['Dados', '/dados/'], ['Dolarização', '/dolarizar-patrimonio/'], ['Perguntas', '#faq']]);
});
t('T5', '9.7 a pergunta "O que é o Projeto 2050?" termina em "Os detalhes estão na página da assinatura." (com o link na tela, sem ele no FAQPage)', () => {
  const d = elementos(secao('faq'), 'details').find(x => /<summary[^>]*>O que é o Projeto 2050\?<\/summary>/.test(x.html));
  const q = grafo()['@graph'].find(n => n['@type'] === 'FAQPage').mainEntity.find(x => x.name === 'O que é o Projeto 2050?');
  return !!d && !!q && /Os detalhes estão na <a href="\/assinatura\/">página da assinatura<\/a>\.<\/p>/.test(d.html) && q.acceptedAnswer.text.endsWith(' Os detalhes estão na página da assinatura.') && !/href/.test(q.acceptedAnswer.text);
});
t('T5', '9.8 o nó Service dos dados estruturados aponta para /consultoria-global/', () => {
  const sv = grafo()['@graph'].find(n => n['@type'] === 'Service');
  return sv.url === 'https://www.projeto2050.com/consultoria-global/';
});

// ---------- o topo não depende de JavaScript (auditoria de dezembro) ----------
const VAZIAS = /^(area|base|br|col|embed|hr|img|input|link|meta|source|track|wbr)$/;
const abertosAte = (html, marca) => {   // os elementos abertos (tag e atributos) no ponto em que a marca aparece
  const pilha = [], fim = html.indexOf(marca);
  for (const m of html.slice(0, fim).matchAll(/<(\/?)([a-zA-Z][a-zA-Z0-9]*)\b([^>]*)>/g)) {
    if (m[1]) { const i = pilha.map(e => e.tag).lastIndexOf(m[2].toLowerCase()); if (i >= 0) pilha.length = i; }
    else if (!VAZIAS.test(m[2].toLowerCase()) && !/\/$/.test(m[3])) pilha.push({ tag: m[2].toLowerCase(), attrs: m[3] });
  }
  return pilha;
};
t('S1', '1.1 o botão principal do topo (#cta-hero) não está dentro de nenhum elemento com hidden', () =>
  corpo.includes('id="cta-hero"') && abertosAte(corpo, 'id="cta-hero"').every(e => !/\bhidden\b/.test(e.attrs)));
t('S1', '1.2 o H1 do topo vem antes do cartão do globo no HTML, e o cartão não tem hidden', () => {
  const c = corpo.indexOf('id="globo-cartao"');
  return corpo.indexOf('<h1 class="hero-t"') > 0 && corpo.indexOf('<h1 class="hero-t"') < c && !/\bhidden\b/.test(corpo.slice(corpo.lastIndexOf('<', c), corpo.indexOf('>', c)));
});

// ---------- marca: "Projeto 2050" é o nome do site, "2050 Wealth" o nome alternativo ----------
t('S2', '2.1 o Organization do projeto tem name "Projeto 2050" e alternateName "2050 Wealth"; WebSite.name e og:site_name seguem "Projeto 2050"', () => {
  const g = grafo()['@graph'], o = g.find(n => n['@id'] === 'https://www.projeto2050.com/#projeto2050');
  return o['@type'] === 'Organization' && o.name === 'Projeto 2050' && o.alternateName === '2050 Wealth' &&
    g.find(n => n['@type'] === 'WebSite').name === 'Projeto 2050' && /<meta property="og:site_name" content="Projeto 2050">/.test(head);
});
t('S2', '2.2 o Person tem image com o endereço completo de um arquivo que existe, a mesma foto do #sobre', () => {
  const img = grafo()['@graph'].find(n => n['@type'] === 'Person').image, arq = (img || '').replace('https://www.projeto2050.com/', '');
  return /^https:\/\/www\.projeto2050\.com\/img\/tiago-palestra\.(jpg|webp)$/.test(img || '') && fs.existsSync(path.join(raiz, arq)) && secao('sobre').includes('tiago-palestra');
});

console.log('\n' + (feitos - falhas) + ' de ' + feitos + ' passaram' + (so ? ' (só ' + so + ')' : '') + '.');
process.exit(falhas ? 1 : 0);
