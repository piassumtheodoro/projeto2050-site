"""Testes do gerador do blog (PRD 8, seção 15.1). Uso: python -X utf8 -m unittest discover _testes

Cada teste trabalha numa cópia do repositório numa pasta temporária. Os artigos "de estrago" saem do artigo de exemplo
(7.3) com um estrago pequeno, feito no próprio teste. A numeração dos testes de 15.1 é a do PRD: test_15_1_01 ... 12.
"""
import hashlib
import html
import json
import math
import re
import shutil
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

from PIL import Image

sys.dont_write_bytecode = True   # o gerador não deixa __pycache__ em _ferramentas/ (o do próprio teste nasce antes desta linha, e o .gitignore o cobre)
RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / '_ferramentas'))
import gerar_blog  # noqa: E402

SLUG = 'quanto-comprar-de-dolar-por-mes'
SITE = 'https://www.projeto2050.com'
UTM_ART = '/?utm_source=blog&utm_medium=artigo&utm_campaign=%s#sim' % SLUG
UTM_IDX = '/?utm_source=blog&utm_medium=indice#sim'
IMGS = ['tiago-avatar.webp', 'col-calculadora.webp', 'papel-pardo-a.webp', 'papel-pardo-b.webp', 'col-plano-de-voo.webp', 'col-mala.webp', 'col-mochila.webp',
        'icone-2050.png', 'icone-2050-180.png', 'previa-2.jpg']
CATEGORIAS = ['dolarizacao', 'comprar-dolar-para-investir', 'planejamento-patrimonial', 'viver-fora-e-custo-de-vida',
              'dolar-digital-e-ativos-tokenizados']
TRANSPARENCIA = ('Tiago Piassum é CEO da Rivool, plataforma de dólar e ativos digitais. O link para a Rivool nesta página é '
                 'um link de indicação dele. O simulador é gratuito e não exige conta na Rivool.')
TRANSPARENCIA_CURTA = ('Tiago Piassum é CEO da Rivool, plataforma de dólar e ativos digitais. '
                       'O simulador é gratuito e não exige conta na Rivool.')


SITEMAP_BASE = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n  <url>\n'
                '    <loc>https://www.projeto2050.com/</loc>\n    <lastmod>2026-11-29</lastmod>\n  </url>\n</urlset>\n')


def div(h, classe):
    """O <div class="classe"...> inteiro, com os <div> de dentro balanceados."""
    m = re.search(r'<div class="%s"[^>]*>' % re.escape(classe), h)
    assert m, classe
    prof, i = 0, m.start()
    for t in re.finditer(r'<div\b|</div>', h[i:]):
        prof += 1 if t.group(0) == '<div' else -1
        if prof == 0:
            return h[i:i + t.end()]
    raise AssertionError('div sem fim: ' + classe)


EXEMPLO = RAIZ / '_testes' / 'exemplo'   # o artigo de exemplo e as capas dele: os testes não leem _artigos/ nem img/blog/


def exemplo():
    return (EXEMPLO / (SLUG + '.md')).read_text(encoding='utf-8')


def sha(p):
    """O hash do conteúdo, sem diferença de fim de linha (o git do Windows pode trocar LF por CRLF no checkout)."""
    return hashlib.sha256(Path(p).read_bytes().replace(b'\r\n', b'\n')).hexdigest()


class Repo:
    """Cópia mínima do site numa pasta temporária."""

    def __init__(self, caso, artigos=True, index=None):
        self.raiz = Path(tempfile.mkdtemp(prefix='blog-teste-'))
        caso.addCleanup(shutil.rmtree, str(self.raiz), True)
        for nome in ('_modelos', 'css', 'fontes', 'privacidade', 'js'):
            shutil.copytree(RAIZ / nome, self.raiz / nome)
        shutil.copy(RAIZ / 'index.html', self.raiz / 'index.html')
        (self.raiz / 'sitemap.xml').write_text(SITEMAP_BASE, encoding='utf-8', newline='\n')
        (self.raiz / 'img' / 'blog').mkdir(parents=True)
        for f in IMGS:
            shutil.copy(RAIZ / 'img' / f, self.raiz / 'img' / f)
        (self.raiz / '_artigos').mkdir()
        if index:
            self.index(index)
        if artigos:
            self.artigo(SLUG, exemplo())

    def index(self, mutar):
        """Aplica a mudança ao index.html e ao js/config.js (o CONFIG mora lá). O trecho tem de existir em ao menos um dos dois."""
        aplicou = False
        for rel in ('index.html', 'js/config.js'):
            p = self.raiz / rel
            antes = p.read_text(encoding='utf-8')
            try:
                depois = mutar(antes)
            except AssertionError:   # o trecho que a mudança procura está no outro arquivo
                continue
            aplicou = True
            if depois != antes:
                p.write_text(depois, encoding='utf-8', newline='\n')
        assert aplicou, 'o trecho que a mudança procura não está nem no index.html nem no js/config.js'

    def artigo(self, slug, texto, capa=True):
        (self.raiz / '_artigos' / (slug + '.md')).write_text(texto, encoding='utf-8', newline='\n')
        if capa:
            for suf in ('.jpg', '-640.jpg'):
                shutil.copy(EXEMPLO / (SLUG + suf), self.raiz / 'img' / 'blog' / (slug + suf))

    def pagina(self, slug, texto):
        (self.raiz / '_paginas').mkdir(exist_ok=True)
        (self.raiz / '_paginas' / (slug + '.md')).write_text(texto, encoding='utf-8', newline='\n')

    def gerar(self, hoje=date(2026, 11, 29)):
        return gerar_blog.gerar(self.raiz, hoje=hoje)

    def le(self, rel):
        return (self.raiz / rel).read_text(encoding='utf-8')

    def existe(self, rel):
        return (self.raiz / rel).exists()


def exemplo_html(caso):
    """O artigo de exemplo gerado com a página inicial como está, para comparar com os casos de configuração."""
    r = Repo(caso)
    assert r.gerar().recusas == []
    return r.le('blog/%s/index.html' % SLUG)


def fake(n, categoria=None):
    """O artigo de exemplo com outro slug, outro título, outra categoria e outra data de publicação."""
    slug = 'artigo-numero-%02d' % n
    t = exemplo()
    t = t.replace('slug: ' + SLUG, 'slug: ' + slug)
    t = t.replace('titulo: Quanto comprar de dólar por mês para chegar à sua meta', 'titulo: Quanto comprar de dólar, artigo %02d' % n)
    t = t.replace('categoria: comprar-dolar-para-investir', 'categoria: ' + (categoria or CATEGORIAS[n % 5]))
    t = t.replace('publicado: 2026-11-29', 'publicado: 2026-11-%02d' % (n + 1)).replace('atualizado: 2026-11-29', 'atualizado: 2026-11-%02d' % (n + 1))
    return slug, t


def estraga(t, antigo, novo):
    assert antigo in t, antigo
    return t.replace(antigo, novo, 1)


def com_frase(frase):
    """O exemplo com uma frase a mais no fim do primeiro parágrafo de "Por onde começar?"."""
    return estraga(exemplo(), '## Por onde começar?\n\n', '## Por onde começar?\n\n' + frase + ' ')


class Base(unittest.TestCase):
    def repo(self, **kw):
        return Repo(self, **kw)

    def recusas(self, texto, **kw):
        r = self.repo(artigos=False, **kw)
        r.artigo(SLUG, texto)
        res = r.gerar()
        self.assertFalse(res.escrito, 'com recusa nada pode ser escrito')
        self.assertFalse(r.existe('blog'), 'com recusa não pode haver blog/')
        return [m for (_, m) in res.recusas], res

    def assertRecusa(self, texto, msg, **kw):
        ms, res = self.recusas(texto, **kw)
        self.assertIn(msg, ms, 'esperava a recusa %r, veio %r' % (msg, ms))
        for arq, _ in res.recusas:
            self.assertEqual(arq, '_artigos/%s.md' % SLUG)

    def assertRecusaComeca(self, texto, inicio, fim=''):
        ms, _ = self.recusas(texto)
        self.assertTrue(any(m.startswith(inicio) and m.endswith(fim) for m in ms), 'esperava %r ... %r, veio %r' % (inicio, fim, ms))

    def assertSemRecusa(self, texto):
        r = self.repo(artigos=False)
        r.artigo(SLUG, texto)
        res = r.gerar()
        self.assertEqual(res.recusas, [])
        return r


# ------------------------------------------------------------------------------------------------------------
# 15.1, as recusas: uma por família (E1 a E9) e uma por regra de texto (T1 a T7), com a mensagem exata
# ------------------------------------------------------------------------------------------------------------
class Recusas(Base):
    def test_E1_campo_ausente_ou_data_torta(self):
        msg = 'falta o campo %s, ou a data %s não está em AAAA-MM-DD.'
        t = exemplo()
        for campo in ('titulo', 'slug', 'categoria', 'tipo', 'resumo', 'resposta', 'publicado', 'atualizado', 'revisao', 'capa_alt', 'fontes'):
            with self.subTest(campo=campo):
                lin = [l for l in t.split('\n') if l.startswith(campo + ':')][0]
                if campo == 'fontes':
                    ini = t.index('fontes:\n'); fim = t.index('\n---\n', ini)
                    sem = t[:ini] + t[fim + 1:]
                else:
                    sem = t.replace(lin + '\n', '', 1)
                self.assertRecusa(sem, msg % (campo, campo))
        with self.subTest('data torta'):
            self.assertRecusa(estraga(t, 'publicado: 2026-11-29', 'publicado: 29/11/2026'), msg % ('publicado', 'publicado'))
        with self.subTest('data impossível'):
            self.assertRecusa(estraga(t, 'atualizado: 2026-11-29', 'atualizado: 2026-13-45'), msg % ('atualizado', 'atualizado'))
        with self.subTest('lido_em torto'):
            self.assertRecusa(estraga(t, 'lido_em: 2026-11-29', 'lido_em: ontem'), msg % ('fontes[1].lido_em', 'fontes[1].lido_em'))
        with self.subTest('mudanca quando atualizado é depois'):
            self.assertRecusa(estraga(t, 'atualizado: 2026-11-29', 'atualizado: 2026-12-15'), msg % ('mudanca', 'mudanca'))

    def test_E2_slug_diferente_do_arquivo(self):
        msg = 'o slug precisa ser igual ao nome do arquivo e não pode repetir outro artigo.'
        self.assertRecusa(estraga(exemplo(), 'slug: ' + SLUG, 'slug: outro-slug'), msg)
        with self.subTest('letra maiúscula ou barra no slug'):
            self.assertRecusa(estraga(exemplo(), 'slug: ' + SLUG, 'slug: ../' + SLUG), msg)

    def test_E3_categoria_fora_das_cinco(self):
        self.assertRecusa(estraga(exemplo(), 'categoria: comprar-dolar-para-investir', 'categoria: cripto'), 'a categoria cripto não existe.')

    def test_E4_endereco_publicado_sumiu(self):
        r = self.repo()
        sm = r.le('sitemap.xml').replace('</urlset>', '  <url>\n    <loc>%s/blog/antigo/</loc>\n    <lastmod>2026-11-01</lastmod>\n  </url>\n</urlset>' % SITE)
        (r.raiz / 'sitemap.xml').write_text(sm, encoding='utf-8', newline='\n')
        res = r.gerar()
        self.assertIn('o endereço /blog/antigo/ já foi publicado e sumiu. Endereço publicado não muda.', [m for _, m in res.recusas])
        self.assertFalse(res.escrito)

    def test_E5_corpo_fora_do_formato(self):
        msg = 'o corpo fora do formato do PRD 8, seção 7.2.'
        t = exemplo()
        casos = {
            'H1': estraga(t, '## Quanto comprar de dólar por mês?', '# Quanto comprar de dólar por mês?'),
            'H4': estraga(t, '## Por onde começar?', '#### Por onde começar?'),
            'HTML cru': com_frase('Veja <b>isto</b>.'),
            'tabela em barras': estraga(t, '## Por onde começar?\n\n', '## Por onde começar?\n\n| a | b |\n|---|---|\n| 1 | 2 |\n\n'),
            'bloco desconhecido': estraga(t, '## Por onde começar?\n\n', '## Por onde começar?\n\n```python\nx = 1\n```\n\n'),
        }
        for nome, texto in casos.items():
            with self.subTest(nome):
                self.assertRecusa(texto, msg)

    def test_E6_blocos_fora_da_regra(self):
        t = exemplo()
        conta = '```conta\ndestino: PRT\ncusto: 20000\nanos: 24\n```'
        acao = '```acao\nfrase: Troque Portugal pelo seu destino e o seu custo pelo seu.\n```'
        casos = {
            'conta': {
                'três blocos': (estraga(t, acao, acao + '\n\n' + conta + '\n\n' + conta), 'conta'),
                'destino fora de PAISES': (estraga(t, 'destino: PRT', 'destino: XXX'), 'conta'),
                'custo baixo': (estraga(t, 'custo: 20000', 'custo: 500'), 'conta'),
                'custo alto': (estraga(t, 'custo: 20000', 'custo: 2000000'), 'conta'),
                'prazo zero': (estraga(t, 'anos: 24', 'anos: 0'), 'conta'),
                'prazo 61': (estraga(t, 'anos: 24', 'anos: 61'), 'conta'),
                'prazo com texto': (estraga(t, 'anos: 24', 'anos: vinte'), 'conta'),
            },
            'acao': {
                'nenhum': (t.replace(acao, ''), 'acao'),
                'dois': (estraga(t, acao, acao + '\n\n' + acao), 'acao'),
                'antes da conta': (estraga(t.replace(acao, ''), '## De onde vem a meta em dólar?\n\n', '## De onde vem a meta em dólar?\n\n' + acao + '\n\n'), 'acao'),
                'sem frase': (estraga(t, 'frase: Troque Portugal', 'texto: Troque Portugal'), 'acao'),
            },
            'tabela': {
                'quatro colunas': (estraga(t, 'colunas: [Prazo, Por mês em dólar]', 'colunas: [Prazo, Por mês em dólar, A, B]'), 'tabela'),
                'linhas desiguais': (estraga(t, '  - [10 anos, US$ 7.645]', '  - [10 anos]'), 'tabela'),
                'sem legenda': (t.replace('legenda: Quanto guardar por mês para chegar a US$ 1.121.486, partindo do zero\n', ''), 'tabela'),
                'sem fonte': (t.replace('fonte: Simulador do Projeto 2050, com 4% ao ano acima da inflação, em dólar\n', ''), 'tabela'),
            },
        }
        for bloco, d in casos.items():
            for nome, (texto, b) in d.items():
                with self.subTest(bloco + ': ' + nome):
                    self.assertRecusa(texto, 'o bloco %s está fora da regra da seção 7.2.' % b)

    def test_E7_rivool(self):
        msg = 'o link para a Rivool só entra pelo bloco rivool, que leva a frase de transparência.'
        riv = estraga(exemplo(), '```rivool', '```rivool\ntexto: Na Rivool, o Pix vira dólar digital, numa conta no seu nome, e todo custo aparece na tela.\n```\n\n```rivool')
        self.assertRecusa(riv, msg)
        with self.subTest('endereço solto no texto'):
            self.assertRecusa(com_frase('Veja [aqui](https://rivool.finance/abrir).'), msg)
        with self.subTest('endereço numa fonte'):
            self.assertRecusa(estraga(exemplo(), 'url: https://www.projeto2050.com/#simulador', 'url: https://rivool.finance/x'), msg)

    def test_E8_link_que_nao_leva_a_pagina_do_site(self):
        for nome, end in (('relativo', 'pagina.html'), ('artigo que não existe', '/blog/nao-existe/'), ('âncora que não existe', '/#nao-existe'),
                          ('âncora do artigo que não existe', '#nao-existe'), ('imagem que não existe', '/img/blog/x.jpg')):
            with self.subTest(nome):
                self.assertRecusa(com_frase('Veja [isto](%s).' % end), 'o link %s não leva a uma página do site.' % end)

    def test_E8_link_que_existe_passa(self):
        for end in ('/#conta', '/#faq', '/#sim', '/blog/' + SLUG + '/', '/blog/', '#por-onde-comecar', 'https://exemplo.com/x'):
            with self.subTest(end):
                self.assertSemRecusa(com_frase('Veja [isto](%s).' % end))

    def test_E9_capa_ausente(self):
        for suf in ('.jpg', '-640.jpg'):
            with self.subTest(suf):
                r = self.repo()
                (r.raiz / 'img' / 'blog' / (SLUG + suf)).unlink()
                res = r.gerar()
                self.assertIn('falta a capa img/blog/%s.jpg ou a de 640 px.' % SLUG, [m for _, m in res.recusas])
                self.assertFalse(r.existe('blog'))

    def test_T1_travessao_e_meia_risca(self):
        for nome, f in (('travessão', 'Isso — aquilo.'), ('meia-risca entre espaços', 'Isso – aquilo.')):
            with self.subTest(nome):
                self.assertRecusaComeca(com_frase(f), 'troque o travessão em "', '" por vírgula ou ponto.')
        with self.subTest('meia-risca de faixa passa'):
            self.assertSemRecusa(com_frase('De 10–20 anos.'))

    def test_T2_dois_pontos(self):
        self.assertRecusaComeca(com_frase('Atenção: isso.'), 'o texto tem dois-pontos em "', '". Quebre em duas frases ou troque por vírgula.')
        with self.subTest('no cabeçalho'):
            self.assertRecusaComeca(estraga(exemplo(), 'numero: US$ 2.349 por mês', 'numero: "Meta: US$ 2.349"'), 'o texto tem dois-pontos em "')
        with self.subTest('em endereço passa'):
            self.assertSemRecusa(com_frase('Veja [isto](https://exemplo.com/x).'))

    def test_T3_promessa(self):
        for f in ('garantia', 'garantido', 'garante', 'sem risco', 'risco zero', 'baixo risco', 'como renda fixa', 'liquidez imediata',
                  'saque imediato', 'regulada pela CVM', 'rende 12% ao ano', 'rende R$ 100', 'rendimento de 5%', 'Garantido'):
            with self.subTest(f):
                self.assertRecusaComeca(com_frase('Isso é %s.' % f), 'promessa não entra. Achei "')
        for f in ('o rendimento é variável', 'rende pouco', 'garantir'):
            with self.subTest('passa: ' + f):
                self.assertSemRecusa(com_frase('Isso é %s.' % f))

    def test_T4_para_sempre(self):
        for f in ('para sempre', 'perpétuo'):
            with self.subTest(f):
                self.assertRecusaComeca(com_frase('Dura %s.' % f), 'a regra de retirada se descreve como a página inicial descreve. Achei "')

    def test_T5_numero_de_destinos(self):
        for f in ('66 países', '66 destinos'):
            with self.subTest(f):
                self.assertRecusaComeca(com_frase('São %s.' % f), 'o número de destinos sai da contagem do simulador. Achei "')

    def test_T6_tu(self):
        for f in ('tu', 'teu', 'tua', 'contigo'):
            with self.subTest(f):
                self.assertRecusaComeca(com_frase('O que é %s.' % f), 'o site fala "você". Achei "')
        for f in ('tudo', 'tutor', 'estuda'):
            with self.subTest('passa: ' + f):
                self.assertSemRecusa(com_frase('Isso é %s.' % f))

    def test_T7_primeira_pessoa(self):
        for f in ('eu', 'meu', 'minha', 'meus', 'minhas', 'comigo'):
            with self.subTest(f):
                self.assertRecusaComeca(com_frase('Para %s é assim.' % f), 'a posição do Tiago se escreve em terceira pessoa. Achei "')
        with self.subTest('"eu" não casa com "europeu"'):
            self.assertSemRecusa(com_frase('O europeu faz assim.'))
        with self.subTest('passa em título de seção, pergunta e citação'):
            t = estraga(exemplo(), '## Por onde começar?\n\n', '## Quanto do meu patrimônio ter em dólar?\n\n> Eu acho que sim.\n>\n> [Fonte](https://exemplo.com/f)\n\n')
            t = estraga(t, 'pergunta: Quanto do patrimônio ter em dólar?', 'pergunta: Quanto do meu patrimônio ter em dólar?')
            self.assertSemRecusa(t)

    def test_vocabulario_de_produto_nao_e_recusado(self):
        """Custo, IOF e vocabulário técnico não têm recusa (itens B e C)."""
        self.assertSemRecusa(com_frase('Na Rivool a compra fica sem IOF e sai mais barato. Stablecoin é um ativo digital. A tokenização leva o ativo à blockchain.'))


