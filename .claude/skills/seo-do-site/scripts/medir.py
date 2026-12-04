"""Mede o cabeçalho e o corpo de cada artigo e página contra as faixas de tamanho do site.

O gerador (_ferramentas/gerar_blog.py) confere a forma e as regras T1 a T7, mas só a página própria tem as faixas de tamanho
conferidas por ele. Para o artigo, este script é o único lugar que confere título, resumo, resposta, perguntas e palavras.

Uso:  python -X utf8 .claude/skills/seo-do-site/scripts/medir.py [arquivo.md ...]
Sem argumento, mede tudo o que há em _artigos/ e _paginas/. Sai com código 1 se algo ficou fora da faixa.
"""
import re
import sys
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[4]
palavras = lambda s: len(str(s).split())

# campo: (mínimo, máximo, o que mede); o mesmo vale para a resposta de cada pergunta
ARTIGO = {'titulo': (20, 60), 'resumo': (120, 155), 'capa_alt': (90, 125)}
PAGINA = {'titulo': (20, 60), 'trilha': (3, 30), 'descricao': (120, 160)}
# página de produto (modelo: produto): palavras escritas na página, com as respostas das perguntas. A faixa de cada uma é a do PRD; o gerador não a confere.
PRODUTO = (200, 750)
PRODUTO_POR_SLUG = {'assinatura': (350, 650), 'consultoria-global': (350, 1200), 'jovem-2050': (200, 400)}


def palavras_do_produto(h, corpo):
    """Abertura, seções (título e texto), pontos, cadastro e respostas das perguntas. Não conta o cabeçalho (selo, botão, H1) nem o desenho do método."""
    n = sum(palavras(p['resposta']) for p in h.get('perguntas') or [])
    for nome, b in re.findall(r'```(\w+)\n(.*?)```', corpo, re.S):
        d = yaml.safe_load(b) or {}
        if nome == 'pontos':
            n += sum(palavras(i.get('nome', '')) + palavras(i.get('texto', '')) for i in d)
        elif nome in ('abertura', 'cadastro'):
            n += sum(palavras(v) for v in d.values())
    sem_blocos = re.sub(r'```.*?```', '', corpo, flags=re.S)
    return n + palavras(re.sub(r'(?m)^## |\{(?:papel|tinta)\}|\|', '', sem_blocos))


def medir(arq):
    erros = []
    texto = arq.read_text(encoding='utf-8-sig').replace('\r\n', '\n')
    m = re.match(r'---\n(.*?)\n---\n(.*)', texto, re.S)
    if not m:
        return ['o cabeçalho YAML não abre']
    h, corpo = yaml.safe_load(m.group(1)), m.group(2)
    pagina = arq.parent.name == '_paginas'
    produto = pagina and h.get('modelo') == 'produto'   # produto não tem resposta nem as regras de pergunta do artigo

    def faixa(nome, valor, lo, hi, unidade='caracteres'):
        n = palavras(valor) if unidade == 'palavras' else len(str(valor))
        if not lo <= n <= hi:
            erros.append('%s tem %d %s, e a faixa é de %d a %d' % (nome, n, unidade, lo, hi))

    for campo, (lo, hi) in (PAGINA if pagina else ARTIGO).items():
        faixa(campo, h.get(campo, ''), lo, hi)
    if not produto:
        faixa('resposta', h.get('resposta', ''), 40, 60, 'palavras')
    if h.get('mudanca'):
        faixa('mudanca', h['mudanca'], 1, 140)
    if not pagina:
        faixa('numero', h.get('numero', 'x'), 1, 24)
        if h.get('slug') and len(h['slug']) > 60:
            erros.append('slug passa de 60 caracteres')
    perguntas = h.get('perguntas') or []
    if perguntas and not 3 <= len(perguntas) <= 6:
        erros.append('perguntas: são %d, e o certo é nenhuma ou de 3 a 6' % len(perguntas))
    for i, p in enumerate(perguntas, 1):
        if not p['pergunta'].strip().endswith('?') or len(p['pergunta']) > 120:
            erros.append('pergunta %d precisa terminar em ? e ter até 120 caracteres' % i)
        if produto:
            continue
        faixa('resposta da pergunta %d' % i, p['resposta'], 15, 80, 'palavras')
        frases = len(re.findall(r'[.!?](?:\s|$)', p['resposta'].strip()))
        if not 1 <= frases <= 3:
            erros.append('resposta da pergunta %d tem %d frases, e o certo é de 1 a 3' % (i, frases))
    if produto:
        lo, hi = PRODUTO_POR_SLUG.get(h.get('slug'), PRODUTO)
        n = palavras_do_produto(h, corpo)
        if not lo <= n <= hi:
            erros.append('o texto da página tem %d palavras, e a página de produto pede de %d a %d' % (n, lo, hi))
    if not pagina:
        sem_blocos = re.sub(r'```.*?```', '', corpo, flags=re.S)
        total = palavras(h['resposta']) + sum(palavras(p['resposta']) for p in perguntas) + palavras(sem_blocos)
        lo, hi = (600, 900) if h.get('tipo') == 'pergunta' else (900, 1800)
        if not lo - 15 <= total <= hi + 15:   # o gerador conta um pouco diferente: margem de 15 palavras
            erros.append('o texto tem cerca de %d palavras, e o tipo %s pede de %d a %d' % (total, h.get('tipo'), lo, hi))
        if len(re.findall(r'(?m)^## ', corpo)) < 4:
            erros.append('o artigo precisa de pelo menos quatro seções ##')
        for bloco, campo, lo, hi in (('acao', 'frase', 20, 90), ('rivool', 'texto', 40, 300)):
            for b in re.findall(r'```%s\n(.*?)```' % bloco, corpo, re.S):
                v = (yaml.safe_load(b) or {}).get(campo, '')
                if not lo <= len(str(v)) <= hi:
                    erros.append('o bloco %s tem %d caracteres, e a faixa é de %d a %d' % (bloco, len(str(v)), lo, hi))
    return erros


def main():
    alvos = [Path(a) for a in sys.argv[1:]] or sorted(list((RAIZ / '_artigos').glob('*.md')) + list((RAIZ / '_paginas').glob('*.md')))
    falhou = False
    for arq in alvos:
        erros = medir(arq)
        falhou |= bool(erros)
        print(('FALHOU ' if erros else 'ok     ') + arq.name + ''.join('\n    ' + e for e in erros))
    sys.exit(1 if falhou else 0)


if __name__ == '__main__':
    main()
