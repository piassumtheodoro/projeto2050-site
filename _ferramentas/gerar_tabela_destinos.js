/**
 * Gera a tabela dos destinos de "Como a conta é feita" (PRD 7, seção 4) a partir do próprio index.html.
 * Lê o objeto PAISES (do index.html) e o CONFIG (de js/config.js), monta o <details class="tabela"> e o escreve entre os marcadores
 * <!-- TABELA-DESTINOS-INICIO --> e <!-- TABELA-DESTINOS-FIM -->. Nenhum número é digitado à mão.
 *
 * Uso:  node _ferramentas/gerar_tabela_destinos.js
 * Rode de novo sempre que um nível de preços ou uma premissa (PPC, RETIRADA_MES, CAMBIO) mudar. O teste
 * _testes/testa-pagina.js falha se a tabela não bater com o código.
 */
const fs = require('fs'), path = require('path');
const INICIO = '<!-- TABELA-DESTINOS-INICIO -->', FIM = '<!-- TABELA-DESTINOS-FIM -->';
const CUSTO = 20000;   // a vida do exemplo do topo da página, em R$ por mês na média do Brasil

const bloco = (html, nome) => new Function('return ' + html.match(new RegExp('const ' + nome + ' = (\\{[\\s\\S]*?\\n\\});'))[1])();
const fmt = v => Math.round(v).toLocaleString('pt-BR');   // o mesmo fmt() da página
const esc = t => t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const brl = v => 'R$&nbsp;' + fmt(v), usd = v => 'US$&nbsp;' + fmt(v);
const link = (url, nome) => `<a href="${url}" target="_blank" rel="noopener noreferrer">${nome}</a>`;
const OWID = 'https://ourworldindata.org/grapher/gdp-price-levels-relative-to-the-us', BM = 'https://data.worldbank.org/indicator/PA.NUS.PPPC.RF';
const CC = 'https://creativecommons.org/licenses/by/4.0/deed.pt-br';

function montar(html, eol) {
  // o CONFIG mora em js/config.js (PRD 10, seção 8); um texto que traga o próprio CONFIG vale no lugar dele
  const CONFIG = bloco(/const CONFIG = /.test(html) ? html : fs.readFileSync(path.join(__dirname, '..', 'js', 'config.js'), 'utf8'), 'CONFIG'), PAISES = bloco(html, 'PAISES');
  const linhas = Object.values(PAISES)
    .map(([nome, , nivel]) => ({ nome, nivel, mes: CUSTO / CONFIG.PPC * nivel }))
    .sort((a, b) => a.mes - b.mes || a.nome.localeCompare(b.nome, 'pt-BR'));
  const retirada = (CONFIG.RETIRADA_MES * 100).toLocaleString('pt-BR');
  const cambio = 'R$&nbsp;' + CONFIG.CAMBIO.toLocaleString('pt-BR', { minimumFractionDigits: 2 });
  return [
    INICIO,
    '<details class="tabela rev">',
    `  <summary><span class="t-fechada">Ver os ${linhas.length} destinos</span><span class="t-aberta">Fechar a tabela</span></summary>`,
    `  <div class="tabela-rolo" role="region" aria-label="Tabela dos ${linhas.length} destinos" tabindex="0">`,
    '    <table>',
    `      <caption>Quanto custa por mês, em dólar, a vida de quem gasta ${brl(CUSTO)} por mês no Brasil, na média nacional, e o patrimônio que paga essa vida pela regra de retirada de ${retirada}% ao mês. Do menor custo ao maior.</caption>`,
    '      <thead><tr><th scope="col">Destino</th><th scope="col">Nível de preços (EUA = 1)</th><th scope="col">Custo por mês, US$</th><th scope="col">Patrimônio, US$</th></tr></thead>',
    '      <tbody>',
    ...linhas.map(l => `        <tr><th scope="row">${esc(l.nome)}</th><td>${l.nivel.toFixed(4).replace('.', ',')}</td><td>${fmt(l.mes)}</td><td>${fmt(l.mes / CONFIG.RETIRADA_MES)}</td></tr>`),
    '      </tbody>',
    '    </table>',
    '  </div>',
    `  <p class="legal">Dados do ${link(BM, 'Banco Mundial')}, Programa de Comparação Internacional, 2024, via ${link(OWID, 'Our World in Data')}, sob licença ${link(CC, 'CC BY 4.0')}. O nível de preços é o da economia inteira de cada país, em média nacional, sem o ajuste por estado que o simulador faz. Câmbio de referência de ${cambio}, premissa fixa do simulador. Pelo câmbio, a mesma vida custaria ${usd(CUSTO / CONFIG.CAMBIO)} em qualquer destino. Veja a <a href="/dados/">tabela em página própria, com o método</a>.</p>`,
    '</details>',
    FIM
  ].join(eol);
}

// Devolve o html com o trecho entre os marcadores refeito; igual ao de entrada quando já estava em dia.
function gerar(html) {
  const i = html.indexOf(INICIO), f = html.indexOf(FIM);
  if (i < 0 || f < i) throw new Error('Não achei ' + INICIO + ' e ' + FIM + ' no index.html.');
  return html.slice(0, i) + montar(html, html.includes('\r\n') ? '\r\n' : '\n') + html.slice(f + FIM.length);
}

module.exports = { gerar };

if (require.main === module) {
  const arq = path.join(__dirname, '..', 'index.html'), html = fs.readFileSync(arq, 'utf8'), novo = gerar(html);
  if (novo === html) console.log('Tabela dos destinos já está em dia.');
  else { fs.writeFileSync(arq, novo); console.log('Tabela dos destinos regravada no index.html.'); }
}