# ------------------------------------------------------------------------------------------------------------
# 15.1, os doze testes numerados
# ------------------------------------------------------------------------------------------------------------
class Quinze(Base):
    def gerado(self, rel='blog/%s/index.html' % SLUG, **kw):
        r = self.repo(**kw)
        res = r.gerar()
        self.assertEqual(res.recusas, [], res.recusas)
        return r, r.le(rel)

    def test_15_1_01_exemplo_gera_com_os_blocos_na_ordem_da_secao_4(self):
        r, h = self.gerado()
        marcas = ['class="pular"', '<header class="topo"', 'class="trilha"', '<h1>', 'class="autor-l"', 'class="resposta"', 'class="capa"',
                  'class="sumario"', '<h2 id="quanto-comprar-de-dolar-por-mes">', 'class="conta-bloco"', 'class="acao-bloco"',
                  'class="tb" role="region" tabindex="0" aria-label="Tabela, ', 'class="rivool"', 'class="faixa"', '<h2 id="perguntas-frequentes">',
                  'class="fontes"', 'Como este texto foi feito.', 'As contas deste texto são simulações', 'class="autor-b"', '<footer class="rodape"']
        pos = []
        for m in marcas:
            self.assertIn(m, h, m)
            pos.append(h.index(m))
        self.assertEqual(pos, sorted(pos), 'os blocos fora da ordem da seção 4: %s' % list(zip(marcas, pos)))
        self.assertEqual(h.count('<h1'), 1)
        self.assertNotIn('class="rel"', h, 'um só artigo não tem "Continue lendo"')

    def test_15_1_01b_capa_de_640_no_celular_sem_prioridade(self):
        _, h = self.gerado()
        capa = re.search(r'<figure class="capa">.*?</figure>', h).group(0)
        self.assertIn('<picture><source media="(max-width:640px)" srcset="/img/blog/%s-640.jpg"><img src="/img/blog/%s.jpg"' % (SLUG, SLUG), capa)
        self.assertIn('decoding="async"', capa)
        self.assertNotIn('fetchpriority', capa)
        self.assertIn('<meta property="og:image" content="https://www.projeto2050.com/img/blog/%s.jpg">' % SLUG, h)
        self.assertIn('"url":"https://www.projeto2050.com/img/blog/%s.jpg"' % SLUG, h.replace('": ', '":'))

    def test_15_1_02_bloco_de_conta_do_exemplo(self):
        """Os esperados são constantes, iguais às do conta_simulador.py (PRT, R$ 20.000, 24 anos); arredondamento meio para cima."""
        _, h = self.gerado()
        b = div(h, 'conta-bloco')
        for esperado in ('US$ 4.486', 'US$ 3.704', 'US$ 2.349', 'R$ 12.680', 'cerca de US$ 1,12 milhão'):
            self.assertIn(esperado, b, esperado)
        self.assertIn('R$ 20.000 ÷ 2,49 × 0,5585 = US$ 4.486 por mês', b)
        self.assertIn('US$ 4.486 ÷ 0,4% ao mês = cerca de US$ 1,12 milhão', b)
        self.assertIn('cerca de US$ 1,12 milhão em 24 anos = US$ 2.349 por mês', b)
        self.assertRegex(b, r'<span class="rot">Quanto guardar por mês</span><span class="val">US\$ 2\.349 por mês</span><span class="brl">R\$ 12\.680 no câmbio de referência</span>')
        self.assertIn('data-premissas="5.4|2.49|0.04|0.004|0.5585"', b)
        self.assertIn('Pelo câmbio de referência do simulador, R$ 5,40, seriam US$ 3.704.', b)
        self.assertIn('R$ 20.000 por mês no Brasil compram em Portugal o mesmo que US$ 4.486 por mês.', b)
        self.assertIn('4% ao ano acima da inflação, em dólar, e retirada de 0,4% ao mês.', b)

    def test_15_1_02b_outros_casos_da_primeira_leva(self):
        """Os números da seção 12, refeitos com a conta_simulador.py: valor no resultado, e o milhão no singular e no plural."""
        casos = [  # destino, custo, anos, texto esperado no bloco
            ('PRY', 20000, None, ('US$ 2.782 por mês', 'US$ 695.582', 'Patrimônio que paga essa vida', 'cerca de US$ 696 mil', 'no Paraguai')),
            ('ESP', 20000, None, ('US$ 4.887 por mês', 'US$ 1.221.687', 'cerca de US$ 1,22 milhão', 'na Espanha')),
            ('USA', 20000, 20, ('US$ 8.032 por mês', 'US$ 5.519 por mês', 'cerca de US$ 2,01 milhões', 'nos Estados Unidos')),
            ('CAN', 20000, None, ('US$ 6.749 por mês', 'US$ 1.687.149', 'no Canadá')),
        ]
        for dest, custo, anos, esp in casos:
            with self.subTest(dest):
                t = estraga(exemplo(), 'destino: PRT', 'destino: ' + dest)
                if anos is None:
                    t = estraga(t, 'anos: 24\n', '')
                else:
                    t = estraga(t, 'anos: 24', 'anos: %d' % anos)
                r = self.assertSemRecusa(t)
                b = div(r.le('blog/%s/index.html' % SLUG), 'conta-bloco')
                for e in esp:
                    self.assertIn(e, b, e)
                if anos is None:
                    self.assertNotIn('Quanto guardar por mês', b)
                    self.assertEqual(b.count('<article class="passo">'), 2)

    def test_15_1_03_tokens_dos_dois_root(self):
        site = RAIZ / 'css' / 'site.css'
        dif = gerar_blog.comparar_tokens((RAIZ / 'index.html').read_text(encoding='utf-8'), site.read_text(encoding='utf-8'))
        self.assertEqual(dif, [], 'tokens que divergem entre o index.html e o css/site.css:\n' + '\n'.join(dif))

    def test_15_1_03d_o_corte_do_menu_e_o_mesmo_nos_dois(self):
        """O menu aparece na mesma largura na página inicial e no blog (a medida de 7 itens vem da página inicial)."""
        corte = r'@media \(min-width:(\d+)px\)\{ \.menu\{display:flex'
        idx = re.search(corte, (RAIZ / 'index.html').read_text(encoding='utf-8'))
        css = re.search(corte, (RAIZ / 'css' / 'site.css').read_text(encoding='utf-8'))
        self.assertTrue(idx and css, 'não achei o @media do .menu')
        self.assertEqual(css.group(1), idx.group(1), 'o corte do menu difere entre o css/site.css e o index.html')

    def test_15_1_03b_o_teste_dos_tokens_enxerga_a_diferenca(self):
        idx = (RAIZ / 'index.html').read_text(encoding='utf-8')
        css = (RAIZ / 'css' / 'site.css').read_text(encoding='utf-8')
        dif = gerar_blog.comparar_tokens(idx.replace('--azul:#2716E9;', '--azul:#2716EA;'), css)
        self.assertEqual(len(dif), 1)
        self.assertIn('--azul', dif[0]); self.assertIn('#2716EA', dif[0]); self.assertIn('index.html', dif[0])
        dif = gerar_blog.comparar_tokens(idx, css.replace('--topo:64px', '--topo:60px'))
        self.assertTrue(any('--topo' in d and 'site.css' in d for d in dif), dif)
        dif = gerar_blog.comparar_tokens(idx, css.replace('--r-s:3px;', ''))
        self.assertTrue(any('--r-s' in d and 'falta' in d for d in dif), dif)

    def test_15_1_03c_blog_css_so_acrescenta_dois_tokens(self):
        blog = (RAIZ / 'css' / 'blog.css').read_text(encoding='utf-8')
        toks = gerar_blog.tokens_de(blog)
        self.assertEqual(sorted(toks.get('', {})), ['--t-h1', '--t-h2'])
        self.assertEqual(toks.get('(min-width:760px)', {}), {})

    def test_15_1_04_duas_geracoes_dao_os_mesmos_bytes(self):
        r = self.repo()
        for n in range(3):
            s, t = fake(n)
            r.artigo(s, t)
        idx0 = sha(r.raiz / 'index.html')
        self.assertEqual(r.gerar().recusas, [])
        def arvore():
            return {str(p.relative_to(r.raiz)): sha(p) for p in sorted(r.raiz.rglob('*')) if p.is_file() and ('blog' in p.parts[len(r.raiz.parts):] or p.name in ('sitemap.xml', 'llms.txt'))}
        a = arvore()
        self.assertGreater(len(a), 5)
        self.assertEqual(r.gerar().recusas, [])
        self.assertEqual(arvore(), a)
        self.assertEqual(sha(r.raiz / 'index.html'), idx0, 'o gerador não pode escrever no index.html')
        for rel in ('robots.txt', '404.html'):
            self.assertFalse(r.existe(rel), 'o gerador não escreve ' + rel)

    def test_15_1_04b_o_gerador_so_escreve_em_blog_no_sitemap_e_no_llms(self):
        r = self.repo()
        antes = {str(p.relative_to(r.raiz)): sha(p) for p in r.raiz.rglob('*') if p.is_file()}
        self.assertEqual(r.gerar().recusas, [])
        depois = {str(p.relative_to(r.raiz)): sha(p) for p in r.raiz.rglob('*') if p.is_file()}
        mudou = {k for k in depois if k not in antes or antes[k] != depois[k]}
        self.assertTrue(all(k.replace('\\', '/').startswith('blog/') or k in ('sitemap.xml', 'llms.txt') for k in mudou), mudou)
        self.assertEqual({k for k in antes if k not in depois}, set())

    def test_15_1_04c_llms_txt_leva_os_enderecos_do_mapa_do_site(self):
        r = self.repo(artigos=False)
        for pasta in ('_artigos', '_paginas', 'img/blog'):
            shutil.copytree(RAIZ / pasta, r.raiz / pasta, dirs_exist_ok=True)
        self.assertEqual(r.gerar().recusas, [])
        dados = (r.raiz / 'llms.txt').read_bytes()
        txt = dados.decode('utf-8')
        sitemap = SITE + '/sitemap.xml'
        self.assertIn(sitemap, txt)
        self.assertEqual(set(re.findall(r'https?://[^\s)]+', txt)) - {sitemap}, set(re.findall(r'<loc>([^<]*)</loc>', r.le('sitemap.xml'))))
        for f in (RAIZ / '_artigos').glob('*.md'):
            titulo = re.search(r'(?m)^titulo: (.+)$', f.read_text(encoding='utf-8')).group(1).strip()
            self.assertIn('- [%s](%s/blog/%s/): ' % (titulo, SITE, f.stem), txt)
        paginas = [s for s in re.findall(r'\]\(%s/([a-z0-9-]+)/\)' % re.escape(SITE), txt) if (RAIZ / '_paginas' / (s + '.md')).is_file()]
        self.assertEqual(paginas[0], 'consultoria-global')
        self.assertNotIn('\u2014', txt)
        self.assertEqual(r.gerar().recusas, [])
        self.assertEqual((r.raiz / 'llms.txt').read_bytes(), dados)

    def test_15_1_05_dados_estruturados(self):
        r = self.repo()
        for n in range(2):
            s, t = fake(n)
            r.artigo(s, t)
        self.assertEqual(r.gerar().recusas, [])
        for slug in (SLUG, 'artigo-numero-00', 'artigo-numero-01'):
            h = r.le('blog/%s/index.html' % slug)
            blocos = re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S)
            self.assertEqual(len(blocos), 1)
            d = json.loads(blocos[0])
            nos = {n['@type']: n for n in d['@graph']}
            art = nos['BlogPosting']
            for campo in ('headline', 'datePublished', 'dateModified', 'image', 'author'):
                self.assertIn(campo, art, campo)
            self.assertEqual(art['author']['@id'], SITE + '/#tiago')
            self.assertEqual(art['publisher']['@id'], SITE + '/#projeto2050')
            self.assertEqual(nos['Organization']['@id'], SITE + '/#rivool')
            self.assertEqual(art['image'], {'@type': 'ImageObject', 'url': '%s/img/blog/%s.jpg' % (SITE, slug), 'width': 1200, 'height': 675})
            self.assertEqual(art['@id'], '%s/blog/%s/#artigo' % (SITE, slug))
            # a trilha: três níveis antes do nono artigo
            self.assertEqual([i['name'] for i in nos['BreadcrumbList']['itemListElement']][:2], ['Início', 'Blog'])
            self.assertEqual(len(nos['BreadcrumbList']['itemListElement']), 3)
            # o FAQPage é igual ao visível
            visivel = re.findall(r'<details><summary>(.*?)</summary><p>(.*?)</p></details>', h.split('<h2 id="perguntas-frequentes">')[1], re.S)
            visivel = [(html.unescape(p), html.unescape(a)) for p, a in visivel]
            json_faq = [(q['name'], q['acceptedAnswer']['text']) for q in nos['FAQPage']['mainEntity']]
            self.assertEqual(visivel, json_faq)
            self.assertEqual(len(json_faq), 3)

    def test_15_1_05b_exemplo_bate_com_o_json_do_prd(self):
        """O JSON-LD do exemplo do PRD (8.6), campo a campo."""
        _, h = self.gerado()
        d = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', h, re.S).group(1))
        art = d['@graph'][0]
        self.assertEqual(art['headline'], 'Quanto comprar de dólar por mês para chegar à sua meta')
        self.assertEqual(art['description'], 'Quanto comprar de dólar por mês depende da meta e do prazo. Veja a conta do simulador do Projeto 2050 com o exemplo de Portugal.')
        self.assertEqual((art['datePublished'], art['dateModified'], art['inLanguage'], art['articleSection']), ('2026-11-29', '2026-11-29', 'pt-BR', 'Comprar dólar para investir'))
        p = art['author']
        self.assertEqual((p['name'], p['alternateName'], p['url'], p['jobTitle']), ('Tiago Piassum Theodoro', 'Tiago Piassum', SITE + '/#sobre', 'CEO da Rivool'))
        self.assertEqual(p['worksFor'], {'@id': SITE + '/#rivool'})
        self.assertIn('Tokenização', p['knowsAbout']); self.assertIn('Autocustódia', p['knowsAbout'])
        self.assertEqual(p['sameAs'][1], 'https://www.linkedin.com/in/tiagopiassum/')
        self.assertEqual(d['@graph'][1]['url'], 'https://rivool.finance/')
        self.assertTrue(d['@graph'][1]['description'].startswith('Plataforma de dólar e ativos digitais.'))
        self.assertEqual(d['@graph'][2]['itemListElement'][2], {'@type': 'ListItem', 'position': 3, 'name': art['headline']})

    def test_15_1_06_todo_link_para_o_simulador_tem_a_origem(self):
        r = self.repo()
        s, t = fake(1)
        r.artigo(s, t)
        self.assertEqual(r.gerar().recusas, [])
        for rel, utm in (('blog/%s/index.html' % SLUG, UTM_ART), ('blog/index.html', UTM_IDX)):
            h = r.le(rel)
            h_sem_fontes = re.sub(r'<nav class="menu".*?</nav>', '', re.sub(r'<div class="fontes">.*?</div>', '', h, flags=re.S), flags=re.S)
            hrefs = re.findall(r'<a [^>]*href="([^"]*)"', h_sem_fontes)
            sim = [x for x in hrefs if x.startswith('/?') or x.startswith('/#sim')]
            self.assertTrue(sim)
            self.assertEqual(set(sim), {utm.replace('&', '&amp;')}, rel)
        h = r.le('blog/%s/index.html' % SLUG)
        n_botoes = len(re.findall(r'class="btn[^"]*" href="%s"' % re.escape(UTM_ART.replace('&', '&amp;')), h))
        self.assertEqual(n_botoes, 3, 'o do cabeçalho e os dois "Faça a sua conta"')
        self.assertEqual(h.count('href="%s"' % UTM_ART.replace('&', '&amp;')), 4, 'mais o link do corpo')
        self.assertNotIn('href="/#sim"', h)
        self.assertEqual(h.count('Faça a sua conta'), 2)

    def test_15_1_07_rivool(self):
        r, h = self.gerado()
        url = 'https://rivool.finance/app/link-advisor/tiago-piassum'
        riv = div(h, 'rivool')
        self.assertIn('<a class="link" href="%s" target="_blank" rel="sponsored noopener">Conhecer a Rivool' % url, riv)
        self.assertTrue(riv.endswith('<p class="legal">%s</p></div>' % TRANSPARENCIA), riv)
        self.assertLess(riv.index('Conhecer a Rivool'), riv.index('Tiago Piassum é CEO da Rivool'), 'a frase vem logo depois do link')
        self.assertEqual(h.count('rivool.finance/app'), 1, 'o link da Rivool só entra pelo bloco')
        self.assertNotIn('empresa de tecnologia que oferece conta em dólar', h)
        self.assertEqual(h.count(TRANSPARENCIA), 1, 'com o bloco rivool a frase não se repete no bloco do autor')
        self.assertIn('Tiago Piassum é economista pela FURG e CEO da Rivool, plataforma de dólar e ativos digitais.', h)
        self.assertIn('Fundou a Marco Investimentos, assessoria que saiu do zero ao bilhão de custódia em três anos, e é autor do livro', h)

    def test_15_1_07b_conta_global_vazia(self):
        r = self.repo(index=lambda t: re.sub(r'CONTA_GLOBAL_URL: "[^"]*"', 'CONTA_GLOBAL_URL: ""', t))
        self.assertEqual(r.gerar().recusas, [])
        h = r.le('blog/%s/index.html' % SLUG)
        self.assertNotIn('rivool.finance/app', h)
        self.assertNotIn('Conhecer a Rivool', h)
        self.assertNotIn('link de indicação', h)
        self.assertIn(TRANSPARENCIA_CURTA, h)

    def test_15_1_07c_artigo_sem_bloco_rivool(self):
        t = re.sub(r'```rivool\n.*?\n```\n', '', exemplo(), flags=re.S)
        r = self.assertSemRecusa(t)
        h = r.le('blog/%s/index.html' % SLUG)
        self.assertNotIn('rivool.finance/app', h)
        autor = div(h, 'autor-b')
        self.assertTrue(autor.endswith('<p class="legal">%s</p></div></div>' % TRANSPARENCIA_CURTA), autor[-300:])
        self.assertNotIn('link de indicação', h)

    def test_15_1_08_todo_href_e_src_interno_existe(self):
        r = self.repo()
        for n in range(10):
            s, t = fake(n)
            r.artigo(s, t)
        for pasta in ('assinatura', 'consultoria-global', 'jovem-2050', 'dados', 'dolarizar-patrimonio'):  # o rodapé leva a elas; o que se confere aqui é que o endereço existe
            (r.raiz / pasta).mkdir()
            (r.raiz / pasta / 'index.html').write_text('<!doctype html>', encoding='utf-8')
        self.assertEqual(r.gerar().recusas, [])
        paginas = [p for p in (r.raiz / 'blog').rglob('index.html')]
        self.assertGreater(len(paginas), 12)
        ids = {}
        def ids_de(rel):
            if rel not in ids:
                ids[rel] = set(re.findall(r'\bid="([^"]+)"', r.le(rel)))
            return ids[rel]
        for p in paginas:
            rel_pagina = str(p.relative_to(r.raiz)).replace('\\', '/')
            h = p.read_text(encoding='utf-8')
            alvos = re.findall(r'\b(?:href|src)="([^"]*)"', h)
            for srcset in re.findall(r'\bsrcset="([^"]*)"', h):
                alvos += [x.split()[0] for x in srcset.split(',')]
            for a in alvos:
                a = a.replace('&amp;', '&')
                if a.startswith(('https://', 'http://', 'mailto:', 'data:')):
                    continue
                if a.startswith('#'):
                    self.assertIn(a[1:], ids_de(rel_pagina), '%s: %s' % (rel_pagina, a))
                    continue
                self.assertTrue(a.startswith('/'), '%s: href ou src relativo %r' % (rel_pagina, a))
                caminho, _, ancora = a.partition('#')
                caminho = caminho.partition('?')[0]
                destino = caminho.lstrip('/')
                if caminho.endswith('/') or caminho == '':
                    destino += 'index.html'
                self.assertTrue(r.existe(destino), '%s: %s não existe' % (rel_pagina, a))
                if ancora:
                    self.assertIn(ancora, ids_de(destino), '%s: âncora de %s' % (rel_pagina, a))

    def test_15_1_09_mapa_do_site(self):
        r = self.repo()
        for n in range(2):
            s, t = fake(n)
            r.artigo(s, t)
        mod = '2026-12-01'
        atual = re.search(r'"dateModified": "([^"]*)"', r.le('index.html')).group(1)
        r.index(lambda x: estraga(x, '"dateModified": "%s"' % atual, '"dateModified": "%s"' % mod))
        self.assertEqual(r.gerar().recusas, [])
        sm = r.le('sitemap.xml')
        locs = re.findall(r'<url>\s*<loc>([^<]*)</loc>\s*<lastmod>([^<]*)</lastmod>\s*</url>', sm)
        d = dict(locs)
        self.assertEqual(len(d), len(locs), 'cada endereço uma vez')
        self.assertEqual(d[SITE + '/'], mod, 'a página inicial leva o dateModified do index.html')
        self.assertEqual(d[SITE + '/blog/%s/' % SLUG], '2026-11-29')
        self.assertEqual(d[SITE + '/blog/artigo-numero-00/'], '2026-11-01')
        self.assertEqual(d[SITE + '/blog/artigo-numero-01/'], '2026-11-02')
        self.assertEqual(d[SITE + '/blog/'], '2026-11-29', 'o atualizado mais recente')
        self.assertFalse([l for l in d if '/pagina/' in l or '/categoria/' in l], 'sem paginação, sem categoria com menos de nove')
        self.assertEqual(d[SITE + '/privacidade/'], '2026-12-24', 'a política, que a página inicial já tem')
        self.assertEqual(len(d), 6)
        self.assertEqual(sm.count('<lastmod>'), 6)
        self.assertTrue(sm.startswith('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'))

    def test_15_1_09b_sitemap_com_categorias_e_politica(self):
        r = self.repo()
        for n in range(9):
            s, t = fake(n)
            r.artigo(s, t)
        (r.raiz / 'privacidade' / 'index.html').write_text('<p>Atualizada em 3 de novembro de 2026.</p>', encoding='utf-8')
        self.assertEqual(r.gerar().recusas, [])
        d = dict(re.findall(r'<loc>([^<]*)</loc>\s*<lastmod>([^<]*)</lastmod>', r.le('sitemap.xml')))
        self.assertEqual(d[SITE + '/privacidade/'], '2026-11-03')
        self.assertEqual(d[SITE + '/blog/categoria/dolarizacao/'], '2026-11-%02d' % (max(n for n in range(9) if CATEGORIAS[n % 5] == 'dolarizacao') + 1))
        self.assertEqual(sum('/blog/categoria/' in l for l in d), 5)

    def test_15_1_10_filtros_categorias_e_paginacao(self):
        for total, tem_filtros, paginas in ((8, False, 1), (9, True, 1), (10, True, 2)):
            with self.subTest(total=total):
                r = self.repo(artigos=False)
                for n in range(total):
                    s, t = fake(n)
                    r.artigo(s, t)
                self.assertEqual(r.gerar().recusas, [])
                h = r.le('blog/index.html')
                self.assertEqual('class="filtros"' in h, tem_filtros)
                self.assertEqual(r.existe('blog/categoria/dolarizacao/index.html'), tem_filtros)
                self.assertEqual(r.existe('blog/pagina/2/index.html'), paginas == 2)
                self.assertFalse(r.existe('blog/pagina/3/index.html'))
                self.assertEqual(h.count('<article class="cartao'), min(total, 9))
                self.assertEqual('aria-label="Paginação"' in h, paginas == 2)
                if paginas == 2:
                    self.assertEqual(r.le('blog/pagina/2/index.html').count('<article class="cartao'), 1)
                art = r.le('blog/artigo-numero-00/index.html')
                self.assertEqual('/blog/categoria/' in art, tem_filtros, 'a categoria vira link, e a trilha ganha o quarto nível, no nono artigo')
                if tem_filtros:
                    nomes = re.findall(r'"name": "([^"]*)"', re.search(r'"BreadcrumbList".*?\]', art, re.S).group(0))
                    self.assertEqual(len(nomes), 4)

    def test_15_1_10b_paginas_do_indice(self):
        r = self.repo(artigos=False)
        for n in range(20):
            s, t = fake(n, categoria='dolarizacao')
            r.artigo(s, t)
        self.assertEqual(r.gerar().recusas, [])
        self.assertEqual([r.existe('blog/pagina/%d/index.html' % i) for i in (2, 3, 4)], [True, True, False])
        p2 = r.le('blog/pagina/2/index.html')
        self.assertIn('<title>Blog sobre patrimônio em dólar, página 2 | Projeto 2050</title>', p2)
        self.assertIn('<link rel="canonical" href="%s/blog/pagina/2/">' % SITE, p2)
        self.assertIn('<title>Blog sobre patrimônio em dólar | Projeto 2050</title>', r.le('blog/index.html'))
        self.assertIn('aria-current="page"', re.search(r'<nav[^>]*aria-label="Paginação".*?</nav>', p2, re.S).group(0))
        self.assertNotIn('Anterior', re.search(r'<nav[^>]*aria-label="Paginação".*?</nav>', r.le('blog/index.html'), re.S).group(0))
        self.assertNotIn('Próxima', re.search(r'<nav[^>]*aria-label="Paginação".*?</nav>', r.le('blog/pagina/3/index.html'), re.S).group(0))
        # a ordem: mais novo primeiro por publicado
        titulos = re.findall(r'<h2><a href="/blog/([^/]*)/">', r.le('blog/index.html'))
        self.assertEqual(titulos[0], 'artigo-numero-19')
        self.assertEqual(titulos, ['artigo-numero-%02d' % n for n in range(19, 10, -1)])

    def test_15_1_11_menu_e_aviso_legal_do_index(self):
        r, h = self.gerado()
        idx = r.le('index.html')
        nav_idx = re.search(r'<nav class="menu"[^>]*>(.*?)</nav>', idx, re.S).group(1)
        itens_idx = re.findall(r'<a href="([^"]+)"[^>]*><span>([^<]*)</span>', nav_idx)
        nav = re.search(r'<nav class="menu" aria-label="Seções do site">(.*?)</nav>', h, re.S).group(1)
        itens = re.findall(r'<a href="([^"]+)"[^>]*><span>([^<]*)</span>', nav)
        esperados = [(('/' + a) if a.startswith('#') else a, t) for a, t in itens_idx]
        if not any(t == 'Blog' for _, t in esperados):
            esperados.append(('/blog/', 'Blog'))
        self.assertEqual(itens, esperados)
        self.assertEqual(len(re.findall(r'aria-current="page"', nav)), 1)
        self.assertRegex(nav, r'<a href="/blog/" aria-current="page"><span>Blog</span><sup>\d\d</sup></a>')
        legal_idx = re.search(r'<footer class="rodape".*?<p class="legal">(.*?)</p>', idx, re.S).group(1)
        legal = re.search(r'<footer class="rodape".*?<p class="legal">(.*?)</p>', h, re.S).group(1)
        self.assertEqual(legal, legal_idx)
        # o mesmo vale para as outras páginas do blog
        self.assertIn('aria-label="Seções do site"', r.le('blog/index.html'))

    def test_15_1_11b_menu_com_blog_ja_na_pagina_inicial(self):
        """A página inicial tem o item "Blog" (o sétimo): o blog usa o dela e não acrescenta outro. Sem ele, o gerador acrescenta."""
        for mutar in (lambda t: t, lambda t: re.sub(r'\s*<a href="/blog/"><span>Blog</span><sup>07</sup></a>', '', t, count=1)):
            r = self.repo(index=mutar)
            self.assertEqual(r.gerar().recusas, [])
            nav = re.search(r'<nav class="menu" aria-label="Seções do site">(.*?)</nav>', r.le('blog/%s/index.html' % SLUG), re.S).group(1)
            self.assertEqual(nav.count('Blog'), 1)
            self.assertIn('<a href="/blog/" aria-current="page"><span>Blog</span><sup>07</sup></a>', nav)

    def test_corpo_subtitulo_lista_citacao_e_imagem(self):
        r = self.repo(artigos=False)
        extra = ('### Um subtítulo\n\n- primeiro item\n- segundo item com [link](/#faq)\n\nUm parágrafo entre as listas.\n\n1. um\n2. dois\n\n> Uma citação curta.\n>\n'
                 '> [Fonte da citação](https://exemplo.com/f)\n\n![Texto alternativo da imagem](/img/blog/%s/figura.jpg)\n\n' % SLUG)
        r.artigo(SLUG, estraga(exemplo(), '## Por onde começar?\n\n', '## Por onde começar?\n\n' + extra))
        (r.raiz / 'img' / 'blog' / SLUG).mkdir()
        Image.new('RGB', (1360, 700), 'white').save(r.raiz / 'img' / 'blog' / SLUG / 'figura.jpg')
        self.assertEqual(r.gerar().recusas, [])
        h = r.le('blog/%s/index.html' % SLUG)
        for trecho in ('<h3>Um subtítulo</h3>', '<ul>\n<li>primeiro item</li>', '<ol>\n<li>um</li>',
                       '<blockquote><p>Uma citação curta.</p><p class="legal"><a href="https://exemplo.com/f">Fonte da citação</a></p></blockquote>',
                       '<figure class="corpo-img"><img src="/img/blog/%s/figura.jpg" alt="Texto alternativo da imagem" width="1360" height="700" loading="lazy"></figure>' % SLUG,
                       '<a href="/#faq">link</a>'):
            self.assertIn(trecho, h, trecho)

    def test_artigo_atualizado(self):
        t = estraga(exemplo(), 'atualizado: 2026-11-29\n', 'atualizado: 2026-12-15\nmudanca: Os números passaram a usar o câmbio de referência novo do simulador.\n')
        r = self.assertSemRecusa(t)
        h = r.le('blog/%s/index.html' % SLUG)
        self.assertIn('<span>Atualizado em <time datetime="2026-12-15">15 dez 2026</time></span>', h)
        self.assertIn('Atualizado em 15 dez 2026. Os números passaram a usar o câmbio de referência novo do simulador.', h)
        self.assertIn('"dateModified": "2026-12-15"', h)
        self.assertIn('<meta property="article:modified_time" content="2026-12-15">', h)
        self.assertIn('<loc>%s/blog/%s/</loc>\n    <lastmod>2026-12-15</lastmod>' % (SITE, SLUG), r.le('sitemap.xml'))
        self.assertNotIn('Atualizado em', exemplo_html(self))

    def test_livro_e_politica_do_config(self):
        r = self.repo(index=lambda t: re.sub(r'LIVRO_URL: "[^"]*"', 'LIVRO_URL: "https://livro.exemplo/x"', t))
        self.assertEqual(r.gerar().recusas, [])
        h = r.le('blog/%s/index.html' % SLUG)
        self.assertIn('<a href="https://livro.exemplo/x" target="_blank" rel="noopener">Declare Independência</a>', h)
        self.assertIn('<a href="/#sobre">Sobre</a>\n        <a href="/privacidade/">Política de privacidade</a>', h)
        self.assertNotIn('target="_blank">Política', h, 'a política abre na mesma aba')
        r = self.repo(index=lambda t: re.sub(r'LIVRO_URL: "[^"]*"', 'LIVRO_URL: ""', t).replace('POLITICA_URL: "/privacidade/"', 'POLITICA_URL: ""'))
        self.assertEqual(r.gerar().recusas, [])
        h0 = r.le('blog/%s/index.html' % SLUG)
        self.assertNotIn('livro.exemplo', h0)
        self.assertIn('autor do livro Declare Independência.', h0)
        self.assertNotIn('Política de privacidade', h0)

    def test_15_1_12_zero_artigos_nao_ha_blog(self):
        r = self.repo(artigos=False)
        (r.raiz / 'blog').mkdir()
        (r.raiz / 'blog' / 'velho.html').write_text('x', encoding='utf-8')
        res = r.gerar()
        self.assertEqual(res.recusas, [])
        self.assertFalse(r.existe('blog'))
        self.assertEqual(re.findall(r'<loc>([^<]*)</loc>', r.le('sitemap.xml')), [SITE + '/', SITE + '/privacidade/'])

    def test_15_1_12b_o_link_blog_exige_o_blog(self):
        """No repositório de verdade: se o index.html tiver o link "Blog", o blog/index.html tem de existir."""
        idx = (RAIZ / 'index.html').read_text(encoding='utf-8')
        if re.search(r'<a[^>]*href="/blog/"', idx):
            self.assertTrue((RAIZ / 'blog' / 'index.html').exists(), 'o index.html tem o link "Blog" e não há blog/index.html')

    def test_15_1_13_o_repositorio_esta_gerado(self):
        """O que está commitado é o que o gerador produz agora (o merge sem rodar o gerador publicaria HTML velho)."""
        r = Repo(self, artigos=False)
        for pasta in ('_artigos', 'img/blog'):
            if (RAIZ / pasta).is_dir():   # com zero artigos a pasta pode nem existir
                shutil.rmtree(r.raiz / pasta)
                shutil.copytree(RAIZ / pasta, r.raiz / pasta)
        shutil.copy(RAIZ / 'sitemap.xml', r.raiz / 'sitemap.xml')
        if (RAIZ / 'blog').exists():
            shutil.copytree(RAIZ / 'blog', r.raiz / 'blog')
        paginas = sorted(p.stem for p in (RAIZ / '_paginas').glob('*.md')) if (RAIZ / '_paginas').is_dir() else []   # com zero páginas a pasta pode nem existir
        if paginas:
            shutil.copytree(RAIZ / '_paginas', r.raiz / '_paginas')
        for slug in paginas:
            if (RAIZ / slug).is_dir():
                shutil.copytree(RAIZ / slug, r.raiz / slug)
        self.assertEqual(r.gerar().recusas, [])
        for slug in paginas:   # a pasta de cada página existe no repositório e é a que o gerador faz agora
            self.assertTrue((RAIZ / slug / 'index.html').is_file(), 'falta a página gerada /%s/' % slug)
            self.assertEqual(sha(r.raiz / slug / 'index.html'), sha(RAIZ / slug / 'index.html'), 'desatualizado: %s/index.html' % slug)
        feitos = {p.relative_to(r.raiz).as_posix() for p in (r.raiz / 'blog').rglob('*') if p.is_file()}
        existentes = {p.relative_to(RAIZ).as_posix() for p in (RAIZ / 'blog').rglob('*') if p.is_file()} if (RAIZ / 'blog').exists() else set()
        self.assertEqual(feitos, existentes)
        for rel in sorted(feitos):
            self.assertEqual(sha(r.raiz / rel), sha(RAIZ / rel), 'desatualizado: %s' % rel)
        for rel in ('sitemap.xml', 'llms.txt'):
            self.assertEqual(sha(r.raiz / rel), sha(RAIZ / rel), '%s desatualizado' % rel)


