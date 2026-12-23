"""Words that a PreTeXt book loses: text standing directly in <answer>, <solution>, <hint> ... instead of in <p>.
python3 -I places.py REPO_DIR [-v]          one line, tab-separated: book, main files, how found, files, unreadable, answers, solutions, paragraphs,
    places lost on the web, their words, places lost only in the PDF (<statement>), their words, elements
Reads only what the main files reach through xi:include. Nothing is executed; the XML is parsed without external entities."""
import sys, os, re, xml.parsers.expat, collections
DROP = {'answer', 'solution', 'hint', 'introduction', 'conclusion', 'proof', 'argument', 'explanation', 'justification', 'reasoning', 'remark', 'convention', 'note', 'observation', 'warning', 'insight', 'example', 'question', 'problem',
        'exercise', 'task', 'project', 'activity', 'exploration', 'investigation', 'assemblage', 'aside', 'biographical', 'historical', 'blockquote', 'paragraphs'}      # measured with run.sh: lost on the web and (nearly all) in the PDF
PDF = {'statement'}                                                                          # shown on the web, lost in the PDF
ALL = DROP | PDF
INLINE = {'m', 'em', 'q', 'sq', 'alert', 'term', 'foreign', 'c', 'xref', 'url', 'nbsp', 'ndash', 'mdash', 'fn', 'idx', 'me', 'md', 'men', 'mdn', 'pubtitle', 'articletitle', 'init', 'abbr', 'acro', 'delete', 'insert', 'stale', 'ellipsis', 'quantity', 'degree', 'times', 'today', 'latex', 'tex', 'pretext', 'notation'}
SKIP = {'webwork', 'stack', 'myopenmath', 'program', 'sage', 'interactive', 'latex-image', 'pre', 'title', 'docinfo'}      # other rules inside
class F:                                                                                     # one file
    def __init__(s, path):
        s.ok = True; s.inc = []; s.root = None; s.kids = set(); s.hits = []; st = []; s.n = collections.Counter()
        p = xml.parsers.expat.ParserCreate(); p.UseForeignDTD(True)
        def start(n, a):
            l = n.split(':')[-1]
            if s.root is None: s.root = l
            elif len(st) == 1: s.kids.add(l)
            if n.endswith('include') and 'href' in a and a.get('parse') != 'text': s.inc.append(a['href'])
            if st and l in INLINE and st[-1][0] in ALL: st[-1][2].append(' . ')
            st.append((l, p.CurrentLineNumber, [])); s.n[l] += 1
        def end(n):
            l, line, t = st.pop(); w = re.findall(r'[^\W\d_]{2,}', ''.join(t))
            if l in ALL and w and not any(x[0] in SKIP for x in st): s.hits.append((l, line, len(w), re.sub(r'\s+', ' ', ''.join(t)).strip()[:110]))
        def data(d):
            if st and st[-1][0] in ALL: st[-1][2].append(d)
        p.StartElementHandler, p.EndElementHandler, p.CharacterDataHandler = start, end, data; p.ExternalEntityRefHandler = lambda *a: 1; p.SkippedEntityHandler = lambda *a: None
        try: p.Parse(open(path, 'rb').read(), True)
        except Exception as e: s.ok = False; s.err = str(e)
def book(d):
    M = {}
    def get(f):
        if f not in M: M[f] = F(f)
        return M[f]
    allf = [os.path.join(r, f) for r, ds, fs in os.walk(d) if '/.git' not in r for f in fs if f.endswith(('.ptx', '.xml')) and os.path.getsize(os.path.join(r, f)) < 2e7 and not os.path.islink(os.path.join(r, f))]
    mains = [f for f in allf if (b'<pretext' in (h := open(f, 'rb').read()) or b'<mathbook' in h) and get(f).root in ('pretext', 'mathbook')]
    pr = os.path.join(d, 'project.ptx'); how = 'all main files'
    if os.path.isfile(pr):                                                                   # the main file that the project names, if it can be found
        t = re.sub(r'<!--.*?-->', '', open(pr, encoding='utf-8', errors='replace').read(), flags=re.S); g = re.search(r'<project\b[^>]*\bsource="([^"]*)"', t); g = g[1] if g else 'source'
        c = [os.path.normpath(os.path.join(d, x)) for y in re.findall(r'<target\b[^>]*\bsource="([^"]*)"', t) + ['main.ptx'] for x in (os.path.join(g, y), y)] + [os.path.normpath(os.path.join(d, x.strip())) for x in re.findall(r'<source>([^<]*)</source>', t)]
        c = [f for f in mains if os.path.normpath(f) in c]
        if c: mains = c; how = 'project.ptx'
    seen = set(); bad = []
    def walk(f):
        f = os.path.realpath(f)
        if f in seen or not f.startswith(os.path.realpath(d) + os.sep): return
        if not os.path.isfile(f): return
        seen.add(f); x = get(f)
        if not x.ok: bad.append((f, x.err))
        for h in x.inc: walk(os.path.join(os.path.dirname(f), h))
    for m in mains: walk(m)
    return how, mains, seen, bad, [(os.path.relpath(f, os.path.realpath(d)),) + h for f in sorted(seen) for h in get(f).hits], sum((get(f).n for f in seen), collections.Counter())
if __name__ == '__main__':
    how, mains, seen, bad, hits, n = book(sys.argv[1]); hits = [h for h in hits if '\\begin{' not in h[4]]; web = [h for h in hits if h[1] in DROP]; pdf = [h for h in hits if h[1] in PDF]; by = collections.Counter(h[1] for h in web)
    print(os.path.basename(sys.argv[1].rstrip('/')), len(mains), how, len(seen), len(bad), n['answer'], n['solution'], n['p'], len(web), sum(h[3] for h in web), len(pdf), sum(h[3] for h in pdf), ' '.join('%s:%d' % k for k in by.most_common()), sep='\t')
    if '-v' in sys.argv:
        for h in hits: print('   %s:%d <%s> %d words: %s' % (h[0], h[2], h[1], h[3], h[4]))
        for b in bad: print('   unreadable', *b)
