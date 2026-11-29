/**
 * Mantém o FAQPage dos dados estruturados (PRD 7, seção 6) igual às perguntas visíveis de #faq.
 * O texto das perguntas e das respostas tem uma fonte só, o HTML de #faq: este script o lê, regrava
 * o mainEntity do FAQPage dentro do <script type="application/ld+json"> do cabeçalho e deixa o resto
 * do bloco como está (ele é estático, escrito à mão no index.html).
 *
 * Uso:  node _ferramentas/gerar_dados_estruturados.js
 * Rode de novo sempre que uma pergunta ou resposta de #faq mudar. O teste _testes/testa-pagina.js
 * falha se o bloco não bater com as perguntas.
 */
const fs = require('fs'), path = require('path');
const ABRE = '<script type="application/ld+json">', FECHA = '</script>';

// o mesmo texto que o teste compara: tags viram espaço, entidades viram o caractere, espaços se juntam
// Decodifica as numéricas (&#233; &#xE9;), as nomeadas de NOMES e as acentuadas (&eacute; &atilde; &ccedil;); entidade que não conhece é erro, para não ir crua ao JSON.
const NOMES = { nbsp: ' ', amp: '&', quot: '"', apos: "'", lt: '<', gt: '>', lsquo: '‘', rsquo: '’', ldquo: '“', rdquo: '”', ndash: '–', mdash: '—', hellip: '…', ordm: 'º', ordf: 'ª', copy: '©' };
const MARCA = { acute: '́', grave: '̀', circ: '̂', tilde: '̃', uml: '̈', cedil: '̧' };
const entidade = (e, n) => {
  if (n[0] === '#') return String.fromCodePoint(n[1] === 'x' || n[1] === 'X' ? parseInt(n.slice(2), 16) : +n.slice(1));
  const acento = n.match(/^([A-Za-z])(acute|grave|circ|tilde|uml|cedil)$/);
  if (acento) return (acento[1] + MARCA[acento[2]]).normalize('NFC');
  if (n in NOMES) return NOMES[n];
  throw new Error('Entidade HTML que o gerador não conhece: ' + e);
};
const texto = h => h.replace(/<[^>]*>/g, ' ').replace(/&(#?\w+);/g, entidade).replace(/\s+/g, ' ').replace(/ ([.,;!?])/g, '$1').trim();

function perguntas(html) {
  const faq = html.match(/<section[^>]*\bid="faq"[\s\S]*?<\/section>/);
  if (!faq) throw new Error('Não achei a seção #faq no index.html.');
  return [...faq[0].matchAll(/<details\b[^>]*>\s*<summary[^>]*>([\s\S]*?)<\/summary>([\s\S]*?)<\/details>/g)].map(m => ({
    '@type': 'Question', name: texto(m[1]),
    acceptedAnswer: { '@type': 'Answer', text: texto(m[2]) }
  }));
}

// Devolve o html com o FAQPage refeito; igual ao de entrada quando já estava em dia.
function gerar(html) {
  const i = html.indexOf(ABRE);
  if (i < 0) throw new Error('Não achei o bloco ' + ABRE + ' no index.html.');
  const ini = i + ABRE.length, fim = html.indexOf(FECHA, ini), eol = html.includes('\r\n') ? '\r\n' : '\n';
  const dados = JSON.parse(html.slice(ini, fim));
  const faq = dados['@graph'].find(n => n['@type'] === 'FAQPage');
  if (!faq) throw new Error('O bloco não tem o FAQPage.');
  faq.mainEntity = perguntas(html);
  return html.slice(0, ini) + eol + JSON.stringify(dados, null, 2).replace(/</g, '\\u003c').replace(/\n/g, eol) + eol + html.slice(fim);
}

module.exports = { gerar };

if (require.main === module) {
  const arq = path.join(__dirname, '..', 'index.html'), html = fs.readFileSync(arq, 'utf8'), novo = gerar(html);
  if (novo === html) console.log('Dados estruturados já estão em dia.');
  else { fs.writeFileSync(arq, novo); console.log('FAQPage dos dados estruturados regravado no index.html.'); }
}