# ------------------------------------------------------------------------------------------------------------
# as correções da revisão: cada uma com o caso que falhava
# ------------------------------------------------------------------------------------------------------------
class Correcoes(Base):
    E8 = 'o link %s não leva a uma página do site.'
    E6 = 'o bloco %s está fora da regra da seção 7.2.'
    E1 = 'falta o campo %s, ou a data %s não está em AAAA-MM-DD.'

    def gerado(self, texto=None, **kw):
        r = self.repo(artigos=False, **kw)
        r.artigo(SLUG, texto or exemplo())
        res = r.gerar()
        self.assertEqual(res.recusas, [], res.recusas)
        return r, r.le('blog/%s/index.html' % SLUG)

    def recusa_do_index(self, mutar, trecho):
        r = self.repo(index=mutar)
        res = r.gerar()
        self.assertEqual([a for a, _ in res.recusas], ['index.html'], res.recusas)
        self.assertIn(trecho, res.recusas[0][1])
        self.assertFalse(r.existe('blog'))

    # --- publicam dado errado ou quebram a página
    def test_json_ld_escapa_todo_menor(self):
        t = estraga(exemplo(), 'pergunta: Quanto do patrimônio ter em dólar?', 'pergunta: "Quanto do patrimônio ter em dólar? <!--<script>"')
        _, h = self.gerado(t)
        bloco = re.search(r'<script type="application/ld\+json">(.*?)</script>', h, re.S).group(1)
        self.assertNotIn('<', bloco)
        self.assertIn('Quanto do patrimônio ter em dólar? <!--<script>', json.dumps(json.loads(bloco), ensure_ascii=False))
        self.assertIn('<h1>', h)

    def test_tabela_e_numero_chegam_como_texto(self):
        t = estraga(exemplo(), '  - [10 anos, US$ 7.645]', '  - [10.000, 1.500]\n  - [No, yes]\n  - [1.10, 0.50]')
        t = estraga(t, 'numero: US$ 2.349 por mês', 'numero: 1.500')
        _, h = self.gerado(t)
        for esperado in ('<td>10.000</td><td>1.500</td>', '<td>No</td><td>yes</td>', '<td>1.10</td><td>0.50</td>', '<span class="numero">1.500</span>'):
            self.assertIn(esperado, h)

    def test_na_tabela_a_moeda_nao_se_separa_do_numero(self):
        _, h = self.gerado(exemplo())
        self.assertIn('<td>US$&nbsp;7.645</td>', h)
        self.assertNotIn('<td>US$ 7.645</td>', h)

    def test_corpo_que_termina_no_bloco_de_acao_nao_repete_a_faixa(self):
        t = exemplo()
        acao = re.search(r'```acao\n.*?\n```\n', t, re.S).group(0)
        _, h = self.gerado(t.replace(acao, '').rstrip('\n') + '\n\n' + acao)
        self.assertEqual(h.count('<p class="ac-t">Faça a sua conta</p>'), 1)
        self.assertNotIn('class="faixa"', h)
        self.assertIn('class="faixa"', self.gerado()[1])

    def test_config_que_nao_e_numero_simples_recusa(self):
        for nome, antigo, novo in (('notação científica', 'RETIRADA_MES: 0.004,', 'RETIRADA_MES: 4e-3,'),
                                   ('expressão', 'RETIRADA_MES: 0.004,', 'RETIRADA_MES: 0.4 / 100,'),
                                   ('câmbio com conta', 'CAMBIO: 5.40,', 'CAMBIO: 5.40 * 1.02,'),
                                   ('retorno com conta', 'RETORNO_REAL_ANO: 0.04,', 'RETORNO_REAL_ANO: 4 / 100,')):
            with self.subTest(nome):
                self.recusa_do_index(lambda x: estraga(x, antigo, novo), 'CONFIG.' + antigo.split(':')[0])

    def test_config_de_texto_aceita_aspas_simples_e_recusa_o_que_nao_le(self):
        _, h = self.gerado(index=lambda x: re.sub(r'LIVRO_URL: "[^"]*"', "LIVRO_URL: 'https://livro.exemplo/x'", x.replace('CONTA_GLOBAL_URL: "https://rivool.finance/app/link-advisor/tiago-piassum"',
                                                      "CONTA_GLOBAL_URL: 'https://rivool.finance/app/link-advisor/tiago-piassum'")))
        self.assertIn('href="https://rivool.finance/app/link-advisor/tiago-piassum" target="_blank" rel="sponsored noopener">Conhecer a Rivool', h)
        self.assertIn('<a href="https://livro.exemplo/x" target="_blank" rel="noopener">Declare Independência</a>', h)
        self.recusa_do_index(lambda x: re.sub(r'LIVRO_URL: "[^"]*"', 'LIVRO_URL: URL_DO_LIVRO', x), 'CONFIG.LIVRO_URL')

    def test_pais_que_o_regex_nao_le_recusa(self):
        self.recusa_do_index(lambda x: estraga(x, 'ZAF:["África do Sul","na",0.4055,"africa"]', 'ZAF:["África do Sul","na",0.4055,"africa-sul"]'), 'PAISES')

    def test_cambio_com_tres_casas_aparece_inteiro(self):
        _, h = self.gerado(index=lambda x: estraga(x, 'CAMBIO: 5.40,', 'CAMBIO: 5.405,'))
        self.assertIn('Pelo câmbio de referência do simulador, R$ 5,405, seriam', h)
        self.assertIn('câmbio de referência de R$ 5,405 (premissa fixa', h)
        _, h = self.gerado(index=lambda x: estraga(x, 'RETIRADA_MES: 0.004,', 'RETIRADA_MES: 0.00375,'))
        self.assertIn('retirada de 0,375% ao mês', h)

    def test_patrimonio_perto_do_milhao(self):
        for x in (999500, 999524, 999999.9, 1e6, 1004999):
            with self.subTest(x):
                self.assertEqual(gerar_blog.patrimonio_texto(x), 'cerca de US$ 1,00 milhão')
        self.assertEqual(gerar_blog.patrimonio_texto(999499), 'cerca de US$ 999 mil')
        t = estraga(estraga(exemplo(), 'custo: 20000', 'custo: 17825'), 'anos: 24\n', '')
        _, h = self.gerado(t)
        self.assertIn('US$ 3.998 ÷ 0,4% ao mês = cerca de US$ 1,00 milhão', h)

    def test_ano_do_rodape_e_o_corrente(self):
        _, h = self.gerado()
        self.assertIn('© <span id="ano">2026</span> Tiago Piassum', h)
        self.assertIn('document.getElementById("ano").textContent=new Date().getFullYear()', h)

    def test_links_das_colunas_do_rodape_batem_com_os_da_pagina_inicial(self):
        r, h = self.gerado()
        fim = lambda s: re.findall(r'<a href="([^"#]*)"', re.search(r'<div class="rodape-cols">(.*?)</div>', s, re.S).group(1))
        self.assertEqual(fim(h), fim(r.le('index.html')))
        self.assertEqual(fim(h)[:6], ['/assinatura/', '/consultoria-global/', '/jovem-2050/', '/blog/', '/dados/', '/dolarizar-patrimonio/'])
        self.assertEqual(re.findall(r'<a href="(/#[a-z]+)"', re.search(r'<div class="rodape-cols">(.*?)</div>', h, re.S).group(1)), ['/#faq', '/#sobre'])   # o simulador não entra: todo link para ele leva a origem da página (15.1.06)
        rotulos = re.findall(r'<a href="(/assinatura/|/consultoria-global/|/jovem-2050/)">([^<]*)</a>', re.search(r'<div class="rodape-cols">(.*?)</div>', h, re.S).group(1))
        self.assertEqual(rotulos, [('/assinatura/', 'Assinatura'), ('/consultoria-global/', 'Consultoria Global'), ('/jovem-2050/', 'Jovem 2050')])

    def test_link_da_newsletter_mantem_o_aria_hidden_da_seta(self):
        _, h = self.gerado(index=lambda x: estraga(x, 'NEWSLETTER_URL: "",', 'NEWSLETTER_URL: "https://news.exemplo/x",'))
        self.assertNotIn('aria-=', h)
        a = re.search(r'<a href="https://news\.exemplo/x"[^>]*>.*?</a>', h, re.S).group(0)
        self.assertIn('aria-hidden="true"', a)
        self.assertNotRegex(a, r'\shidden[\s>]')

    # --- aceitam o que devia recusar
    def test_fonte_so_com_https(self):
        for url in ('javascript:alert(1)', 'http://exemplo.com/x'):
            with self.subTest(url):
                self.assertRecusa(estraga(exemplo(), 'url: https://data.worldbank.org/indicator/PA.NUS.PPPC.RF', 'url: ' + url), self.E8 % url)
                self.assertRecusa(estraga(exemplo(), 'fonte_url: https://www.projeto2050.com/#simulador', 'fonte_url: ' + url), self.E6 % 'tabela')

    def test_E8_ve_o_que_o_markdown_ve(self):
        for nome, md, end in (('espaço e javascript', '[aqui]( javascript:alert(1) )', 'javascript:alert(1)'),
                              ('espaço e página que não existe', '[aqui]( /blog/nao-existe/ )', '/blog/nao-existe/'),
                              ('colchete aninhado', '[aqui [x]](/blog/nao-existe/)', '/blog/nao-existe/'),
                              ('pasta com sublinhado', '[aqui](/_artigos/%s.md)' % SLUG, '/_artigos/%s.md' % SLUG),
                              ('arquivo do gerador', '[aqui](/_modelos/artigo.html)', '/_modelos/artigo.html')):
            with self.subTest(nome):
                self.assertRecusaComeca(com_frase('Veja %s agora.' % md), self.E8 % end)

    def test_E8_imagem_externa_ou_fora_de_img_blog_recusa_sem_traceback(self):
        for md, end in (('![x](https://example.com/a.jpg)', 'https://example.com/a.jpg'), ('![x]( /img/nao-existe.jpg )', '/img/nao-existe.jpg'),
                        ('![x](/img/../index.html)', '/img/../index.html'), ('![x](/img/blog/nao-existe.jpg)', '/img/blog/nao-existe.jpg')):
            with self.subTest(md):
                self.assertRecusaComeca(com_frase('\n\n' + md + '\n\nDepois.'), self.E8 % end)

    def test_link_absoluto_para_o_simulador_ganha_a_origem(self):
        _, h = self.gerado(com_frase('Veja [o simulador](https://www.projeto2050.com/#sim).'))
        self.assertNotIn('href="https://www.projeto2050.com/#sim"', h)
        self.assertEqual(h.count('href="%s"' % UTM_ART.replace('&', '&amp;')), 5)

    def test_T1_a_T7_olham_o_texto_com_espaco_normalizado(self):
        casos = (('sem\nrisco', 'promessa não entra. Achei "sem risco".'), ('sem risco', 'promessa não entra. Achei "sem risco".'),
                 ('sem  risco', 'promessa não entra. Achei "sem risco".'), ('rende\n12%', 'promessa não entra. Achei "rende 12%".'),
                 ('para  sempre', 'a regra de retirada se descreve como a página inicial descreve. Achei "para sempre".'),
                 ('66\ndestinos', 'o número de destinos sai da contagem do simulador. Achei "66 destinos".'))
        for frase, msg in casos:
            with self.subTest(frase):
                self.assertRecusa(com_frase('Isso é %s agora.' % frase), msg)
        with self.subTest('no cabeçalho'):
            self.assertRecusaComeca(estraga(exemplo(), 'numero: US$ 2.349 por mês', 'numero: "garantido  sempre"'), 'promessa não entra. Achei "')

    def test_E7_sem_diferenca_de_maiuscula(self):
        self.assertRecusa(com_frase('Veja [Rivool](https://Rivool.Finance/app) agora.'),
                          'o link para a Rivool só entra pelo bloco rivool, que leva a frase de transparência.')

    def test_tipo_revisao_e_datas_so_nos_valores_do_prd(self):
        for campo, antigo, novo in (('tipo', 'tipo: pergunta', 'tipo: banana'), ('revisao', 'revisao: trimestral', 'revisao: Trimestral'),
                                    ('revisao', 'revisao: trimestral', 'revisao: mensal'), ('tipo', 'tipo: pergunta', 'tipo: Guia')):
            with self.subTest(novo):
                self.assertRecusa(estraga(exemplo(), antigo, novo), self.E1 % (campo, campo))
        with self.subTest('atualizado antes de publicado'):
            self.assertRecusa(estraga(exemplo(), 'atualizado: 2026-11-29', 'atualizado: 2026-11-01'), self.E1 % ('atualizado', 'atualizado'))
        with self.subTest('os valores do PRD passam'):
            self.assertSemRecusa(estraga(exemplo(), 'tipo: pergunta', 'tipo: guia'))
            self.assertSemRecusa(estraga(exemplo(), 'revisao: trimestral', 'revisao: anual'))

    # --- cabeçalho que não lê, BOM e tracebacks
    def test_arquivo_com_bom_e_lido(self):
        r = self.repo(artigos=False)
        r.artigo(SLUG, exemplo())
        (r.raiz / '_artigos' / (SLUG + '.md')).write_bytes(b'\xef\xbb\xbf' + exemplo().encode('utf-8'))
        self.assertEqual(r.gerar().recusas, [])

    def test_yaml_que_nao_le_gera_uma_recusa_so(self):
        for nome, t in (('colchete aberto', estraga(exemplo(), 'titulo: Quanto', 'titulo: [Quanto')), ('sem a linha ---', exemplo().replace('---\n', '', 1))):
            with self.subTest(nome):
                ms, _ = self.recusas(t)
                self.assertEqual(len(ms), 1, ms)
                self.assertTrue(ms[0].startswith('o cabeçalho YAML não abre'), ms)

    def test_menu_e_rodape_estragados_viram_recusa_do_index(self):
        for nome, mutar, trecho in (('item do menu sem href', lambda x: estraga(x, '<a href="#sobre"><span>Sobre', '<a name="sobre"><span>Sobre'), 'menu'),
                                    ('item do menu sem span', lambda x: estraga(x, '<span>Sobre</span>', 'Sobre'), 'menu'),
                                    ('rede sem href', lambda x: estraga(x, '<a href="https://www.instagram.com/tiagopiassum/" target="_blank" rel="noopener">Instagram', '<a name="x" target="_blank" rel="noopener">Instagram'), 'rodapé')):
            with self.subTest(nome):
                self.recusa_do_index(mutar, trecho)

    def test_destino_em_lista_e_recusa_do_bloco(self):
        self.assertRecusa(estraga(exemplo(), 'destino: PRT', 'destino: [PRT]'), self.E6 % 'conta')

    # --- estrutura e acabamento
    def test_titulos_dos_cartoes_sao_h2(self):
        r = self.repo(artigos=False)
        for n in range(2):
            s, t = fake(n)
            r.artigo(s, t)
        self.assertEqual(r.gerar().recusas, [])
        for rel in ('blog/index.html', 'blog/artigo-numero-00/index.html'):
            h = r.le(rel)
            self.assertRegex(h, r'<div class="cartao-c"><span class="tag">.*?</span><h2><a href="/blog/')
            self.assertNotIn('<h3><a href="/blog/', h)

    def test_sem_date_modified_o_index_e_recusado(self):
        self.recusa_do_index(lambda x: x.replace('"dateModified"', '"dateModificado"'), 'não achei o dateModified')

    def test_um_ano_no_singular(self):
        _, h = self.gerado(estraga(exemplo(), 'anos: 24', 'anos: 1'))
        self.assertIn('com 1 ano de prazo', h)
        self.assertIn('em 1 ano = US$', h)
        self.assertNotIn('1 anos', h)

    def test_h2_com_o_nome_de_um_id_do_modelo_nao_duplica_id(self):
        t = estraga(exemplo(), '## Por onde começar?\n\n', '## Perguntas frequentes\n\ntexto\n\n## Conteúdo\n\ntexto\n\n## Por onde começar?\n\n')
        _, h = self.gerado(t)
        ids = re.findall(r'\bid="([^"]+)"', h)
        self.assertEqual(sorted(i for i in ids if ids.count(i) > 1), [])
        self.assertIn('href="#perguntas-frequentes-2"', h)


# ------------------------------------------------------------------------------------------------------------
# 8.3, os avisos que não barram
# ------------------------------------------------------------------------------------------------------------
class Avisos(Base):
    @staticmethod
    def de_artigo(res):
        return res.avisos

    def test_revisao_vencida(self):
        r = self.repo()
        res = r.gerar(hoje=date(2026, 11, 29))
        self.assertEqual(self.de_artigo(res), [])
        res = r.gerar(hoje=date(2027, 2, 28))   # 91 dias
        self.assertEqual(self.de_artigo(res), [])
        res = r.gerar(hoje=date(2027, 3, 1))    # 92 dias: ainda não passou de 92
        self.assertEqual(self.de_artigo(res), [])
        res = r.gerar(hoje=date(2027, 3, 2))    # 93 dias
        self.assertEqual(len(self.de_artigo(res)), 1)
        self.assertIn(SLUG, self.de_artigo(res)[0]); self.assertIn('trimestral', self.de_artigo(res)[0])
        self.assertEqual(res.recusas, [])
        self.assertTrue(r.existe('blog/%s/index.html' % SLUG), 'o aviso não barra a geração')

    def test_revisao_anual(self):
        r = self.repo(artigos=False)
        r.artigo(SLUG, estraga(exemplo(), 'revisao: trimestral', 'revisao: anual'))
        self.assertEqual(self.de_artigo(r.gerar(hoje=date(2027, 11, 29))), [])
        self.assertEqual(len(self.de_artigo(r.gerar(hoje=date(2027, 12, 1)))), 1)

    def test_premissa_mudou(self):
        r = self.repo()
        res = r.gerar()
        self.assertEqual(self.de_artigo(res), [])
        r.index(lambda t: t.replace('CAMBIO: 5.40,', 'CAMBIO: 5.50,'))
        res = r.gerar()
        self.assertEqual(res.recusas, [])
        self.assertEqual(['A conta de %s mudou com as premissas do simulador. Revise os números escritos no texto e atualize os campos atualizado e mudanca.' % SLUG],
                         [a for a in res.avisos if a.startswith('A conta')])
        self.assertIn('data-premissas="5.5|2.49|0.04|0.004|0.5585"', r.le('blog/%s/index.html' % SLUG))
        self.assertEqual([a for a in r.gerar().avisos if a.startswith('A conta')], [], 'na geração seguinte as premissas já são as novas')


# ------------------------------------------------------------------------------------------------------------
# PRD 9, 13.1: as páginas próprias (testes 1 a 6, 10, 12 e 13)
# ------------------------------------------------------------------------------------------------------------
PSLUG = 'pagina-teste'
UTM_PAG = '/?utm_source=site&amp;utm_medium=pagina&amp;utm_campaign=%s#sim'
PAGINA = """---
titulo: Como a conta do simulador é feita, passo a passo
slug: pagina-teste
trilha: Teste
descricao: Entenda como o simulador do Projeto 2050 faz a conta do patrimônio em dólar, com as hipóteses à vista e a regra de retirada explicada em palavras simples.
resposta: O simulador do Projeto 2050 parte da vida que você quer pagar, converte o gasto pelo poder de compra do destino e divide o resultado pela retirada mensal. O número que sai é o patrimônio em dólar que paga essa vida, e ele muda com o gasto, com o país e com o prazo escolhidos.
publicado: 2026-11-29
atualizado: 2026-11-29
revisao: anual
---

## De onde vem a conta?

A conta parte da vida que você quer pagar. Veja o [simulador](/#sim) e a [política](/privacidade/).

```acao
frase: Sete perguntas para saber a sua conta.
```
"""
FONTES = """fontes:
  - nome: Banco Mundial, nível de preços pela paridade de poder de compra
    url: https://data.worldbank.org/indicator/PA.NUS.PPPC.RF
    lido_em: 2026-11-29
"""
PERGUNTAS = """perguntas:
  - pergunta: Primeira pergunta?
    resposta: Primeira resposta.
  - pergunta: Segunda pergunta?
    resposta: Segunda resposta.
  - pergunta: Terceira pergunta?
    resposta: Terceira resposta.
"""
E_RAIZ = 'o slug %s é o nome de uma pasta ou arquivo que já existe na raiz do site e que não é uma página do gerador.'
E_ARTIGO = 'o slug %s é o de um artigo.'
E_RESERVADO = 'o slug %s é um nome que o site usa na raiz, e a página não pode ter esse nome.'
E_FORMA = 'o slug %s só pode ter letras minúsculas, números e hífen simples.'
E_ACAO = 'o bloco acao precisa ser o último elemento do corpo da página.'
E_INICIO = 'o slug %s não pode começar com _ nem com ponto.'
E_ORFA = 'a página /%s/ não tem mais arquivo em _paginas; apague a pasta à mão ou devolva o arquivo'
E_FAIXA = 'o campo %s precisa ter de %d a %d %s, e tem %d.'
LINK_ARTIGO = 'Quanto muda com o prazo?\n\n'


def pagina_com(slug, texto=PAGINA):
    return texto.replace('pagina-teste', slug)


def linha(texto, campo):
    return [l for l in texto.split('\n') if l.startswith(campo + ':')][0]


class Paginas(Base):
    def gerado(self, texto=PAGINA, slug=PSLUG, artigos=False, **kw):
        r = self.repo(artigos=artigos, **kw)
        r.pagina(slug, texto)
        res = r.gerar()
        self.assertEqual(res.recusas, [], res.recusas)
        return r, r.le('%s/index.html' % slug)

    def recusado(self, texto=PAGINA, slug=PSLUG, r=None):
        r = r or self.repo(artigos=False)
        r.pagina(slug, texto)
        antes = (r.raiz / slug / 'index.html').read_bytes() if r.existe(slug + '/index.html') else None
        res = r.gerar()
        self.assertFalse(res.escrito, 'com recusa nada pode ser escrito')
        depois = (r.raiz / slug / 'index.html').read_bytes() if r.existe(slug + '/index.html') else None
        self.assertEqual(antes, depois, 'com recusa a pasta não nasce nem muda')
        for arq, _ in res.recusas:
            self.assertEqual(arq, '_paginas/%s.md' % slug)
        return [m for _, m in res.recusas]

    def test_15_1_p01_pagina_minima(self):
        r, h = self.gerado()
        self.assertEqual(h.count('<h1>'), 1)
        self.assertIn('<h1>Como a conta do simulador é feita, passo a passo</h1>', h)
        self.assertIn('<title>Como a conta do simulador é feita, passo a passo</title>', h, 'o título passa de 60 com o sufixo: sem ele (PRD 8, 4.19)')
        self.assertIn('<meta name="description" content="Entenda como o simulador do Projeto 2050 faz a conta', h)
        self.assertIn('<link rel="canonical" href="%s/%s/">' % (SITE, PSLUG), h)
        self.assertIn('<p class="rotulo"><span>Teste</span></p>', h)
        self.assertIn('<!-- gerado-por: _ferramentas/gerar_blog.py, pagina: %s.' % PSLUG, h)
        self.assertNotIn('class="trilha"', h, 'a trilha da página não tem link')
        for fora in ('min de leitura', 'class="capa"', 'class="sumario"', 'aria-current', 'class="faixa"', 'Atualizado em', 'article:published_time'):
            self.assertNotIn(fora, h, fora)
        self.assertIn('<meta property="og:type" content="website">', h)
        self.assertIn('<meta property="og:image" content="%s/img/previa-2.jpg">' % SITE, h)
        self.assertEqual(h.count('href="%s"' % (UTM_PAG % PSLUG)), 3, 'o botão do cabeçalho, o da ação e o link de texto')
        self.assertFalse(r.existe('blog'), 'sem artigo não há blog/')

    def test_15_1_p01b_titulo_data_escape_e_yaml(self):
        with self.subTest('título curto leva o sufixo'):
            _, h = self.gerado(PAGINA.replace('Como a conta do simulador é feita, passo a passo', 'Como a conta é feita'))
            self.assertIn('<title>Como a conta é feita | Projeto 2050</title>', h)
        with self.subTest('atualizada mostra a data'):
            _, h = self.gerado(estraga(PAGINA, 'atualizado: 2026-11-29\n', 'atualizado: 2026-12-15\nmudanca: Passou a usar o câmbio novo.\n'))
            self.assertIn('<span>Atualizado em <time datetime="2026-12-15">15 dez 2026</time></span>', h)
        with self.subTest('menor no título é escapado'):
            _, h = self.gerado(PAGINA.replace('Como a conta do simulador é feita, passo a passo', 'Como a conta do <b> simulador é feita'))
            self.assertIn('<h1>Como a conta do &lt;b&gt; simulador é feita</h1>', h)
            self.assertIn('<title>Como a conta do &lt;b&gt; simulador é feita | Projeto 2050</title>', h)
        with self.subTest('YAML não converte número'):
            _, h = self.gerado(estraga(PAGINA, 'trilha: Teste', 'trilha: 2050'))
            self.assertIn('<p class="rotulo"><span>2050</span></p>', h)

    def test_15_1_p01c_campos_faixas_e_recusas_de_texto(self):
        msg = 'falta o campo %s, ou a data %s não está em AAAA-MM-DD.'
        for campo in ('titulo', 'slug', 'trilha', 'descricao', 'resposta', 'publicado', 'atualizado', 'revisao'):
            with self.subTest('sem ' + campo):
                self.assertIn(msg % (campo, campo), self.recusado(PAGINA.replace(linha(PAGINA, campo) + '\n', '', 1)))
        with self.subTest('mudanca'):
            self.assertIn(msg % ('mudanca', 'mudanca'), self.recusado(estraga(PAGINA, 'atualizado: 2026-11-29', 'atualizado: 2026-12-15')))
        with self.subTest('revisao fora da lista'):
            self.assertIn(msg % ('revisao', 'revisao'), self.recusado(estraga(PAGINA, 'revisao: anual', 'revisao: mensal')))
        for campo, valor, esperado in (('titulo', 'Conta curta', E_FAIXA % ('titulo', 20, 60, 'caracteres', 11)),
                                       ('trilha', 'Um', E_FAIXA % ('trilha', 3, 30, 'caracteres', 2)),
                                       ('descricao', 'Curta demais.', E_FAIXA % ('descricao', 120, 160, 'caracteres', 13)),
                                       ('resposta', 'Só três palavras.', E_FAIXA % ('resposta', 40, 60, 'palavras', 3))):
            with self.subTest('faixa de ' + campo):
                self.assertIn(esperado, self.recusado(PAGINA.replace(linha(PAGINA, campo), '%s: %s' % (campo, valor), 1)))
        with self.subTest('duas perguntas'):
            duas = PERGUNTAS.rsplit('  - pergunta', 1)[0]
            self.assertIn('a página precisa de nenhuma pergunta ou de 3 a 6, e tem 2.', self.recusado(estraga(PAGINA, 'revisao: anual\n', 'revisao: anual\n' + duas)))
        acao = '```acao\nfrase: Sete perguntas para saber a sua conta.\n```'
        for nome, texto in (('nenhum', PAGINA.replace(acao, '')), ('dois', PAGINA.replace(acao, acao + '\n\n' + acao))):
            with self.subTest(nome + ' bloco acao'):
                self.assertIn('o bloco acao está fora da regra da seção 7.2.', self.recusado(texto))
        with self.subTest('T1 no corpo'):
            self.assertTrue(any(m.startswith('troque o travessão') for m in self.recusado(estraga(PAGINA, 'A conta parte', 'A conta — parte'))))
        with self.subTest('T2 no corpo'):
            self.assertTrue(any(m.startswith('o texto tem dois-pontos') for m in self.recusado(estraga(PAGINA, 'A conta parte', 'A conta parte assim: ok.'))))
        with self.subTest('continue com artigo que não existe'):
            self.assertIn('o campo continue leva a nao-existe, que não é um artigo.', self.recusado(estraga(PAGINA, 'revisao: anual\n', 'revisao: anual\ncontinue: [nao-existe]\n')))
        with self.subTest('link da Rivool fora do bloco'):
            self.assertIn('o link para a Rivool só entra pelo bloco rivool, que leva a frase de transparência.',
                          self.recusado(estraga(PAGINA, 'Veja o', 'Veja [a Rivool](https://rivool.finance/x) e o')))

    def test_15_1_p02_pagina_fica_fora_do_blog(self):
        r = self.repo(artigos=False)
        for n in range(9):   # nove artigos: o índice ganha as categorias
            r.artigo(*fake(n))
        r.pagina(PSLUG, PAGINA)
        res = r.gerar()
        self.assertEqual(res.recusas, [], res.recusas)
        self.assertTrue(r.existe('blog/categoria') and r.existe(PSLUG + '/index.html'))
        for p in sorted((r.raiz / 'blog').rglob('*.html')):
            h = p.read_text(encoding='utf-8')
            self.assertNotIn('"/%s/"' % PSLUG, h, p.as_posix())
            self.assertNotIn('Como a conta do simulador é feita', h, p.as_posix())
        self.assertEqual(r.le('blog/index.html').count('<article class="cartao'), 9)

    def test_15_1_p03_mapa_do_site(self):
        r = self.repo()
        r.pagina('dados', pagina_com('dados'))
        r.pagina('alfa', estraga(pagina_com('alfa'), 'atualizado: 2026-11-29\n', 'atualizado: 2026-12-15\nmudanca: Texto novo.\n'))
        self.assertEqual(r.gerar().recusas, [])
        sm = r.le('sitemap.xml')
        self.assertEqual(re.findall(r'<loc>([^<]*)</loc>', sm),
                         [SITE + '/', SITE + '/privacidade/', SITE + '/alfa/', SITE + '/dados/', SITE + '/blog/', '%s/blog/%s/' % (SITE, SLUG)])
        self.assertIn('<loc>%s/alfa/</loc>\n    <lastmod>2026-12-15</lastmod>' % SITE, sm)
        self.assertIn('<loc>%s/dados/</loc>\n    <lastmod>2026-11-29</lastmod>' % SITE, sm)

    def test_15_1_p04_slug_recusado(self):
        for slug, esperado in (('privacidade', E_RAIZ % 'privacidade'), ('css', E_RAIZ % 'css'), ('arquivo-solto', E_RAIZ % 'arquivo-solto'),
                               ('_x', E_INICIO % '_x'), ('.x', E_INICIO % '.x'), (SLUG, E_ARTIGO % SLUG)):
            with self.subTest(slug):
                r = self.repo()
                (r.raiz / 'arquivo-solto').write_text('x', encoding='utf-8')
                self.assertIn(esperado, self.recusado(pagina_com(slug), slug, r=r))

    def test_15_1_p04c_slug_reservado_e_caixa_do_nome(self):
        for slug in ('blog', 'sitemap', 'receptor', '404', 'robots', 'llms', 'cname', 'index'):
            with self.subTest(slug):
                self.assertIn(E_RESERVADO % slug, self.recusado(pagina_com(slug), slug, r=self.repo()))
        with self.subTest('nome da raiz com outra caixa'):
            r = self.repo()
            self.assertEqual(r.gerar().recusas, [])
            (r.raiz / 'Arquivo-Solto').write_text('x', encoding='utf-8')
            antes = {p.relative_to(r.raiz).as_posix(): p.read_bytes() for p in r.raiz.rglob('*') if p.is_file()}
            self.assertIn(E_RAIZ % 'arquivo-solto', self.recusado(pagina_com('arquivo-solto'), 'arquivo-solto', r=r))
            depois = {p.relative_to(r.raiz).as_posix(): p.read_bytes() for p in r.raiz.rglob('*') if p.is_file()}
            self.assertEqual(depois, {**antes, '_paginas/arquivo-solto.md': depois['_paginas/arquivo-solto.md']}, 'nada é escrito com recusa')

    def test_15_1_p04d_slug_com_forma_invalida(self):
        for slug in ('pagina--teste', 'Pagina-Teste', 'pagina-', '-pagina'):
            with self.subTest(slug):
                self.assertIn(E_FORMA % slug, self.recusado(pagina_com(slug), slug))

    def test_15_1_p04e_acao_e_o_ultimo_elemento(self):
        for nome, texto in (('prosa depois', PAGINA + '\nUm parágrafo depois do botão.\n'),
                            ('título depois', PAGINA + '\n## Depois\n\nTexto.\n')):
            with self.subTest(nome):
                self.assertIn(E_ACAO, self.recusado(texto))
        self.gerado()

    def test_15_1_p04f_mensagem_de_sucesso_conta_as_paginas_proprias(self):
        import contextlib
        import io
        r = self.repo()
        r.pagina(PSLUG, PAGINA)
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            self.assertEqual(gerar_blog.main(['gerar_blog.py', str(r.raiz)]), 0)
        self.assertEqual(saida.getvalue().strip(), 'gerado: 2 página(s) do blog e 1 página(s) própria(s), sitemap.xml.')

    def test_15_1_p04b_slug_continue_e_mensagens_de_pagina(self):
        with self.subTest('slug diferente do nome do arquivo'):
            r = self.repo(artigos=False)
            r.pagina(PSLUG, estraga(PAGINA, 'slug: pagina-teste', 'slug: outra-pagina'))
            self.assertIn('o slug outra-pagina não é o nome do arquivo.', [m for _, m in r.gerar().recusas])
        forma = 'o campo continue está fora da forma: precisa ser uma lista de slugs de artigo.'
        for nome, valor, esperado in (('lista fora da forma', 'continue: artigo-numero-01', forma),
                                      ('item que não é texto', 'continue: [[artigo-numero-01]]', forma),
                                      ('slug repetido', 'continue: [artigo-numero-01, artigo-numero-02, artigo-numero-01]', 'o campo continue repete artigo-numero-01.')):
            with self.subTest(nome):
                r = self.repo(artigos=False)
                for n in (1, 2):
                    r.artigo(*fake(n))
                msgs = self.recusado(estraga(PAGINA, 'revisao: anual\n', 'revisao: anual\n%s\n' % valor), r=r)
                self.assertIn(esperado, msgs)
                self.assertFalse([m for m in msgs if m.startswith('falta o campo')], msgs)

    def test_15_1_p05_pasta_com_marca_sem_arquivo_para_sem_apagar(self):
        r, _ = self.gerado(artigos=True)
        antes = {p.relative_to(r.raiz).as_posix(): sha(p) for p in r.raiz.rglob('*') if p.is_file()}
        (r.raiz / '_paginas' / (PSLUG + '.md')).unlink()
        res = r.gerar()
        self.assertFalse(res.escrito)
        self.assertEqual(res.recusas, [('_paginas/%s.md' % PSLUG, E_ORFA % PSLUG)])
        depois = {p.relative_to(r.raiz).as_posix(): sha(p) for p in r.raiz.rglob('*') if p.is_file()}
        self.assertEqual(depois, {k: v for k, v in antes.items() if k != '_paginas/%s.md' % PSLUG}, 'o gerador não apaga nem muda nada')
        with self.subTest('pasta sem a marca não é do gerador'):
            (r.raiz / PSLUG / 'index.html').write_text('<p>à mão</p>', encoding='utf-8')
            self.assertEqual(r.gerar().recusas, [])
        with self.subTest('a marca só vale no começo do arquivo'):
            (r.raiz / PSLUG / 'index.html').write_text('<!doctype html>\n<p>à mão</p>\n<!-- gerado-por: _ferramentas/gerar_blog.py, pagina: %s. -->' % PSLUG, encoding='utf-8')
            self.assertEqual(r.gerar().recusas, [])

    def test_15_1_p06_links_para_paginas(self):
        def com_link(href, **kw):
            r = self.repo(artigos=False)
            r.artigo(SLUG, estraga(exemplo(), LINK_ARTIGO, LINK_ARTIGO + 'Veja a [página](%s) agora. ' % href))
            return r
        r = com_link('/%s/#de-onde-vem-a-conta' % PSLUG)
        r.pagina(PSLUG, estraga(PAGINA, 'Veja o', 'Veja a [outra](/outra/), o [artigo](/blog/%s/) e o' % SLUG))
        r.pagina('outra', pagina_com('outra'))
        self.assertEqual(r.gerar().recusas, [], 'artigo para página e página para página, na mesma rodada')
        self.assertIn('href="/outra/"', r.le(PSLUG + '/index.html'))
        self.assertIn('href="/blog/%s/"' % SLUG, r.le(PSLUG + '/index.html'))
        with self.subTest('página que não existe'):
            self.assertIn(Correcoes.E8 % '/nao-existe/', [m for _, m in com_link('/nao-existe/').gerar().recusas])
        with self.subTest('âncora que não existe na página'):
            r = com_link('/%s/#nada' % PSLUG)
            r.pagina(PSLUG, PAGINA)
            self.assertIn(Correcoes.E8 % ('/%s/#nada' % PSLUG), [m for _, m in r.gerar().recusas])
        with self.subTest('a página linka uma página que não existe'):
            self.assertIn(Correcoes.E8 % '/outra/', self.recusado(estraga(PAGINA, 'Veja o', 'Veja a [outra](/outra/) e o')))

    def test_15_1_p06b_continue_lendo_e_a_lista_fixa(self):
        r = self.repo(artigos=False)
        for n in (1, 2, 3):
            r.artigo(*fake(n))
        r.pagina(PSLUG, estraga(PAGINA, 'revisao: anual\n', 'revisao: anual\ncontinue: [artigo-numero-03, artigo-numero-01]\n'))
        self.assertEqual(r.gerar().recusas, [])
        h = r.le(PSLUG + '/index.html')
        self.assertEqual(re.findall(r'<h2><a href="/blog/([^/]+)/">', h), ['artigo-numero-03', 'artigo-numero-01'])
        self.assertIn('<p class="rotulo"><span>Continue lendo</span></p>', h)
        self.assertNotIn('Continue lendo', self.gerado(artigos=True)[1])

    def test_15_1_p10_sem_fontes_nao_ha_bloco_nem_aviso(self):
        _, h = self.gerado(artigos=True)
        for fora in ('class="fontes"', 'Como este texto foi feito', 'As contas deste texto são simulações'):
            self.assertNotIn(fora, h, fora)
        self.assertIn('class="autor-b"', h)
        _, h = self.gerado(estraga(PAGINA, 'revisao: anual\n', 'revisao: anual\n' + FONTES))
        for dentro in ('class="fontes"', 'lido em 29 nov 2026', '<b>Como este texto foi feito.</b>', 'As contas deste texto são simulações'):
            self.assertIn(dentro, h, dentro)

    def test_15_1_p12_dados_estruturados(self):
        r, h = self.gerado(estraga(PAGINA, 'revisao: anual\n', 'revisao: anual\n' + PERGUNTAS), artigos=True)

        def grafo(pagina_html):
            bruto = re.search(r'<script type="application/ld\+json">(.*?)</script>', pagina_html, re.S).group(1)
            self.assertNotIn('<', bruto)
            return json.loads(bruto)['@graph']
        g = {n['@type']: n for n in grafo(h)}
        self.assertEqual(sorted(g), ['BreadcrumbList', 'FAQPage', 'WebPage'])
        w = g['WebPage']
        self.assertEqual((w['name'], w['url'], w['datePublished'], w['dateModified']),
                         ('Como a conta do simulador é feita, passo a passo', '%s/%s/' % (SITE, PSLUG), '2026-11-29', '2026-11-29'))
        self.assertTrue(w['description'].startswith('Entenda como'))
        self.assertEqual([(i['position'], i['name'], i.get('item')) for i in g['BreadcrumbList']['itemListElement']],
                         [(1, 'Início', SITE + '/'), (2, 'Teste', None)])
        self.assertEqual([q['name'] for q in g['FAQPage']['mainEntity']], ['Primeira pergunta?', 'Segunda pergunta?', 'Terceira pergunta?'])
        artigo = {n['@type']: n for n in grafo(r.le('blog/%s/index.html' % SLUG))}['BlogPosting']
        self.assertEqual(w['author']['@type'], 'Person')
        self.assertEqual(w['author'], artigo['author'], 'o Person do Tiago é o mesmo do artigo')
        self.assertNotIn('Dataset', json.dumps(g))
        self.assertEqual(sorted(n['@type'] for n in grafo(self.gerado()[1])), ['BreadcrumbList', 'WebPage'], 'sem perguntas não há FAQPage')

    def test_15_1_p14_revisao_vencida_da_pagina_avisa(self):
        r, _ = self.gerado(estraga(PAGINA, 'revisao: anual', 'revisao: trimestral'))
        res = r.gerar(hoje=date(2027, 3, 2))
        self.assertEqual(res.recusas, [])
        self.assertEqual(len(res.avisos), 1)
        self.assertTrue(res.avisos[0].startswith('_paginas/%s.md: a revisão trimestral venceu' % PSLUG), res.avisos)

    def test_15_1_p13_duas_geracoes_mesmos_bytes_e_o_index_fica(self):
        r, _ = self.gerado(artigos=True)
        sha_index = sha(r.raiz / 'index.html')

        def tudo():
            return {p.relative_to(r.raiz).as_posix(): p.read_bytes() for p in r.raiz.rglob('*') if p.is_file()}
        antes = tudo()
        self.assertEqual(r.gerar().recusas, [])
        self.assertEqual(antes, tudo())
        self.assertEqual(sha(r.raiz / 'index.html'), sha_index)
        self.assertIn(PSLUG + '/index.html', antes)

DADOS = estraga(PAGINA, '```acao', '```destinos\n```\n\n```destinos-frases\n```\n\n```acao')
DESCRICAO_DADOS = ('Quanto custa em dólar, em %d destinos, a vida de quem gasta R$ 20 mil por mês no Brasil, e o patrimônio que paga essa vida. '
                   'Com método e fontes.')


def meio(x):
    return math.floor(x + 0.5)   # o Math.round do JavaScript, escrito de novo aqui para a conta do teste não depender do gerador


def milhar(x):
    return '{:,}'.format(meio(x)).replace(',', '.')


def dados_do_index(idx):
    """O CONFIG (de js/config.js) e o PAISES (do index.html), lidos por conta própria, num texto só: as três premissas e {nome: nível}."""
    cfg = {k: float(re.search(r'\b%s:\s*([\d.]+)' % k, idx).group(1)) for k in ('CAMBIO', 'PPC', 'RETIRADA_MES')}
    return cfg, {n: float(v) for n, v in re.findall(r'[A-Z]{3}:\["([^"]+)","[^"]+",([\d.]+),"[a-z]+"\]', idx)}


def paises_mini(corpo):
    return lambda t: re.sub(r'const PAISES = \{.*?\n\};', lambda _: 'const PAISES = {\n  %s\n};' % corpo, t, flags=re.S)


def frases_de(h):
    depois = h.split('<h2 id="o-que-a-tabela-mostra">O que a tabela mostra?</h2>')[1]
    return [html.unescape(f).replace('\xa0', ' ') for f in re.findall(r'<p>(.*?)</p>', depois)[:5]]


class DestinosEmPagina(Base):
    def gerado(self, texto=DADOS, **kw):
        r = self.repo(artigos=False, **kw)
        r.pagina(PSLUG, texto)
        res = r.gerar()
        self.assertEqual(res.recusas, [], res.recusas)
        return r, r.le(PSLUG + '/index.html')

    def recusado(self, texto):
        r = self.repo(artigos=False)
        r.pagina(PSLUG, texto)
        res = r.gerar()
        self.assertFalse(res.escrito)
        return [m for _, m in res.recusas]

    def test_15_1_p07_tabela_igual_a_da_pagina_inicial(self):
        r, h = self.gerado()
        idx = r.le('index.html')
        casa = idx.split('<!-- TABELA-DESTINOS-INICIO -->')[1].split('<!-- TABELA-DESTINOS-FIM -->')[0]
        esperadas = re.findall(r'<tr><th scope="row">(.*?)</th><td>(.*?)</td><td>(.*?)</td><td>(.*?)</td></tr>', casa)
        _, paises = dados_do_index(idx + r.le('js/config.js'))
        self.assertEqual(len(esperadas), len(paises))
        tabela = re.search(r'<div class="tb" role="region" tabindex="0" aria-label="([^"]*)"><table>(.*?)</table></div>', h, re.S)
        self.assertTrue(tabela, 'a tabela dentro da moldura que rola e tem foco')
        self.assertEqual(tabela.group(1), 'Tabela dos %d destinos' % len(paises), 'a legenda já está no caption')
        self.assertEqual(re.findall(r'<th scope="col">(.*?)</th>', tabela.group(2)), re.findall(r'<th scope="col">(.*?)</th>', casa))
        linhas = re.findall(r'<tr><th scope="row">(.*?)</th><td>(.*?)</td><td>(.*?)</td><td>(.*?)</td></tr>', tabela.group(2))
        self.assertEqual(linhas, esperadas, 'cada célula, na mesma ordem, com o destino em th de linha')
        self.assertEqual(tabela.group(2).count('<td>'), 3 * len(paises), 'só as três células de número são td')
        norm = lambda t: html.unescape(t).replace('\xa0', ' ')
        legenda = norm(re.search(r'<caption>(.*?)</caption>', casa).group(1))
        self.assertEqual(norm(re.search(r'<caption>(.*?)</caption>', tabela.group(2)).group(1)), legenda, 'a legenda da página inicial, em caption')
        self.assertEqual(norm(h).count('>' + legenda + '<'), 1, 'a legenda não se repete no parágrafo da fonte')

    def test_15_1_p08_frases_batem_com_a_conta_sem_partir_do_arredondado(self):
        r, h = self.gerado()
        cfg, paises = dados_do_index(r.le('index.html') + r.le('js/config.js'))
        ppc = cfg['PPC']
        ordem = sorted(paises, key=lambda n: (20000 / ppc * paises[n], n))
        acima = [n for n in ordem if paises[n] > 1]
        ref = 20000 / cfg['CAMBIO']
        menos = sum(1 for n in paises if 20000 / ppc * paises[n] < ref)
        pt = paises['Portugal']
        self.assertEqual(len(acima), 2)
        self.assertEqual((ordem[0], ordem[-1], acima), ('Egito', 'Suíça', ['Islândia', 'Suíça']), 'o artigo da frase vale para estes nomes')
        esperadas = [
            'O destino de menor custo é o %s, com US$ %s por mês, e o de maior custo é a %s, com US$ %s.'
            % (ordem[0], milhar(20000 / ppc * paises[ordem[0]]), ordem[-1], milhar(20000 / ppc * paises[ordem[-1]])),
            'Em %d dos %d destinos, a vida custa menos em dólar do que os mesmos R$ 20.000 convertidos pelo câmbio de referência do simulador, R$ %s, que dão US$ %s. '
            'Nos outros %d, custa mais.' % (menos, len(paises), ('%.2f' % cfg['CAMBIO']).replace('.', ','), milhar(ref), len(paises) - menos),
            'A %s e a %s têm nível de preços acima do dos Estados Unidos.' % tuple(acima),
            'Para quem gasta R$ 10.000 por mês, os valores são a metade, e para quem gasta R$ 30.000, uma vez e meia. Em Portugal, US$ %s e US$ %s por mês.'
            % (milhar(10000 / ppc * pt), milhar(30000 / ppc * pt)),
            'A conta é o gasto em reais dividido por %s, o fator de poder de compra do Brasil, e multiplicado pelo nível de preços do destino.'
            % ('%g' % ppc).replace('.', ',')]
        self.assertEqual(frases_de(h), esperadas)
        with self.subTest('a Indonésia, o caso do PRD'):
            idn = paises['Indonésia']
            self.assertEqual((meio(10000 / ppc * idn), meio(20000 / ppc * idn) / 2), (1202, 1202.5), 'a metade do arredondado daria 1.203')
        with self.subTest('nenhum, um e três acima do nível dos EUA'):
            base = 'PRT:["Portugal","em",0.5,"europa"], EGY:["Egito","no",0.25,"africa"], USA:["Estados Unidos","nos",1,"norte"]'
            casos = (('', 'Nenhum destino tem nível de preços acima do dos Estados Unidos.'),
                     (', CHE:["Suíça","na",1.25,"europa"]', 'A Suíça tem nível de preços acima do dos Estados Unidos.'),
                     (', CHE:["Suíça","na",1.25,"europa"], GBR:["Reino Unido","no",1.5,"europa"], ISL:["Islândia","na",1.1,"europa"]',
                      'A Islândia, a Suíça e o Reino Unido têm nível de preços acima do dos Estados Unidos.'))
            for extra, frase in casos:
                _, h2 = self.gerado(index=paises_mini(base + extra))
                self.assertEqual(frases_de(h2)[2], frase)
            self.assertTrue(frases_de(h2)[1].startswith('Em 1 dos 6 destinos'), 'só o Egito custa menos que os R$ 20.000 pelo câmbio')
        with self.subTest('nome sem artigo (em) e preposição que o gerador não conhece'):
            _, h3 = self.gerado(index=paises_mini('PRT:["Portugal","em",1.5,"europa"], EGY:["Egito","no",0.25,"africa"], USA:["Estados Unidos","nos",1,"norte"]'))
            self.assertEqual(frases_de(h3)[0], 'O destino de menor custo é o Egito, com US$ %s por mês, e o de maior custo é Portugal, com US$ %s.'
                             % (milhar(20000 / ppc * 0.25), milhar(20000 / ppc * 1.5)))
            self.assertEqual(frases_de(h3)[2], 'Portugal tem nível de preços acima do dos Estados Unidos.')
            r3 = self.repo(artigos=False, index=paises_mini('PRT:["Portugal","de",0.5,"europa"], USA:["Estados Unidos","nos",1,"norte"]'))
            r3.pagina(PSLUG, DADOS)
            res = r3.gerar()
            self.assertEqual([a for a, _ in res.recusas], ['index.html'])
            self.assertIn('o país Portugal em PAISES tem a preposição "de"', res.recusas[0][1])
        with self.subTest('país no plural sozinho: têm e são'):
            _, h4 = self.gerado(index=paises_mini('PRT:["Portugal","em",0.5,"europa"], EGY:["Egito","no",0.25,"africa"], USA:["Estados Unidos","nos",1,"norte"], NLD:["Países Baixos","nos",1.5,"europa"]'))
            self.assertEqual(frases_de(h4)[0], 'O destino de menor custo é o Egito, com US$ %s por mês, e o de maior custo são os Países Baixos, com US$ %s.'
                             % (milhar(20000 / ppc * 0.25), milhar(20000 / ppc * 1.5)))
            self.assertEqual(frases_de(h4)[2], 'Os Países Baixos têm nível de preços acima do dos Estados Unidos.')
        with self.subTest('sem Portugal em PAISES'):
            r2 = self.repo(artigos=False, index=paises_mini('USA:["Estados Unidos","nos",1,"norte"]'))
            r2.pagina(PSLUG, DADOS)
            self.assertIn('o bloco destinos-frases dá o exemplo de Portugal, e Portugal não está em PAISES.', [m for _, m in r2.gerar().recusas])

    def test_15_1_p09_valor_em_dolar_que_a_tabela_nao_gera_e_recusado(self):
        r, _ = self.gerado()
        cfg, paises = dados_do_index(r.le('index.html') + r.le('js/config.js'))
        custo_pt = meio(20000 / cfg['PPC'] * paises['Portugal'])
        pat_pt = meio(20000 / cfg['PPC'] * paises['Portugal'] / cfg['RETIRADA_MES'])
        idn_10 = meio(10000 / cfg['PPC'] * paises['Indonésia'])
        ok = 'A vida custa US$ %s por mês e o patrimônio é US$ %s. Para R$ 10 mil, a Indonésia dá US$ %s.' % (milhar(custo_pt), milhar(pat_pt), milhar(idn_10))
        self.gerado(estraga(DADOS, 'A conta parte', ok + ' A conta parte'))
        msg = 'o valor US$ %s não é o custo nem o patrimônio de nenhum destino para R$ 10, 20 ou 30 mil. Na página de dados só entra valor em dólar que a tabela gera.'
        with self.subTest('metade do arredondado'):
            self.assertIn(msg % '1.203', self.recusado(estraga(DADOS, 'A conta parte', 'A Indonésia dá US$ 1.203 para R$ 10 mil. A conta parte')))
        with self.subTest('o câmbio de referência só vive no bloco gerado'):
            self.assertIn(msg % '3.704', self.recusado(estraga(DADOS, 'A conta parte', 'Pelo câmbio seriam US$ 3.704. A conta parte')))
        with self.subTest('com decimal e com mil'):
            self.assertIn(msg % '4.486,50', self.recusado(estraga(DADOS, 'A conta parte', 'São US$ 4.486,50. A conta parte')))
            self.assertIn(msg % '2.164 mil', self.recusado(estraga(DADOS, 'A conta parte', 'São US$ 2.164 mil. A conta parte')))
        with self.subTest('resposta, descrição e pergunta também'):
            self.assertIn(msg % '10', self.recusado(estraga(DADOS, 'O número que sai', 'São US$ 10. O número que sai')))
            self.assertIn(msg % '11', self.recusado(estraga(DADOS, 'Entenda como', 'Por US$ 11, entenda como')))
            self.assertIn(msg % '12', self.recusado(estraga(DADOS, 'revisao: anual\n', 'revisao: anual\n' + PERGUNTAS.replace('Primeira resposta.', 'Custa US$ 12.'))))
        with self.subTest('por extenso, em dólares'):
            self.gerado(estraga(DADOS, 'A conta parte', 'A Indonésia dá 2.243 dólares. A conta parte'))
            msg2 = msg.replace('US$ %s', '%s')
            for texto in ('1.203 dólares', '1.203 dólar', '2 mil dólares'):
                self.assertIn(msg2 % texto, self.recusado(estraga(DADOS, 'A conta parte', 'A Indonésia dá %s. A conta parte' % texto)))
        with self.subTest('sem o bloco destinos vale o que o time escreve'):
            self.gerado(estraga(PAGINA, 'A conta parte', 'São US$ 10. A conta parte'))
            self.gerado(estraga(PAGINA, 'A conta parte', 'São 10 dólares. A conta parte'))

    def test_15_1_p09c_so_destinos_frases_tambem_confere(self):
        frases = estraga(PAGINA, '```acao', '```destinos-frases\n```\n\n```acao')
        r, _ = self.gerado(frases)
        total = len(dados_do_index(r.le('index.html') + r.le('js/config.js'))[1])
        titulo = 'titulo: Custo de vida em dólar em %d destinos'
        e = 'o campo %s diz %d destinos, e o PAISES do index.html tem %d.'
        self.assertIn(e % ('titulo', total + 1, total), self.recusado(estraga(frases, linha(frases, 'titulo'), titulo % (total + 1))))
        with self.subTest('espaço não separável e quebra de linha entre o número e a palavra'):
            for sep in ('\xa0', '  '):
                texto = estraga(DADOS, linha(DADOS, 'titulo'), (titulo % (total + 1)).replace(' destinos', sep + 'destinos'))
                self.assertIn(e % ('titulo', total + 1, total), self.recusado(texto))
        msg = 'o valor %s não é o custo nem o patrimônio de nenhum destino para R$ 10, 20 ou 30 mil. Na página de dados só entra valor em dólar que a tabela gera.'
        with self.subTest('valor digitado'):
            self.assertIn(msg % 'US$ 10', self.recusado(estraga(frases, 'A conta parte', 'São US$ 10. A conta parte')))
        with self.subTest('USD e cifrão sozinho, antes e depois do número'):
            for texto, visto in (('USD 1.203', 'US$ 1.203'), ('$ 1.203', 'US$ 1.203'), ('1.203 USD', '1.203 USD')):
                self.assertIn(msg % visto, self.recusado(estraga(DADOS, 'A conta parte', 'A Indonésia dá %s. A conta parte' % texto)))
        with self.subTest('real não é dólar'):
            self.gerado(estraga(DADOS, 'A conta parte', 'São R$ 1.203. A conta parte'))

    def test_15_1_p09b_numero_de_destinos_do_titulo_e_da_descricao(self):
        r, _ = self.gerado()
        total = len(dados_do_index(r.le('index.html') + r.le('js/config.js'))[1])
        titulo = 'titulo: Custo de vida em dólar em %d destinos'
        descricao = 'descricao: ' + DESCRICAO_DADOS
        certo = estraga(estraga(DADOS, linha(DADOS, 'titulo'), titulo % total), linha(DADOS, 'descricao'), descricao % total)
        self.gerado(certo)
        e = 'o campo %s diz %d destinos, e o PAISES do index.html tem %d.'
        self.assertIn(e % ('titulo', total - 1, total), self.recusado(estraga(certo, titulo % total, titulo % (total - 1))))
        self.assertIn(e % ('descricao', total + 1, total), self.recusado(estraga(certo, descricao % total, descricao % (total + 1))))

    def test_15_1_p11_blocos_de_destinos_so_em_pagina(self):
        for nome in ('destinos', 'destinos-frases'):
            with self.subTest(nome):
                texto = estraga(exemplo(), '```acao', '```%s\n```\n\n```acao' % nome)
                self.assertIn('o bloco %s só vale em página própria, e não em artigo.' % nome, self.recusas(texto)[0])
        with self.subTest('com campo dentro'):
            for nome in ('destinos', 'destinos-frases'):
                self.assertIn('o bloco %s está fora da regra da seção 8.2 do PRD 9.' % nome, self.recusado(estraga(PAGINA, '```acao', '```%s\nx: 1\n```\n\n```acao' % nome)))

    def test_15_1_p12b_dataset_da_pagina_de_dados(self):
        r, h = self.gerado()
        grafo = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', h, re.S).group(1))['@graph']
        g = {n['@type']: n for n in grafo}
        self.assertEqual(sorted(g), ['BreadcrumbList', 'Dataset', 'WebPage'])
        d = g['Dataset']
        self.assertEqual((d['name'], d['description']), (g['WebPage']['name'], g['WebPage']['description']))
        self.assertTrue(50 <= len(d['description']) <= 5000)
        self.assertEqual(d['creator'], g['WebPage']['author'])
        self.assertEqual((d['temporalCoverage'], d['spatialCoverage'], d['dateModified']),
                         ('2024', '%d destinos' % len(dados_do_index(r.le('index.html') + r.le('js/config.js'))[1]), '2026-11-29'))
        self.assertEqual(d['isBasedOn'], ['https://ourworldindata.org/grapher/gdp-price-levels-relative-to-the-us', 'https://data.worldbank.org/indicator/PA.NUS.PPPC.RF'])
        self.assertNotIn('license', d)
        self.assertNotIn('license', h)
        self.assertNotIn('Dataset', self.gerado(PAGINA)[1], 'sem o bloco destinos não há Dataset')


# ------------------------------------------------------------------------------------------------------------
# PRD 10, 14: o modelo de produto (testes 1 a 4, 6 e 9) e os scripts comuns (versão e janela)
# ------------------------------------------------------------------------------------------------------------
PRSLUG = 'produto-teste'
PRODUTO = """---
modelo: produto
titulo: Projeto 2050, 20 trilhas e um plano para se aposentar
slug: produto-teste
trilha: Assinatura
rotulo: Projeto 2050 · assinatura
h1_forte: 20 trilhas e um plano
h1_virada: para se aposentar até 2050.
selo: R$ 149 por mês · abre em breve
botao: Entrar na lista de espera
colagem: col-plano-de-voo
cadastro: lista
descricao: 20 trilhas, um Plano de Voo até 2050 e uma comunidade para planejar a aposentadoria em dólar. Assinatura do Tiago Piassum, R$ 149 por mês.
publicado: 2026-11-29
atualizado: 2026-11-29
revisao: trimestral
perguntas:
  - pergunta: Preciso fazer o simulador antes?
    resposta: Não é obrigatório, mas é por onde o plano começa.
  - pergunta: Para quem é o Projeto 2050?
    resposta: Para quem quer planejar a aposentadoria até 2050.
  - pergunta: Qual a diferença para a política?
    resposta: Veja a [política de privacidade](/privacidade/) e o resto.
---

```abertura
texto: O Projeto 2050 é a assinatura do Tiago Piassum para quem quer chegar a 2050 com a vida paga pelo próprio patrimônio.
```

## O que é o | Projeto 2050?

Aposentar em 2050 depende de três coisas. O começo é o [simulador gratuito](/#sim).

## O que vem | na assinatura

```pontos
- rotulo: Aprender
  nome: Academia 2050
  texto: 20 trilhas com aulas curtas em vídeo.
- rotulo: Planejar
  nome: Plano de Voo
  texto: A sua meta para 2050 em valores de hoje.
```

## Como você mede | o avanço?

```metodo
```

O Projeto 2050 mede duas coisas, separadas.

## Como | funciona {papel}

```pontos
- numero: "01"
  nome: Aplicação
  texto: Um formulário curto.
- numero: "02"
  nome: Entrevista
  texto: Uma conversa individual.
```

```cadastro
frase: Quem está na lista recebe o aviso primeiro.
aviso: Conteúdo educativo. Não é recomendação de investimento.
```
"""
E_BLOCO_P = 'o bloco %s só vale na página de produto (modelo: produto).'
E_FORA_P = 'o bloco %s não vale na página de produto.'
E_REGRA_P = 'o bloco %s está fora da regra da seção 10 do PRD 10.'


def scripts_de(h):
    return re.findall(r'<script src="(/js/[a-z]+\.js)\?v=([0-9a-f]{8})"(?: defer)?></script>', h)


def css_de(h):
    return re.findall(r'<link rel="stylesheet" href="(/css/[a-z]+\.css)\?v=([0-9a-f]{8})">', h)


def versao(raiz, nome):
    return sha(Path(raiz) / 'js' / nome)[:8]


class Produtos(Base):
    def gerado(self, texto=PRODUTO, slug=PRSLUG, artigos=False, **kw):
        r = self.repo(artigos=artigos, **kw)
        r.pagina(slug, texto)
        res = r.gerar()
        self.assertEqual(res.recusas, [], res.recusas)
        return r, r.le('%s/index.html' % slug)

    def recusado(self, texto=PRODUTO, slug=PRSLUG, r=None):
        r = r or self.repo(artigos=False)
        r.pagina(slug, texto)
        res = r.gerar()
        self.assertFalse(res.escrito, 'com recusa nada pode ser escrito')
        self.assertFalse(r.existe(slug), 'com recusa a pasta não nasce')
        return [m for _, m in res.recusas]

    def test_14_1_pagina_de_produto(self):
        r, h = self.gerado()
        self.assertEqual(h.count('<h1'), 1)
        self.assertIn('<h1 class="titulo rev"><span class="t-forte">20 trilhas e um plano</span> <span class="t-virada">para se aposentar até 2050.</span></h1>', h)
        self.assertIn('<title>Projeto 2050, 20 trilhas e um plano para se aposentar</title>', h, 'sem o sufixo do site')
        self.assertNotIn('| Projeto 2050</title>', h)
        self.assertIn('<meta name="description" content="20 trilhas, um Plano de Voo até 2050', h)
        self.assertIn('<link rel="canonical" href="%s/%s/">' % (SITE, PRSLUG), h)
        self.assertIn('<!-- gerado-por: _ferramentas/gerar_blog.py, pagina: %s.' % PRSLUG, h)
        self.assertIn('<nav class="p-trilha" aria-label="Trilha"><a href="/">Início</a><span aria-hidden="true">/</span><span aria-current="page">Assinatura</span></nav>', h)
        self.assertNotIn('aria-current="page"><span>Blog', h, 'o menu não marca item atual')
        marcas = ['<script src="/js/movimento.js?v=', 'class="pular"', '<header class="topo"', 'class="p-trilha"', 'class="p-abre"', '<h1', 'class="p-selo',
                  'id="o-que-e-o-projeto-2050"', 'class="pilares', 'class="metodo', 'class="etapas', 'id="perguntas-frequentes"', 'id="cadastro"',
                  '<footer class="rodape"', '<dialog class="dlg" id="dlg"', '<div class="toast" id="toast"', '<script src="/js/config.js?v=', '<script src="/js/cadastro.js?v=']
        pos = [h.index(m) for m in marcas]
        self.assertEqual(pos, sorted(pos), list(zip(marcas, pos)))
        self.assertEqual([s for s, _ in scripts_de(h)], ['/js/medicao.js', '/js/movimento.js', '/js/config.js', '/js/cadastro.js'])
        for caminho, v in scripts_de(h):
            self.assertEqual(v, versao(r.raiz, caminho.split('/')[-1]), caminho)
        self.assertIn('<dialog class="dlg" id="dlg" aria-labelledby="dlg-t" data-fundo="papel"><div class="dlg-c" id="dlg-c"></div></dialog>', h)
        self.assertIn('<div class="toast" id="toast" role="status" hidden></div>', h)
        self.assertEqual(h.count('data-abrir="lista"'), 2, 'o botão da abertura e o do fim')
        self.assertIn('<span class="p-selo rev">R$ 149 por mês · abre em breve</span>', h)
        self.assertIn('<button type="button" class="btn rev" data-abrir="lista"><span>Entrar na lista de espera</span>', h)
        self.assertIn('<img class="col-obj" src="/img/col-plano-de-voo.webp" alt="Colagem de um avião de hélice sobre uma carta de navegação"', h)
        self.assertIn('<img class="col-pardo" src="/img/papel-pardo-a.webp"', h)
        self.assertIn('style="--giro:-4deg;--pr:-5deg;--px:-4%;--py:-12%;--ps:84%"', h)
        for fora in ('class="acao-bloco"', 'class="faixa"', 'class="art"', 'blog.css', 'class="capa"', 'class="sumario"', 'Continue lendo', 'class="fontes"', 'Atualizado em'):
            self.assertNotIn(fora, h, fora)
        self.assertEqual([c for c, _ in css_de(h)], ['/css/site.css', '/css/produto.css'])
        self.assertEqual(re.findall(r'<div class="rotulo"><span>[^<]*</span>(?:<span>(\d\d)</span>)?', h), ['', '01', '02', '03', '04'])
        self.assertIn('href="%s"' % (UTM_PAG % PRSLUG), h, 'o link /#sim leva a origem')
        self.assertFalse(r.existe('blog'))

    def test_14_1b_secoes_fundos_e_fios(self):
        _, h = self.gerado()
        fundos = re.findall(r'<section class="bloco[^"]*"(?: id="[^"]*")? data-fundo="(papel|tinta)"', h)
        # abertura tinta, depois alterna; a seção do método fica em tinta; {papel} manda; a pergunta e o fim alternam a partir da anterior
        self.assertEqual(fundos, ['tinta', 'papel', 'tinta', 'tinta', 'papel', 'tinta', 'papel'])
        self.assertEqual(re.findall(r'data-onda="(\w)"', h), ['c', 'a', 'b', 'c', 'a'])
        self.assertIn('<h2 class="titulo rev" id="o-que-e-o-projeto-2050"><span class="t-forte">O que é o</span> <span class="t-virada">Projeto 2050?</span></h2>', h)
        self.assertIn('<h2 class="titulo rev" id="perguntas-frequentes"><span class="t-forte">Perguntas</span> <span class="t-virada">frequentes</span></h2>', h)

    def test_14_1c_pontos_metodo_e_faq(self):
        _, h = self.gerado()
        self.assertIn('<ul class="pilares rev"><li><span class="k">Aprender</span><span><b>Academia 2050</b><span>20 trilhas com aulas curtas em vídeo.</span></span></li>', h)
        self.assertIn('<ol class="etapas rev"><li><span class="n">01</span><b>Aplicação</b><span>Um formulário curto.</span></li>', h)
        self.assertIn('<div class="duo alto"><div class="metodo rev"', h)
        self.assertIn('<div class="duo-c rev"><p class="txt">O Projeto 2050 mede duas coisas, separadas.</p></div>', h)
        self.assertEqual(h.count('<details'), 3)
        self.assertEqual(h.count('<details open>'), 1, 'a primeira pergunta abre, como no #faq da home')
        self.assertIn('<p>Veja a <a href="/privacidade/">política de privacidade</a> e o resto.</p>', h)
        self.assertIn('<p class="txt">Aposentar em 2050 depende de três coisas. O começo é o <a href=', h)
        self.assertIn('<p class="legal">Conteúdo educativo. Não é recomendação de investimento.</p>', h)
        self.assertIn('<p class="txt forte">Quem está na lista recebe o aviso primeiro.</p>', h)

    def test_14_1d_dados_estruturados(self):
        _, h = self.gerado()
        bruto = re.search(r'<script type="application/ld\+json">(.*?)</script>', h, re.S).group(1)
        g = {n['@type']: n for n in json.loads(bruto)['@graph']}
        self.assertEqual(sorted(g), ['BreadcrumbList', 'FAQPage', 'WebPage'], 'nada de Product, Offer nem Service')
        self.assertEqual(g['WebPage']['author']['@type'], 'Person')
        self.assertEqual(g['WebPage']['name'], 'Projeto 2050, 20 trilhas e um plano para se aposentar')
        self.assertEqual([(i['name'], i.get('item')) for i in g['BreadcrumbList']['itemListElement']], [('Início', SITE + '/'), ('Assinatura', None)])
        self.assertEqual(g['FAQPage']['mainEntity'][2]['acceptedAnswer']['text'], 'Veja a política de privacidade e o resto.', 'no JSON a resposta vai sem o endereço do link')
        for fora in ('Product', 'Offer', 'Service'):
            self.assertNotIn('"%s"' % fora, bruto)
        sem = PRODUTO[:PRODUTO.index('perguntas:')] + PRODUTO[PRODUTO.index('---\n\n```abertura'):]
        _, h2 = self.gerado(sem)
        self.assertNotIn('FAQPage', h2)
        self.assertNotIn('id="perguntas-frequentes"', h2)

    def test_14_2_campo_que_falta_ou_fora_da_faixa(self):
        msg = 'falta o campo %s, ou a data %s não está em AAAA-MM-DD.'
        for campo in ('modelo', 'titulo', 'slug', 'trilha', 'descricao', 'rotulo', 'h1_forte', 'h1_virada', 'selo', 'botao', 'colagem', 'cadastro', 'publicado', 'atualizado', 'revisao'):
            with self.subTest('sem ' + campo):
                ms = self.recusado(PRODUTO.replace(linha(PRODUTO, campo) + '\n', '', 1))
                self.assertTrue(ms, ms)
                if campo != 'modelo':   # sem "modelo" a página vira a do PRD 9, e as recusas são outras
                    self.assertIn(msg % (campo, campo), ms)
        for campo, valor, esperado in (('titulo', 'Conta curta', E_FAIXA % ('titulo', 20, 60, 'caracteres', 11)),
                                       ('trilha', 'Um', E_FAIXA % ('trilha', 3, 30, 'caracteres', 2)),
                                       ('descricao', 'Curta demais.', E_FAIXA % ('descricao', 120, 160, 'caracteres', 13))):
            with self.subTest('faixa de ' + campo):
                self.assertIn(esperado, self.recusado(PRODUTO.replace(linha(PRODUTO, campo), '%s: %s' % (campo, valor), 1)))
        with self.subTest('resposta não é exigida'):
            self.gerado()
        with self.subTest('cadastro fora da lista'):
            self.assertIn('o campo cadastro precisa ser lista, consultoria ou jovem.', self.recusado(estraga(PRODUTO, 'cadastro: lista', 'cadastro: outro')))
        with self.subTest('modelo desconhecido'):
            self.assertIn('o campo modelo só aceita produto.', self.recusado(estraga(PRODUTO, 'modelo: produto', 'modelo: outro')))
        with self.subTest('duas perguntas'):
            duas = PRODUTO.replace('  - pergunta: Qual a diferença para a política?\n    resposta: Veja a [política de privacidade](/privacidade/) e o resto.\n', '')
            self.assertIn('a página precisa de nenhuma pergunta ou de 3 a 6, e tem 2.', self.recusado(duas))
        with self.subTest('fontes e continue'):
            self.assertIn('a página de produto não leva fontes nem continue.', self.recusado(estraga(PRODUTO, 'revisao: trimestral\n', 'revisao: trimestral\n' + FONTES)))
            self.assertIn('a página de produto não leva fontes nem continue.', self.recusado(estraga(PRODUTO, 'revisao: trimestral\n', 'revisao: trimestral\ncontinue: [x]\n')))
        with self.subTest('colagem que não é de um cartão da página inicial'):
            ms = self.recusado(estraga(PRODUTO, 'colagem: col-plano-de-voo', 'colagem: col-nada'))
            self.assertIn('o campo colagem leva a col-nada, que não é a colagem de um cartão da página inicial.', ms)
        with self.subTest('T1 e T2 no texto do cabeçalho e dos blocos'):
            self.assertTrue(any(m.startswith('troque o travessão') for m in self.recusado(estraga(PRODUTO, 'selo: R$ 149', 'selo: R$ — 149'))))
            self.assertTrue(any(m.startswith('o texto tem dois-pontos') for m in self.recusado(estraga(PRODUTO, 'frase: Quem está na lista recebe o aviso primeiro.', 'frase: "Veja assim: quem está na lista."'))))
            self.assertTrue(any(m.startswith('o texto tem dois-pontos') for m in self.recusado(estraga(PRODUTO, 'texto: Um formulário curto.', 'texto: "Um formulário: curto."'))))

    def test_14_2b_blocos_novos_so_no_modelo_de_produto(self):
        corpos = {'abertura': '```abertura\ntexto: Oi.\n```', 'pontos': '```pontos\n- rotulo: A\n  nome: B\n  texto: C\n```', 'metodo': '```metodo\n```',
                  'cadastro': '```cadastro\nfrase: Oi.\n```'}
        for nome, bloco in corpos.items():
            with self.subTest('artigo ' + nome):
                self.assertIn(E_BLOCO_P % nome, self.recusas(estraga(exemplo(), '```acao', bloco + '\n\n```acao'))[0])
            with self.subTest('página do PRD 9 ' + nome):
                ms = self.recusado(estraga(PAGINA, '```acao', bloco + '\n\n```acao'), slug=PSLUG)
                self.assertIn(E_BLOCO_P % nome, ms)
        for nome in ('acao', 'conta', 'tabela', 'rivool', 'destinos', 'destinos-frases'):
            with self.subTest('produto com ' + nome):
                self.assertIn(E_FORA_P % nome, self.recusado(estraga(PRODUTO, '```cadastro', '```%s\n```\n\n```cadastro' % nome)))

    def test_14_2c_forma_do_corpo_do_produto(self):
        with self.subTest('sem cadastro'):
            sem = PRODUTO[:PRODUTO.index('```cadastro')]
            self.assertIn('a página de produto fecha com um bloco cadastro, um só.', self.recusado(sem))
        with self.subTest('cadastro que não é o último'):
            self.assertIn('a página de produto fecha com um bloco cadastro, um só.', self.recusado(PRODUTO + '\n## Mais | uma seção\n\nTexto.\n'))
        with self.subTest('sem abertura'):
            sem = PRODUTO.replace(PRODUTO[PRODUTO.index('```abertura'):PRODUTO.index('## O que é o')], '')
            self.assertIn('a página de produto abre com um bloco abertura, um só.', self.recusado(sem))
        with self.subTest('texto antes da primeira seção'):
            self.assertIn('o texto e os blocos da página de produto ficam dentro de uma seção, que abre com ## e o título em duas partes.',
                          self.recusado(estraga(PRODUTO, '## O que é o | Projeto 2050?', 'Texto solto.\n\n## O que é o | Projeto 2050?')))
        with self.subTest('título sem duas partes'):
            self.assertIn('o título da seção "O que é o Projeto 2050?" precisa de duas partes, a forte e a da virada, separadas por |.',
                          self.recusado(estraga(PRODUTO, '## O que é o | Projeto 2050?', '## O que é o Projeto 2050?')))
        with self.subTest('seção vazia'):
            self.assertIn('a seção "Vazia aqui" não tem texto nem bloco.', self.recusado(estraga(PRODUTO, '## Como | funciona {papel}', '## Vazia | aqui\n\n## Como | funciona {papel}')))
        for velho, novo, nome in (('texto: O Projeto 2050 é a assinatura', 'extra: x\ntexto: O Projeto 2050 é a assinatura', 'abertura'),
                                  ('frase: Quem está', 'extra: x\nfrase: Quem está', 'cadastro'),
                                  ('  nome: Academia 2050', '  nome: Academia 2050\n  extra: x', 'pontos'),
                                  ('- rotulo: Aprender\n  nome: Academia 2050', '- nome: Academia 2050', 'pontos'),
                                  ('- numero: "02"', '- rotulo: Dois', 'pontos'),
                                  ('- numero: "01"\n  nome: Aplicação\n  texto: Um formulário curto.\n- numero: "02"\n  nome: Entrevista\n  texto: Uma conversa individual.', 'nome: A', 'pontos'),
                                  ('```metodo\n```', '```metodo\nx: 1\n```', 'metodo'),
                                  ('## Como | funciona {papel}', '## Outro | método\n\n```metodo\n```\n\n## Como | funciona {papel}', 'metodo')):
            with self.subTest(nome + ' ' + novo[:14]):
                self.assertIn(E_REGRA_P % nome, self.recusado(estraga(PRODUTO, velho, novo)))
        with self.subTest('o que a página de produto não aceita no texto'):
            for novo in ('> citação\n\nO Projeto 2050 mede', '- item\n\nO Projeto 2050 mede', '### Sub\n\nO Projeto 2050 mede'):
                self.assertTrue(self.recusado(estraga(PRODUTO, 'O Projeto 2050 mede', novo)), novo)
        with self.subTest('link que não existe'):
            self.assertIn(Correcoes.E8 % '/nao-existe/', self.recusado(estraga(PRODUTO, 'O começo é o', 'Veja [a página](/nao-existe/). O começo é o')))
            self.assertIn(Correcoes.E8 % '/nao-existe/', self.recusado(estraga(PRODUTO, 'e o resto.', 'e [o resto](/nao-existe/).')), 'também na resposta de uma pergunta')

    def test_valor_que_nao_e_texto_e_recusado_com_o_nome_do_campo(self):
        """Uma lista ou um número no lugar do texto saía na página como lista do Python (caça de erro da etapa 1)."""
        casos = (('texto: O Projeto 2050 é a assinatura do Tiago Piassum para quem quer chegar a 2050 com a vida paga pelo próprio patrimônio.', 'texto: [um, dois]', 'texto', 'abertura'),
                 ('frase: Quem está na lista recebe o aviso primeiro.', 'frase: [um, dois]', 'frase', 'cadastro'),
                 ('aviso: Conteúdo educativo. Não é recomendação de investimento.', 'aviso: [2050]', 'aviso', 'cadastro'),
                 ('  nome: Academia 2050', '  nome: [Academia]', 'nome', 'pontos'),
                 ('  texto: 20 trilhas com aulas curtas em vídeo.', '  texto: [20]', 'texto', 'pontos'),
                 ('- rotulo: Aprender', '- rotulo: [Aprender]', 'rotulo', 'pontos'),
                 ('- numero: "01"', '- numero: [1]', 'numero', 'pontos'))
        for velho, novo, campo, bloco in casos:
            with self.subTest(bloco + ' ' + novo):
                self.assertIn('o campo %s do bloco %s precisa ser um texto.' % (campo, bloco), self.recusado(estraga(PRODUTO, velho, novo)))

    def test_sufixo_errado_no_titulo_de_secao_e_recusado(self):
        """{x}, {Papel} e uma virada que é só o sufixo virariam texto visível e id (caça de erro da etapa 1)."""
        for novo in ('## Quando | abre {x}', '## Como | funciona {Papel}', '## A | {papel}', '## A | virada {papel', '## A } | virada'):
            with self.subTest(novo):
                self.assertTrue(any('só aceita { } no fim' in m for m in self.recusado(estraga(PRODUTO, '## Como | funciona {papel}', novo))), novo)

    def test_arquivo_que_falta_vira_recusa_e_nao_traceback(self):
        for rel in ('js/cadastro.js', 'js/medicao.js', 'js/movimento.js', 'js/config.js', '_modelos/produto.html', '_modelos/rodape.html'):
            with self.subTest(rel):
                r = self.repo(artigos=False)
                r.pagina(PRSLUG, PRODUTO)
                (r.raiz / rel).unlink()
                res = r.gerar()
                self.assertFalse(res.escrito)
                self.assertEqual(len(res.recusas), 1, res.recusas)
                self.assertIn(rel + ': o arquivo não existe', res.recusas[0][1])

    def test_14_3_metodo_com_os_valores_de_exemplo(self):
        _, h = self.gerado()
        m = div(h, 'metodo rev')
        for texto in ('7 de 20 trilhas', '21% da meta', 'Valores de exemplo.', 'aria-label="Exemplo: 7 de 20 trilhas concluídas"', 'aria-label="Exemplo: 21% da meta"'):
            self.assertIn(texto, m, texto)
        seg = re.search(r'<div class="seg"[^>]*>(.*?)</div>', m).group(1)
        self.assertEqual(seg.count('<i class="on"></i>'), 7)
        self.assertEqual(len(re.findall(r'<i(?: class="on")?></i>', seg)), 20)

    def test_14_4_mapa_do_site_e_fora_do_blog(self):
        r = self.repo(artigos=False)
        for n in range(9):
            r.artigo(*fake(n))
        r.pagina(PSLUG, PAGINA)
        r.pagina(PRSLUG, PRODUTO)
        r.pagina('outro-produto', PRODUTO.replace('slug: produto-teste', 'slug: outro-produto').replace('cadastro: lista', 'cadastro: jovem'))
        self.assertEqual(r.gerar().recusas, [])
        sm = r.le('sitemap.xml')
        locs = re.findall(r'<loc>([^<]*)</loc>', sm)
        self.assertEqual(locs[:6], [SITE + '/', SITE + '/privacidade/', SITE + '/outro-produto/', SITE + '/pagina-teste/', SITE + '/produto-teste/', SITE + '/blog/'])
        self.assertIn('<loc>%s/produto-teste/</loc>\n    <lastmod>2026-11-29</lastmod>' % SITE, sm)
        for p in sorted((r.raiz / 'blog').rglob('*.html')):
            h = p.read_text(encoding='utf-8')
            for fora in ('"/produto-teste/"', '"/outro-produto/"', 'Projeto 2050, 20 trilhas e um plano'):
                self.assertNotIn(fora, h, p.as_posix())
        self.assertIn('data-abrir="jovem"', r.le('outro-produto/index.html'))

    def test_14_6_o_css_copiado_e_o_do_index(self):
        idx, css = (RAIZ / 'index.html').read_text(encoding='utf-8'), (RAIZ / 'css' / 'site.css').read_text(encoding='utf-8')
        dif = gerar_blog.comparar_regras(idx, css)
        self.assertEqual(dif, [], 'regras que divergem entre o index.html e o css/site.css:\n' + '\n'.join(dif))
        regras = gerar_blog.secao_copiada(css)
        self.assertGreater(len(regras), 100)
        for sel in ('.dlg', '.campo input,.campo select,.campo textarea', '.pilares', '.etapas', '.metodo', '.toast', '.cartao-v', '.mov .rev'):
            self.assertTrue(any(r.startswith(sel + '{') for r in regras), sel)

    def test_14_6b_o_teste_do_css_enxerga_a_diferenca(self):
        idx, css = (RAIZ / 'index.html').read_text(encoding='utf-8'), (RAIZ / 'css' / 'site.css').read_text(encoding='utf-8')
        dif = gerar_blog.comparar_regras(idx.replace('.dlg::backdrop{background:rgba(11,13,14,.6)}', '.dlg::backdrop{background:rgba(11,13,14,.7)}'), css)
        self.assertEqual(len(dif), 2, dif)
        self.assertTrue(any('.dlg::backdrop' in d and 'diferente' in d for d in dif), dif)
        dif = gerar_blog.comparar_regras(idx.replace('.erro:empty{display:none}', '.erro:empty{display:none} .erro:empty{color:red}'), css)
        self.assertTrue(any('.erro:empty' in d and 'não copiou' in d for d in dif), dif)
        dif = gerar_blog.comparar_regras(idx, css[:css.index(gerar_blog.MARCA_REGRAS)])
        self.assertEqual(len(dif), 1)
        self.assertIn('falta a seção', dif[0])

    def test_14_9_duas_geracoes_dao_os_mesmos_bytes(self):
        r, _ = self.gerado(artigos=True)

        def tudo():
            return {p.relative_to(r.raiz).as_posix(): p.read_bytes() for p in r.raiz.rglob('*') if p.is_file()}
        antes = tudo()
        self.assertEqual(r.gerar().recusas, [])
        self.assertEqual(antes, tudo())
        self.assertIn(PRSLUG + '/index.html', antes)

    def test_14_10_colagem_vem_da_pagina_inicial(self):
        _, h = self.gerado(estraga(PRODUTO, 'colagem: col-plano-de-voo', 'colagem: col-mala'))
        self.assertIn('src="/img/col-mala.webp" alt="Colagem de uma mala aberta com mapa, passaportes e maços de notas"', h)
        self.assertIn('style="--giro:2deg;--pr:6deg;--px:-4%;--py:38%;--ps:84%"', h)
        _, h = self.gerado(estraga(PRODUTO, 'colagem: col-plano-de-voo', 'colagem: col-mochila'))
        self.assertIn('src="/img/papel-pardo-b.webp"', h)
        r = self.repo(artigos=False, index=lambda t: t.replace('col-plano-de-voo.webp', 'col-sumiu.webp'))
        r.pagina(PRSLUG, PRODUTO)
        self.assertIn('o campo colagem leva a col-plano-de-voo, que não é a colagem de um cartão da página inicial.', [m for _, m in r.gerar().recusas])

    def test_14_11_o_exemplo_de_produto_gera(self):
        """A página de exemplo (a copia da Assinatura do PRD 10) gera sem recusa, com a Consultoria Global ao lado para o link da última pergunta."""
        texto = (EXEMPLO / 'produto-exemplo.md').read_text(encoding='utf-8')
        r = self.repo(artigos=False)
        r.pagina('produto-exemplo', texto)
        r.pagina('consultoria-global', texto.replace('produto-exemplo', 'consultoria-global').replace('cadastro: lista', 'cadastro: consultoria'))
        res = r.gerar()
        self.assertEqual(res.recusas, [], res.recusas)
        h = r.le('produto-exemplo/index.html')
        self.assertEqual(h.count('<h1'), 1)
        self.assertIn('data-abrir="consultoria"', r.le('consultoria-global/index.html'))


class ScriptsComuns(Base):
    """A janela e a versão dos scripts (revisão da T1): toda página que carrega cadastro.js tem o <dialog id="dlg">, o #dlg-c e o #toast,
    e o ?v= de cada <script src> é o hash do arquivo, para quem mexer num js/ ser obrigado a atualizar a versão."""

    def paginas_html(self):
        achadas = [RAIZ / 'index.html'] + sorted(p for p in RAIZ.glob('*/index.html') if not p.parent.name.startswith(('_', '.')) and p.parent.name != 'blog')
        achadas += sorted((RAIZ / 'blog').rglob('index.html')) if (RAIZ / 'blog').exists() else []
        return achadas

    def test_toda_pagina_com_cadastro_tem_a_janela_e_o_aviso(self):
        r = self.repo()
        r.pagina(PRSLUG, PRODUTO)
        self.assertEqual(r.gerar().recusas, [])
        carregam = 0
        for p in [r.raiz / PRSLUG / 'index.html'] + self.paginas_html():
            h = p.read_text(encoding='utf-8')
            if 'cadastro.js' in h:
                carregam += 1
                for id_ in ('dlg', 'dlg-c', 'toast'):
                    self.assertEqual(h.count('id="%s"' % id_), 1, '%s precisa de id="%s"' % (p, id_))
                self.assertIn('<dialog class="dlg" id="dlg"', h, str(p))
        self.assertGreaterEqual(carregam, 2)

    def test_a_versao_dos_scripts_bate_com_o_hash_do_arquivo(self):
        r = self.repo()
        r.pagina(PRSLUG, PRODUTO)
        self.assertEqual(r.gerar().recusas, [])
        achadas = 0
        for p in [r.raiz / PRSLUG / 'index.html'] + self.paginas_html():
            h = p.read_text(encoding='utf-8')
            sem_versao = [c for c in re.findall(r'<script src="(/js/[a-z]+\.js)(?:\?v=[0-9a-f]{8})?"', h) if c not in [s for s, _ in scripts_de(h)]]
            self.assertEqual(sem_versao, [], '%s: script sem ?v=' % p)
            for caminho, v in scripts_de(h):
                achadas += 1
                self.assertEqual(v, versao(RAIZ, caminho.split('/')[-1]),
                                 '%s: a versão de %s não bate com o hash do arquivo (mudou o js/? atualize o ?v=)' % (p, caminho))
        self.assertGreaterEqual(achadas, 6)
        idx = (RAIZ / 'index.html').read_text(encoding='utf-8')
        self.assertEqual([s for s, _ in scripts_de(idx)], ['/js/medicao.js', '/js/movimento.js', '/js/config.js', '/js/cadastro.js'], 'o index.html carrega os quatro, com / na frente e ?v=')

    def test_toda_pagina_gerada_carrega_a_medicao_uma_vez(self):
        """Os cinco modelos (artigo, categoria, índice, página e produto) levam o medicao.js com defer e o ?v= do arquivo."""
        r = self.repo(artigos=False)
        for n in range(9):
            r.artigo(*fake(n))
        r.pagina(PSLUG, PAGINA)
        r.pagina(PRSLUG, PRODUTO)
        self.assertEqual(r.gerar().recusas, [])
        tag = '<script src="/js/medicao.js?v=%s" defer></script>' % versao(RAIZ, 'medicao.js')
        geradas = sorted((r.raiz / 'blog').rglob('index.html')) + [r.raiz / PSLUG / 'index.html', r.raiz / PRSLUG / 'index.html']
        self.assertGreaterEqual(len(geradas), 9 + 1 + 5 + 2)
        for p in geradas:
            h = p.read_text(encoding='utf-8')
            self.assertEqual((h.count(tag), h.count('medicao.js')), (1, 1), p.as_posix())

    def test_a_versao_dos_css_bate_com_o_hash_do_arquivo(self):
        """Sem ?v= o GitHub Pages serve o css velho por 600 s, e a janela de cadastro aparece sem estilo (com o campo-isca à mostra)."""
        r = self.repo()
        r.pagina(PRSLUG, PRODUTO)
        self.assertEqual(r.gerar().recusas, [])
        achadas = 0
        for p in [r.raiz / PRSLUG / 'index.html'] + [x for x in self.paginas_html() if x.parent != RAIZ]:
            h = p.read_text(encoding='utf-8')
            self.assertEqual(re.findall(r'<link rel="stylesheet" href="(/css/[^"?]+)[^"]*"', h), [c for c, _ in css_de(h)], '%s: css sem ?v=' % p)
            for caminho, v in css_de(h):
                achadas += 1
                self.assertEqual(v, sha(RAIZ / caminho.lstrip('/'))[:8], '%s: a versão de %s não bate com o hash do arquivo' % (p, caminho))
        self.assertGreaterEqual(achadas, 6)

    def test_o_pular_para_o_conteudo_tem_uma_regra_so_no_site_css(self):
        """O cabeçalho (_modelos/cabecalho.html) é o mesmo em todas as páginas, e todas carregam css/site.css: a regra .pular vive só nele."""
        achadas = [p.name for p in sorted((RAIZ / 'css').glob('*.css')) if '.pular{' in p.read_text(encoding='utf-8')]
        self.assertEqual(achadas, ['site.css'])
        for m in sorted(p for p in (RAIZ / '_modelos').glob('*.html') if p.name not in ('cabecalho.html', 'rodape.html')):
            self.assertIn('<link rel="stylesheet" href="/css/site.css?v=$v_site">', m.read_text(encoding='utf-8'), m.name)

    def test_nenhuma_pagina_declara_em_script_inline_uma_funcao_de_cadastro_js(self):
        """O código do formulário existe uma vez só (PRD 10, 14.5): o que js/cadastro.js declara não se declara de novo num <script> da página."""
        cad = (RAIZ / 'js' / 'cadastro.js').read_text(encoding='utf-8')
        nomes = re.findall(r'^(?:async )?function (\w+)\(', cad, re.M) + re.findall(r'^const (\w+) = (?:async )?(?:\([^)]*\)|\w+) =>', cad, re.M)
        self.assertGreaterEqual(len(nomes), 15)
        r = self.repo()
        r.pagina(PRSLUG, PRODUTO)
        self.assertEqual(r.gerar().recusas, [])
        for p in [r.raiz / PRSLUG / 'index.html'] + self.paginas_html():
            inline = '\n'.join(re.findall(r'<script>(.*?)</script>', p.read_text(encoding='utf-8'), re.S))
            for n in nomes:
                achou = re.search(r'^\s*(?:async\s+)?function\s+%s\s*\(|^\s*(?:const|let|var)\s+%s\s*=' % (re.escape(n), re.escape(n)), inline, re.M)
                self.assertIsNone(achou, '%s declara %s, que já está em js/cadastro.js' % (p, n))


if __name__ == '__main__':
    unittest.main()
