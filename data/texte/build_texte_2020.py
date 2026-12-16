"""Verwaltungstexte HH 2020 -> data/texte/texte_2020.jsonl (Schema: data/texte/README_2020.md).
Aufruf aus dem Repo-Root: python3 -I data/texte/build_texte_2020.py  (Laufzeit ca. 5 Minuten)
"""
import json, re, sys
import pdfplumber
def pages(path):
    with pdfplumber.open(path) as pdf:
        return [{"seite": i, "text": pg.extract_text() or ""} for i, pg in enumerate(pdf.pages, 1)]
plan = pages('raw/pdf/2020_Beschluss_HH-Plan.pdf')
for p in plan: p['text']=p['text'].replace('\u00ad','-')
nt = pages('raw/pdf/2020_NT1_Haushaltsplan.pdf')
out = []
def rec(dok, pdf, seite, ebene, abschnitt, ueb, text, th=None, budget=None, amt=None, pnr=None, pname=None):
    text = text.strip()
    if not text: return
    out.append({"jahr":2020,"dokument":dok,"quelle_pdf":pdf,"seite":seite,"ebene":ebene,"th":th,"budget":budget,"amt":amt,
                "produkt_nr":pnr,"produkt_name":pname,"abschnitt":abschnitt,"ueberschrift":ueb,"text":text})

def strip_pnum(lines):
    while lines and lines[-1].strip()=='' : lines.pop()
    if lines and re.fullmatch(r'\s*\d{1,3}\s*', lines[-1]): lines.pop()
    if lines and re.fullmatch(r'\s*\d{1,3}\s*', lines[0]): lines.pop(0)
    return lines

MON='Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember'
HEAD = re.compile(r'^(?:\s*)?([IVX]+\.\s+[A-ZÄÖÜ][a-zäöü].{2,90}|Teilbudget \d+\s*[–-].*|(?:Produkt )?\d{5}\s*[–-]\s*[A-ZÄÖÜ].{2,90})$')
def vorbericht(pages, dok, pdf, first, last, start_head):
    cur = start_head
    ctx=dict(th=None,budget=None,pnr=None,pname=None)
    for p in pages[first-1:last]:
        lines = strip_pnum(p['text'].split('\n'))
        buf=[]
        def flush():
            if buf: rec(dok,pdf,p['seite'],'Vorbericht', abschn(cur), cur, '\n'.join(buf), th=ctx['th'], budget=ctx['budget'], pnr=ctx['pnr'], pname=ctx['pname'])
        for ln in lines:
            s=ln.strip()
            if HEAD.match(s) and len(s)<120 and not re.search(r'\d,\d',s):
                s=s.lstrip('\uf0d8 ')
                flush(); buf=[]; cur=s
                mb=re.match(r'Teilbudget (\d+)\s*[–-]\s*(.*)',s)
                if mb: ctx.update(th=f"{int(mb.group(1)):02d}", budget=s, pnr=None, pname=None)
                elif re.match(r'[IVX]+\.',s): ctx.update(th=None,budget=None,pnr=None,pname=None)
                mpr=re.match(r'(?:Produkt )?(\d{5})\s*[–-]\s*(.*)',s)
                if mpr and ctx['th']: ctx.update(pnr=mpr.group(1), pname=mpr.group(2).strip())
            else: buf.append(ln.rstrip())
        flush()
def abschn(h):
    if re.search(r'Investition', h): return 'Investitionen'
    if re.search(r'Personal|Stellen', h): return 'Personal'
    return 'Erlaeuterung'

# ---- Plan: Teil I
def find(pages, pat, start=1):
    for p in pages[start-1:]:
        if re.search(pat, p['text']): return p['seite']
PDF='2020_Beschluss_HH-Plan.pdf'
vb = 19  # lt. Inhaltsverzeichnis S. 3: Vorbericht S. 19-66 (PDF-Seite = gedruckte Seite in Teil I)
an1 = 67
print('Vorbericht', vb, 'bis', an1-1, file=sys.stderr)
# Teil I vor dem Vorbericht (Überblick, Satzung, Budgetierungsrichtlinie, Abkürzungen)
for p in plan[2:vb-1]:
    t='\n'.join(strip_pnum(p['text'].split('\n')))
    if 'Inhaltsverzeichnis' in t[:200]: continue
    first=next((l.strip() for l in t.split('\n') if l.strip()), '')
    rec('Plan',PDF,p['seite'],'Vorbericht','Sonstiges',first[:120],t)
vorbericht(plan,'Plan',PDF,vb,an1-1,'Vorbericht zum Haushaltsplan 2020')

# ---- Plan: Teil II Budgets und Produkte
SECT = [(r'Produktverantwortlich?e?.*|Produktverantwortung.*','Personal'),(r'Produktbeschreibung','Beschreibung'),(r'Auftragsgrundlagen?','Auftragsgrundlage'),
        (r'Rechtsbindungsgrad','Rechtsbindung'),(r'Zielgruppen?','Sonstiges'),(r'Ziele','Ziele'),(r'Erläuterungen?','Erlaeuterung'),
        (r'Kennzahlen.*','Kennzahlen'),(r'Leistungen','Sonstiges'),(r'Sonstiges','Sonstiges')]
SECTRE=[(re.compile(r'^\s*'+a+r'\s*$'),b) for a,b in SECT]
stats={'budget':0,'produkte':set(),'skip':0}
cur_budget=None; cur_th=None; last={}
for p in plan[an1:]:
    t=p['text']; lines=strip_pnum(t.split('\n'))
    m=re.match(r'\s*Budget (\d+) (.+)', '\n'.join(lines[:1]))
    if m and 'Produktgruppe' in t:
        name=m.group(2).strip()
        # Folgezeile gehört ggf. zum Namen
        if len(lines)>1 and not lines[1].startswith('Produktgruppe'): name+=' '+lines[1].strip()
        cur_budget=f"Budget {m.group(1)} {name}"; cur_th=f"{int(m.group(1)):02d}"
        rec('Plan',PDF,p['seite'],'Budget','Beschreibung',cur_budget,'\n'.join(lines),th=cur_th,budget=cur_budget); stats['budget']+=1; continue
    if cur_budget and lines and lines[0].startswith('Produktgruppe') and 'Produkt' in t and 'Teilergebnisplan' not in t:
        rec('Plan',PDF,p['seite'],'Budget','Beschreibung',cur_budget+' (Forts.)','\n'.join(lines),th=cur_th,budget=cur_budget); continue
    mp=re.search(r'^Produkt (\d{2})-(\d{5})\s+(?:B\d{2}\s+)?(.*)$', t, re.M)
    if not mp: continue
    i=next(k for k,l in enumerate(lines) if l.startswith('Produkt '+mp.group(1)+'-'+mp.group(2)))
    mth=re.search(r'^Teilhaushalt (\d{2}) (.+?)(?:\s*<DOKMAPKEY\d+>)?$', t, re.M)
    pname=mp.group(3).strip()
    body=lines[i+1:]
    head='\n'.join(body[:12])
    if re.search(r'Aufwandsarten|Auszahlungsarten|Einzahlungs|Teilfinanzplan', head):
        stats['skip']+=1; continue
    th=mp.group(1); pnr=mp.group(2)
    nb=[l for l in body if l.strip()]
    if len(nb)>1 and re.match(r'Produktverantwort',nb[1].strip()) and not re.match(r'Produktverantwort',nb[0].strip()):
        pname=(pname+' '+nb[0].strip()).replace('- ','-') if pname.endswith('-') else pname+' '+nb[0].strip(); body=body[body.index(nb[0])+1:]
    budget=cur_budget if cur_th==th else (f"Teilhaushalt {th} {mth.group(2).strip()}" if mth else None)
    stats['produkte'].add(pnr)
    sec,ueb,buf=(last['sec'],last['ueb']+' (Forts.)',[]) if last.get('pnr')==pnr else ('Sonstiges','(ohne Überschrift)',[])
    def fl():
        if buf: rec('Plan',PDF,p['seite'],'Produkt',sec,ueb,'\n'.join(buf),th=th,budget=budget,pnr=pnr,pname=pname)
    for ln in body:
        s=ln.strip(); hit=None
        for rx,ab in SECTRE:
            if rx.match(s): hit=ab; break
        if s.startswith('Kennzahlen') and len(s)<60: hit='Kennzahlen'
        if hit:
            fl(); buf=[]; sec=hit; ueb=s
        else: buf.append(ln.rstrip())
    fl()
    last.update(pnr=pnr,sec=sec,ueb=ueb.replace(' (Forts.)',''))
print('Budgetseiten',stats['budget'],'Produkte',len(stats['produkte']),'Zahlenseiten übersprungen',stats['skip'],file=sys.stderr)

# ---- Nachtrag 1
PDF2='2020_NT1_Haushaltsplan.pdf'
vb2=find(nt, r'Vorbericht\s*\n\s*zum 1\. Nachtragshaushaltsplan')
cur=None; ntb={'b':None}
for p in nt[vb2-1:]:
    if p['seite']>40: break
    if not p['text'].strip() or re.match(r'\s*\d*\s*$', p['text']): continue
    if not re.search(r'[a-zäöü]{4} [a-zäöü]{3}', p['text']): continue
    lines=strip_pnum(p['text'].split('\n'))
    buf=[]
    def fl2():
        if buf:
            mb=re.match(r'Teilbudget (\d+)\s*[–-]\s*(.*)',cur or '')
            mam=re.match(r'(\d{2}-\d)\s*[–-]?\s*(.*)',cur or '')
            th = f"{int(mb.group(1)):02d}" if mb else (mam.group(1)[:2] if mam else None)
            if mb: ntb['b']=cur
            rec('Nachtrag',PDF2,p['seite'],'Amt' if mam else ('Budget' if mb else 'Vorbericht'),'Erlaeuterung',cur or 'Vorbericht zum 1. Nachtragshaushaltsplan 2020','\n'.join(buf),
                th=th, budget=(cur if mb else (ntb['b'] if mam and ntb['b'] and ntb['b'].startswith('Teilbudget '+str(int(th))+' ') else None)), amt=(cur if mam else None))
    for ln in lines:
        s=ln.strip()
        if re.match(r'^(Teilbudget \d+\s*[–-].*|\d{2}-\d\s*[–-]?\s*[A-ZÄÖÜ].{2,60}|[IVX]+\.\s+\S.{0,90}|[IVX]+\.\s+[A-ZÄÖÜ][^\d]{2,90})$', s) and not re.search(r'\d,\d',s):
            fl2(); buf=[]; cur=s
        else: buf.append(ln.rstrip())
    fl2()
# Budgetseiten NT
for p in nt[40:]:
    lines=strip_pnum(p['text'].split('\n'))
    m=re.match(r'\s*Budget (\d+) (.+)', lines[0] if lines else '')
    if (m and 'Produktgruppe' in p['text']):
        cb=f"Budget {m.group(1)} {m.group(2).strip()}"; ct=f"{int(m.group(1)):02d}"
        rec('Nachtrag',PDF2,p['seite'],'Budget','Beschreibung',cb,'\n'.join(lines),th=ct,budget=cb)
    elif lines and lines[0].startswith('Produktgruppe'):
        rec('Nachtrag',PDF2,p['seite'],'Budget','Beschreibung',cb+' (Forts.)','\n'.join(lines),th=ct,budget=cb)
# ---------------------------------------------------------------------------
# Teil B: Tabellen und Abbildungen im Textteil (Folgeauftrag 16.12.2026)
# ---------------------------------------------------------------------------
import subprocess, collections
import collections
# Spaltentext (pdftotext -layout) -> Markdown-Tabelle über Zeichenpositionen
AMT_L = re.compile(r'^(?:VE\s?)?(?:-?\s?\d{1,3}(?:\.\d{3})+(?:,\d+)?|-?\s?\d{1,3}(?:,\d+)?|-?\s?\d+,\d+)$|^-$')
HEADKW = re.compile(r'(?<![\d.,/:-])(19|20)\d\d(?![\d.,/:-])')
HEADKW2 = re.compile(r'Plan|Nachtrag|Finanzplan|Ergebnis|Ansatz|Sach-|konto|Differenz|Erhöhung|Minderung|Veränderung|Bezeichnung|Produkt|Objekt|Projekt|Kostenträger|Maßnahmen|Bemerkung|Erläuterung|SK\b|NT\b|in T?EUR')
def lay_cells(line):
    line = re.sub(r'\bVE\s+(?=-?\d)', 'VE ', line)        # „VE   64,0“ -> ein Betrag mit Kennzeichen VE
    cells = []
    for m in re.finditer(r'\S+(?: \S+)*', line):
        t, a, b = m.group(), m.start(), m.end()
        m2 = re.match(r'^(.*\S) (-?\d{1,3}(?:\.\d{3})*,\d+)$', t)
        m3 = re.match(r'^(-?\d{1,3}(?:\.\d{3})*(?:,\d+)?) (.*[A-Za-zÄÖÜäöü].*)$', t)
        toks = t.split(' ')
        j_ = 0; mt = []
        while j_ < len(toks):
            if toks[j_] == 'VE' and j_ + 1 < len(toks): mt.append('VE ' + toks[j_ + 1]); j_ += 2
            else: mt.append(toks[j_]); j_ += 1
        toks = mt
        if len(toks) > 1 and all(AMT_L.match(x) for x in toks) and not any(x == '-' for x in toks):
            pos = a
            for x in toks:
                cells.append((x, pos, pos + len(x))); pos += len(x) + 1
            continue
        if m3:
            cells.append((m3.group(1), a, a + len(m3.group(1))))
            cells.append((m3.group(2), b - len(m3.group(2)), b))
        elif m2 and not AMT_L.match(t):
            cells.append((m2.group(1), a, a + len(m2.group(1))))
            cells.append((m2.group(2), b - len(m2.group(2)), b))
        else: cells.append((t, a, b))
    return cells
def is_lamt(t): return bool(AMT_L.match(t)) and not re.match(r'^(19|20)\d\d$', t)

LAST_HEAD = [None]
def layout_md(txt, reuse=True):
    """Gibt (ueberschrift, markdown) zurück oder None, wenn Beträge nicht eindeutig Spalten zuzuordnen sind."""
    lines = [l.rstrip() for l in txt.replace('\f', '').split('\n')]
    while lines and not lines[-1].strip(): lines.pop()
    if lines and re.fullmatch(r'\s*\d{1,3}\s*', lines[-1]): lines.pop()      # Seitenzahl
    while lines and not lines[0].strip(): lines.pop(0)
    if not lines: return None
    if not re.search(r'Anlage|in T?EUR|Haushaltsplan|Investition|Erhaltungsaufwand|Zuweisungen|Tabelle', lines[0]):   # Folgeseite ohne Titelzeile
        title, body = '', lines
    else:
        title = re.sub(r'\s{2,}', ' – ', lines[0].strip()); body = lines[1:]
    cl = [lay_cells(l) for l in body]
    amt_lines = [i for i, c in enumerate(cl) if sum(is_lamt(t) and t != '-' for t, a, b in c) >= 1]
    if not amt_lines: return None
    amts = {i: [(t, a, b) for t, a, b in cl[i] if is_lamt(t)] for i in amt_lines}
    cnt = collections.Counter(len(v) for v in amts.values())
    nmax = max([n for n, k in cnt.items() if k >= 2] or [max(cnt)])
    ref = [v for v in amts.values() if len(v) == nmax]
    ncols = [sum((a + b) / 2 for t, a, b in [v[q] for v in ref]) / len(ref) for q in range(nmax)]
    width = max([b - a for v in amts.values() for t, a, b in v] + [4])
    def assign(v):
        """monotone Zuordnung der Beträge einer Zeile zu den Zahlenspalten (minimaler Abstand)"""
        n, m = len(v), len(ncols)
        if n > m: return None
        import functools
        @functools.lru_cache(None)
        def best(i, j):
            if i == n: return (0, ())
            if m - j < n - i: return (1e9, ())
            c1, p1 = best(i + 1, j + 1); c1 += abs((v[i][1] + v[i][2]) / 2 - ncols[j])
            c2, p2 = best(i, j + 1)
            return (c1, (j,) + p1) if c1 <= c2 else (c2, p2)
        c, p = best(0, 0)
        if any(abs((v[i][1] + v[i][2]) / 2 - ncols[p[i]]) > width + 6 for i in range(n)): return None
        return p
    amap = {}
    for i, v in amts.items():
        p = assign(v)
        if p is None: return None
        amap[i] = {(a, b): j for (t, a, b), j in zip(v, p)}
    nmin_start = min(a for v in amts.values() for t, a, b in v)
    nmax_end = max(b for v in amts.values() for t, a, b in v)
    first_amt = amt_lines[0]
    noamt = lambda i: not any(is_lamt(t) and t != '-' for t, a, b in cl[i])
    head_idx = [i for i in range(0, first_amt) if HEADKW.search(body[i]) and i >= first_amt - 7 and noamt(i)]
    if head_idx:   # Kopf = Jahreszeilen plus angrenzende Kopfwort-Zeilen davor/danach (Leerzeilen erlaubt)
        st = head_idx[0]
        k = st - 1
        while k >= 0 and st - k <= 3:
            if body[k].strip():
                if HEADKW2.search(body[k]) and noamt(k): st = k
                else: break
            k -= 1
        blk = [st]
        for i in range(st + 1, first_amt):
            if not body[i].strip() or i in head_idx or (HEADKW2.search(body[i]) and noamt(i) and i < head_idx[-1] + 2): blk.append(i)
            else: break
        head_idx = [i for i in blk if body[i].strip()]
        head_end = blk[-1] + 1
    if not head_idx and not reuse:   # Vorbericht-Tabelle ohne Jahreszeile: nächste Zeile mit >= 3 Textzellen über dem ersten Betrag
        k = first_amt - 1
        while k >= 0 and not body[k].strip(): k -= 1
        if k >= 0 and noamt(k) and len(cl[k]) >= 3: head_idx = [k]; head_end = k + 1
    hstart = head_idx[0] if head_idx else first_amt
    # Textspalten: Startpositionen der Textzellen links und rechts des Zahlenblocks
    tstarts = sorted(a for i in range(hstart, len(cl)) for t, a, b in cl[i] if not is_lamt(t) and (b <= nmin_start + 1 or a >= nmax_end - 1))
    tcols = []
    for s in tstarts:
        if tcols and s - tcols[-1][-1] <= 2: tcols[-1].append(s)
        else: tcols.append([s])
    tcols = [min(c) for c in tcols if len(c) >= 2] or [0]
    left_t = [s for s in tcols if s < nmin_start]
    rs = [a for i in range(hstart, len(cl)) for t, a, b in cl[i] if not is_lamt(t) and (a >= nmax_end - 1 or (i in amts and a > ncols[-1]))]
    right_t = [min(rs)] if rs else []
    if not left_t: left_t = [0]
    K = len(left_t) + len(ncols) + len(right_t[:1])
    def col_of(t, a, b, head=False):
        if not is_lamt(t) and not head and right_t and a > ncols[-1]: return K - 1
        if is_lamt(t) or (a < nmax_end and b > nmin_start):
            j = min(range(len(ncols)), key=lambda q: abs(ncols[q] - (a + b) / 2))
            return len(left_t) + j
        if a >= nmax_end - 1 and right_t: return K - 1
        cand = [q for q, s in enumerate(left_t) if s <= a + 1]
        return cand[-1] if cand else 0
    # Kopf
    if head_idx:
        head = [''] * K
        for i in head_idx:
            for t, a, b in cl[i]:
                if a < nmax_end and b > nmin_start:      # im Zahlenblock wortweise zuordnen
                    for m in re.finditer(r'\S+', t):
                        j = col_of(m.group(), a + m.start(), a + m.end(), head=True)
                        head[j] = (head[j] + ' ' + m.group()).strip()
                    continue
                j = col_of(t, a, b, head=True)
                head[j] = (head[j] + ' ' + t).strip()
        LAST_HEAD[0] = (len(ncols), len(left_t), len(right_t[:1]), head)
    elif reuse and LAST_HEAD[0] and LAST_HEAD[0][:3] == (len(ncols), len(left_t), len(right_t[:1])):
        head = LAST_HEAD[0][3]
    elif reuse and LAST_HEAD[0] and LAST_HEAD[0][0] == len(ncols):
        # Fortsetzungsseite mit anderer Zahl an Textspalten: Zahlen- und Erläuterungskopf der Anlage übernehmen
        n0, l0, r0, h0 = LAST_HEAD[0]
        lh = h0[:l0]; nh = h0[l0:l0 + n0]; rh = h0[l0 + n0:]
        lh = (lh + [''] * len(left_t))[:len(left_t)] if len(left_t) >= len(lh) else [' / '.join(x for x in lh if x)] + [''] * (len(left_t) - 1)
        head = lh + nh + ((rh or ['Maßnahmen'])[:1] if right_t else [])
    else:
        head = ['Text %d' % (q + 1) for q in range(len(left_t))] + ['Spalte %d' % (q + 1) for q in range(len(ncols))] + (['Erläuterung'] if right_t else [])
    rows = {}
    extra = {}
    for i in amt_lines:
        r = [''] * K
        side = [''] * K
        for t, a, b in cl[i]:
            j = len(left_t) + amap[i][(a, b)] if is_lamt(t) else col_of(t, a, b)
            if is_lamt(t) and r[j]: return None           # zwei Beträge in einer Spalte -> nicht eindeutig
            if not is_lamt(t) and len(left_t) <= j < len(left_t) + len(ncols):
                side[j] = (side[j] + ' ' + t).strip(); continue   # Text im Zahlenbereich (z. B. Legende Plan S. 7): eigene Zeile darunter
            r[j] = (r[j] + ' ' + t).strip()
        rows[i] = r
        if any(side): extra[i + 0.5] = side
    order = []   # (zeilenindex, row) inkl. eigener Gliederungszeilen
    for i in range(first_amt + 0, len(cl)):
        if i in rows or not cl[i]: continue
        if i < hstart: continue
        if i < first_amt: continue
        nxt = next((k for k in amt_lines if k > i), None); prv = next((k for k in reversed(amt_lines) if k < i), None)
        if nxt is None and prv is not None and not any(is_lamt(t) for t, a, b in cl[i]) and (i - prv > 1 or not (right_t and any(col_of(*c) == K - 1 for c in cl[i]))):   # Text unter der Tabelle (Legende, Fußnote): eigene Zeile
            e = [''] * K
            for t, a, b in cl[i]:
                j = col_of(t, a, b)
                e[j] = (e[j] + ' ' + t).strip()
            extra[i] = e; continue
        for t, a, b in cl[i]:
            j = col_of(t, a, b)
            if j is None: return None
            if is_lamt(t): return None
            if right_t and j == K - 1:
                dn = (nxt - i) if nxt is not None else 99; dp = (i - prv) if prv is not None else 99
                tgt = prv if dp <= dn else nxt
                if tgt is None: tgt = nxt
                pre = tgt > i
            else:
                if j == 0 and nxt is not None and rows[nxt][0] and (nxt - i) >= 1 and all(col_of(*c) == 0 for c in cl[i]):
                    extra.setdefault(i, [''] * K); extra[i][j] = (extra[i][j] + ' ' + t).strip(); continue
                tgt = nxt if nxt is not None else prv; pre = tgt > i
            r = rows[tgt]
            r[j] = (t + ' ' + r[j]).strip() if pre else (r[j] + ' ' + t).strip()
    # Text vor dem ersten Betrag ohne Kopf: Gliederungszeilen
    for i in range(head_end if head_idx else 0, first_amt):
        if cl[i]:
            e = [''] * K
            for t, a, b in cl[i]:
                j = col_of(t, a, b); 
                if j is None or is_lamt(t): return None
                e[j] = (e[j] + ' ' + t).strip()
            extra[i] = e
    allrows = sorted(list(rows.items()) + list(extra.items()))
    fmt = lambda r: '| ' + ' | '.join(c.replace('|', '/') for c in r) + ' |'
    md = [fmt(head), '|' + '---|' * K] + [fmt(r) for i, r in allrows]
    return title, '\n'.join(md)

AMT_CHK = re.compile(r'(?<![\d.-])-?\d{1,3}(?:\.\d{3})+(?:,\d+)?(?![\d.])|(?<![\d.])-?\d+,\d+')
CODEBLOCK = []   # (dokument, seite, ueberschrift) – Tabellen, die als Spaltentext bleiben
def layout_or_none(txt, reuse=True):
    res = layout_md(txt, reuse)
    if res is None: return None
    if sorted(AMT_CHK.findall(txt)) != sorted(AMT_CHK.findall(res[1])): return None   # jeder Betrag genau einmal
    return res
AMT = re.compile(r'^-?\d{1,3}(?:\.\d{3})+(?:,\d+)?$|^-?\d+,\d+$|^-?\d+$')
def is_amt(t): return bool(AMT.match(t)) and not re.match(r'^(19|20)\d\d$', t)

UNSICHER = [False]
def explode_row(r):
    """Zellen mit mehreren untereinander gedruckten Beträgen auf eigene Zeilen verteilen (ein Betrag je Zelle)."""
    cells = []
    for c in r:
        ls = []
        for l in (c or '').split('\n'):
            l = l.strip()
            if not l: continue
            if ls and ls[-1].endswith('-') and not is_amt(l) and not is_amt(ls[-1]): ls[-1] = ls[-1] + ' ' + l   # umbrochene Bezeichnung
            else: ls.append(l)
        cells.append(ls)
    # Beträge in einer Zeile mit Leerzeichen getrennt -> einzeln
    split = []
    for c in cells:
        out_c = []
        for l in c:
            toks = l.split()
            if len(toks) > 1 and all(is_amt(t) for t in toks): out_c += toks
            else: out_c.append(l)
        split.append(out_c)
    k = max([sum(is_amt(l) for l in c) for c in split] + [1])
    if k < 2: return [[re.sub(r'\s+', ' ', ' '.join(c)) for c in cells]]
    rows_ = [[''] * len(split) for _ in range(k)]
    for j, c in enumerate(split):
        if c and not all(is_amt(l) for l in c) and len(c) not in (1, k, k + 1) and any(is_amt(l) for q in split for l in q):
            UNSICHER[0] = True
        if len(c) >= k:          # von unten zuordnen, überzählige obere Zeilen in die erste Zeile
            head_, tail = c[:len(c) - k + 1], c[len(c) - k + 1:]
            vals = [' '.join(head_)] + tail
        else:
            vals = c + [''] * (k - len(c)) if all(is_amt(l) for l in c) else [' '.join(c)] + [''] * (k - 1)
        for i in range(k): rows_[i][j] = vals[i]
    return rows_

def md_check(md):
    # Ziel P: höchstens ein Betrag je Zelle, keine verwaisten Einzelwerte
    for l in md.split('\n')[2:]:
        cs = [c.strip() for c in l.strip('|').split('|')]
        if any(len(re.findall(r'-?\d{1,3}(?:\.\d{3})+(?:,\d+)?|-?\d+,\d+', c)) > 1 for c in cs): return False
        f = [c for c in cs if c]
        if len(f) == 1 and is_amt(f[0]) and len(cs) > 2: return False
    return True

def md_table(rows):
    # Rahmenzelle, die den ganzen Tabellentext noch einmal enthält (Plan S. 7), weglassen
    rows = [r for r in rows if not (sum(1 for c in r if c) == 1 and len(next(c for c in r if c)) > 300)]
    rows = [x for r in rows for x in explode_row(r)]
    rows = [[re.sub(r'\s+', ' ', c).strip().replace('|', '/') for c in r] for r in rows]
    # Betrag + Beschriftung in einer Zelle (Plan S. 7: Legende neben der Summenzeile): Beschriftung in eine eigene Zeile darunter
    out_rows = []
    for r in rows:
        side = [''] * len(r)
        for j, c in enumerate(r):
            m = re.match(r'^(-?\d{1,3}(?:\.\d{3})*(?:,\d+)?) ([A-Za-zÄÖÜäöü].*)$', c)
            if m: r[j] = m.group(1); side[j] = m.group(2)
        out_rows.append(r)
        if any(side): out_rows.append(side)
    rows = [r for r in out_rows if any(r)]
    if len(rows) < 2: return None
    n = max(len(r) for r in rows)
    rows = [r + [''] * (n - len(r)) for r in rows]
    # leere Spalten entfernen, versetzte Spalten zusammenlegen (nie zwei Werte in einer Zeile)
    keep = [j for j in range(n) if any(r[j] for r in rows)]
    rows = [[r[j] for j in keep] for r in rows]
    # Waisenzeilen (nur eine Zelle gefüllt, z. B. Spalte „Veränderung“ separat erkannt) in die Zeilen darüber einsortieren
    i = 1
    while i < len(rows):
        filled = [j for j, c in enumerate(rows[i]) if c]
        if len(filled) == 1 and is_amt(rows[i][filled[0]]):
            j = filled[0]; m = 1
            while i + m < len(rows) and [q for q, c in enumerate(rows[i + m]) if c] == [j]: m += 1
            tgt = list(range(i - m, i))
            if tgt and tgt[0] >= 1 and all(not rows[t][j] and any(rows[t]) for t in tgt):
                for t, src in zip(tgt, range(i, i + m)): rows[t][j] = rows[src][j]
                del rows[i:i + m]; continue
            i += m; continue
        i += 1
    j = 0
    while j < len(rows[0]) - 1:
        if all(not (r[j] and r[j + 1]) for r in rows):
            rows = [r[:j] + [r[j] or r[j + 1]] + r[j + 2:] for r in rows]
        else: j += 1
    if len(rows[0]) < 2: return None
    out_ = ['| ' + ' | '.join(rows[0]) + ' |', '|' + '---|' * len(rows[0])]
    out_ += ['| ' + ' | '.join(r) + ' |' for r in rows[1:]]
    return '\n'.join(out_)

def ctx_for(dok, seite, probe, above=None):
    cands = [r for r in out if r['dokument'] == dok and r['seite'] == seite and r['abschnitt'] not in ('Tabelle', 'Abbildung')]
    if above:
        for r in cands:
            if r['ueberschrift'] == above: return r
        for r in cands:
            if above in r['text']: return r
    for r in cands:
        if probe and probe in re.sub(r'\s+', ' ', r['text']): return r
    return cands[0] if cands else None

def add_tab(dok, pdf, seite, ueb, text, ab='Tabelle', ebene='Vorbericht', probe=None, above=None, **kw):
    c = ctx_for(dok, seite, probe, above)
    f = dict(th=None, budget=None, pnr=None, pname=None)
    if c and (c['ebene'] == ebene or (ebene == 'Vorbericht' and c['ebene'] in ('Budget', 'Amt'))):
        f = dict(th=c['th'], budget=c['budget'], pnr=c['produkt_nr'], pname=c['produkt_name'])
    f.update(kw)
    if ueb is None: ueb = c['ueberschrift'] if c else 'Tabelle'
    rec(dok, pdf, seite, ebene, ab, ueb, text, th=f['th'], budget=f['budget'], amt=(c['amt'] if c else None), pnr=f['pnr'], pname=f['pname'])

ntab = collections.Counter()
def tables_flat(path, dok, pdf, rng, ebene='Vorbericht'):
    with pdfplumber.open(path) as doc:
        for s_ in rng:
            pg = doc.pages[s_ - 1]
            for t in pg.find_tables():
                rows = t.extract()
                UNSICHER[0] = False
                md = md_table(rows)
                if not md: continue
                if UNSICHER[0] or not md_check(md):
                    # Rückfall: Tabellenbereich als Spaltentext wie gedruckt (pdftotext -layout, Ausschnitt in Punkten)
                    x0, y0, x1, y1 = t.bbox
                    # Ausschnitt rechts großzügig, damit rechtsbündige Werte nicht abgeschnitten werden (Plan S. 7: 633,93)
                    txt = subprocess.run(['pdftotext', '-layout', '-r', '72', '-f', str(s_), '-l', str(s_), '-x', str(int(x0) - 2), '-y', str(int(y0) - 2),
                                          '-W', str(int(min(pg.width, x1 + 40) - x0) + 4), '-H', str(int(y1 - y0) + 4), path, '-'], capture_output=True, text=True).stdout
                    lt_ = '\n'.join(l.rstrip() for l in txt.replace('\f', '').split('\n') if l.strip())
                    res = layout_or_none('Tabelle\n' + lt_, reuse=False)
                    if res: md = res[1]; ntab['Spaltenpositionen'] += 1
                    else:
                        md = '```\n' + lt_ + '\n```'; ntab['Rueckfall Spaltentext'] += 1
                        CODEBLOCK.append((dok, s_, (above[-1] if above else first)[:80]))
                first = next((re.sub(r'\s+', ' ', c).strip() for r in rows for c in r if c and c.strip()), '')
                # Überschrift: Textzeile direkt über der Tabelle, sonst Kopfzeile
                above = pg.crop((pg.bbox[0], max(pg.bbox[1], t.bbox[1] - 40), pg.bbox[2], max(pg.bbox[1] + 1, t.bbox[1]))).extract_text() or ''
                above = [l.strip() for l in above.split('\n') if l.strip()]
                ueb = (above[-1] if above else first)[:150]
                schwach = re.match(r'^[a-zäöü0-9(]', ueb) or len(ueb) < 8   # Satzende/Seitenzahl statt Überschrift
                add_tab(dok, pdf, s_, None if schwach else ueb, md, ebene=ebene, probe=first[:30], above=(above[-1] if above else None))
                ntab[(dok, ebene)] += 1

LAST_TITLE = ['Tabelle']
def tables_rotated(path, dok, pdf, rng):
    LAST_HEAD[0] = None
    for s_ in rng:
        txt = subprocess.run(['pdftotext', '-layout', '-f', str(s_), '-l', str(s_), path, '-'], capture_output=True, text=True).stdout
        txt = '\n'.join(l.rstrip() for l in txt.replace('\f', '').split('\n')).strip('\n')
        if not txt.strip() or re.fullmatch(r'\s*\d{1,3}\s*', txt): continue   # leer bzw. nur Seitenzahl
        ueb = re.sub(r'\s{2,}', ' – ', next(l.strip() for l in txt.split('\n') if l.strip()))[:150]
        res = layout_or_none(txt)
        if res:
            rec(dok, pdf, s_, 'Vorbericht', 'Tabelle', (res[0] or LAST_TITLE[0] + ' (Forts.)')[:150], res[1])
            if res[0]: LAST_TITLE[0] = res[0]
        else:
            rec(dok, pdf, s_, 'Vorbericht', 'Tabelle', ueb, '```\n' + txt + '\n```'); CODEBLOCK.append((dok, s_, ueb))
        ntab[(dok, 'Anlage')] += 1


P1 = 'raw/pdf/2020_Beschluss_HH-Plan.pdf'; P2 = 'raw/pdf/2020_NT1_Haushaltsplan.pdf'
tables_flat(P1, 'Plan', PDF, range(4, 67))          # Teil I und Vorbericht
tables_rotated(P1, 'Plan', PDF, range(67, 99))       # Anlagen 1-4 zum Vorbericht (Querformat)
tables_flat(P2, 'Nachtrag', PDF2, range(9, 28))      # Vorbericht 1. NT
tables_rotated(P2, 'Nachtrag', PDF2, range(29, 64))  # Anlagen zum Vorbericht 1. NT (Querformat)
# Kennzahlen der Produktblätter als Tabelle, Spalten über die x-Position der Werte (rechtsbündig) zugeordnet
NUM = re.compile(r'^-?[\d.]+(,\d+)?\s?%?$|^-$|^x$|^k\.A\.$')
STOP = {'Erläuterungen', 'Erläuterung', 'Ziele', 'Produktbeschreibung', 'Auftragsgrundlage', 'Zielgruppe', 'Rechtsbindungsgrad'}
def kz_tables(pg):
    ws = pg.extract_words()
    hk = [w for w in ws if w['text'] == 'Kennzahlen' and any(v['text'] == 'Einheit' and abs(v['top'] - w['top']) < 12 for v in ws)]
    res = []
    for k, h in enumerate(hk):
        nxt = hk[k + 1]['top'] - 8 if k + 1 < len(hk) else 1e9
        t = kz_table(ws, h, nxt)
        if t: res.append(t)
    return res
def kz_table(ws, h, nxt):
    ein = min((v for v in ws if v['text'] == 'Einheit' and abs(v['top'] - h['top']) < 12), key=lambda v: abs(v['top'] - h['top']))
    thr = ein['x1'] + 20
    below = [w for w in ws if w['top'] > h['top'] - 12 and w['top'] < nxt]
    stop_top = min([w['top'] for w in below if w['text'] in STOP and w['x0'] < 70 and w['top'] > h['top'] + 5] + [1e9])
    region = [w for w in below if w['top'] < stop_top - 2 and w['x0'] >= 50 and '\\' not in w['text']]
    isnum = lambda w: NUM.match(w['text']) and (w['x0'] >= thr or (w['x0'] > ein['x0'] + 5 and w['x1'] > thr + 10))
    nums = [w for w in region if isnum(w) and w['top'] > h['top'] + 6]
    if not nums: return None
    vtops = sorted({round(w['top']) for w in nums})
    lines = []
    for t in vtops:
        if lines and t - lines[-1] <= 2: continue
        lines.append(t)
    first_v = lines[0]
    # Spalten: rechte Kanten der Werte clustern
    edges = sorted(w['x1'] for w in nums)
    cols = []
    for e in edges:
        if cols and e - cols[-1][-1] < 12: cols[-1].append(e)
        else: cols.append([e])
    cols = [sum(c) / len(c) for c in cols]
    near = lambda x: min(range(len(cols)), key=lambda j: abs(cols[j] - x))
    htok = sorted([w for w in region if h['top'] - 12 < w['top'] < first_v - 4 and w['x0'] >= thr - 15 and w['text'] not in ('Kennzahlen', 'Einheit')], key=lambda w: (w['x0'] + w['x1']) / 2)
    yrs = [w['text'] for w in htok if re.match(r'^\(?\d{4}\)?$', w['text'])]
    pre = [w['text'] for w in htok if not re.match(r'^\(?\d{4}\)?$', w['text'])]
    labels = [p + ' ' + y for p, y in zip(pre, yrs)] if len(pre) == len(yrs) else []
    if len(labels) == len(cols): head = labels
    else:
        head = [''] * len(cols)
        for w in htok:
            j = near(w['x1']); head[j] = (head[j] + ' ' + w['text']).strip()
    rows = {t: {'label': [], 'unit': [], 'vals': [''] * len(cols)} for t in lines}
    nearline = lambda t: min(lines, key=lambda l: abs(l - t))
    for w in region:
        if w['top'] <= first_v - 4 and w['top'] < h['top'] + 8: continue
        if w['top'] < first_v - 14: continue
        l = nearline(w['top'])
        if abs(l - w['top']) > 12: continue
        if w['x1'] < ein['x0'] - 2: rows[l]['label'].append(w)
        elif not isnum(w) and w['x0'] < thr: rows[l]['unit'].append(w['text'])
        else:
            j = near(w['x1']); rows[l]['vals'][j] = (rows[l]['vals'][j] + ' ' + w['text']).strip()
    md = ['| Kennzahlen | Einheit | ' + ' | '.join(head) + ' |', '|' + '---|' * (len(cols) + 2)]
    for t in lines:
        r = rows[t]
        lab = ' '.join(w['text'] for w in sorted(r['label'], key=lambda w: (round(w['top']), w['x0'])))
        md.append('| ' + ' | '.join([lab, ' '.join(r['unit'])] + r['vals']).replace('\n', ' ') + ' |')
    return '\n'.join(md)

kz_recs = collections.defaultdict(list); kz_done = set()
for r in out:
    if r['dokument'] == 'Plan' and r['abschnitt'] == 'Kennzahlen': kz_recs[r['seite']].append(r)
with pdfplumber.open(P1) as doc:
    for s_ in sorted(kz_recs):
        recs = kz_recs[s_]
        for i, md in enumerate(kz_tables(doc.pages[s_ - 1])):
            c = recs[min(i, len(recs) - 1)]
            rec('Plan', PDF, s_, 'Produkt', 'Tabelle', 'Kennzahlen', md, th=c['th'], budget=c['budget'], pnr=c['produkt_nr'], pname=c['produkt_name'])
            kz_done.add(s_)
            ntab[('Plan', 'Produkt')] += 1

# Kennzahlen-Textzeilen, deren Tabelle erfasst ist, entfallen (keine Doppelerfassung, SCHEMA_EINHEITLICH)
out[:] = [r for r in out if not (r['abschnitt'] == 'Kennzahlen' and r['dokument'] == 'Plan' and r['seite'] in kz_done)]

# Abbildungen (Seitenrender gesichtet; Werte aus Beschriftung/Datentabelle bzw. abgelesen)
ABB = [
 ('Plan', PDF, 6, None, 'Karte: Städte und Gemeinden/Verbandsgemeinde des Landkreises Saalekreis',
  'Karte der Gemeindegrenzen mit Beschriftung: Wettin-Löbejün, Petersberg, Salzatal, Landsberg, Teutschenthal, Kabelsketal, Goethestadt Bad Lauchstädt, Schkopau, Querfurt, Weida-Land (farbig hervorgehoben), Mücheln (Geiseltal), Merseburg, Braunsbedra, Leuna, Bad Dürrenberg. Keine Zahlenwerte.'),
 ('Plan', PDF, 22, None, 'Liniendiagramm Eigenkapitalquote I, Fremdkapitalquote, Verschuldungsgrad (Prozent) [aus Grafik abgelesen]',
  'Achse x: Eröffnungsbilanz, 2010, 2011, 2012, 2013, 2014, 2015, 2016; Achse y: Prozent 0–80.\nEigenkapitalquote I (steigend): ca. 55 · 57 · 58 · 61 · 63 · 65 · 66 · 68\nFremdkapitalquote (fallend): ca. 43 · 41 · 39 · 35 · 34 · 32 · 31 · 30\nVerschuldungsgrad (fallend): ca. 78 · 72 · 66 · 56 · 53 · 48 · 45 · 43\nAbgelesene Näherungswerte (± 2 Prozentpunkte), keine Datentabelle im Plan.'),
 ('Plan', PDF, 23, None, 'Kreisdiagramm Erträge 2020',
  'Segmente: Zuwendungen und allgemeine Umlagen (größter Anteil), Steuern und ähnliche Abgaben, Sonstige Transfererträge, Öffentlich-rechtliche Leistungsentgelte, Privatrechtl. Leistungsentgelte, Kostenerstattungen und -umlagen, Sonstige ordentliche Erträge, Finanzerträge. Werte: siehe Tabelle „Erträge“ S. 22 (Spalte Erträge 2020).'),
 ('Plan', PDF, 23, None, 'Kreisdiagramm Aufwendungen 2020',
  'Segmente: Transferaufwendungen (größter Anteil), Sonstige ordentliche Aufwendungen, Personalaufwendungen, Aufwendungen für Sach- und Dienstleistungen, Bilanzielle Abschreibungen, Zinsen und sonstige Finanzaufwendungen. Werte: siehe Tabelle „Aufwendungen“ S. 23 (Spalte Aufwendungen 2020).'),
 ('Plan', PDF, 30, None, 'Abbildung 3 – altersbedingte Personalabgänge (Personalabgang durch Erreichen der Regelaltersgrenze)',
  'Säulendiagramm mit Trendlinie, Anzahl der ausscheidenden Mitarbeiter, Werte laut Datentabelle der Grafik:\n| Jahr | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|\n| altersbedingte Personalabgänge | 20 | 19 | 6 | 19 | 35 | 43 | 21 | 27 | 20 | 27 | 21 | 27 | 37 |'),
 ('Plan', PDF, 41, '04', 'Liniendiagramm Schülerbeförderung: Beförderungskosten, private Fahrtkosten, Gesamt (Ist 2016 – Plan 2020)',
  'Stellt die Tabelle „Schülerbeförderung“ (TEUR) auf derselben Seite dar; Achse in EUR 0–10.000.000. Werte siehe Tabelle.'),
] + [('Plan', PDF, s_, '07', t_, 'Diagramme „Fallbestand“ (Linien) und „Aufwendungen“ (Säulen) zu ambulanten Hilfen, stationären Hilfen und Pflegekindern bzw. Hilfeart der Seite; stellen die Tabelle darüber dar. Werte siehe Tabelle.')
      for s_, t_ in [(57, 'Diagramme Hilfe zur Erziehung: Fallbestand und Aufwendungen'), (58, 'Diagramme Fallbestand und Aufwendungen'),
                     (59, 'Diagramme Fallbestand und Aufwendungen'), (60, 'Diagramme Fallbestand und Aufwendungen')]] + [
 ('Plan', PDF, 61, '07', 'Tabelle UMA-Kennzahlen (als Bild eingefügt) [aus Grafik abgelesen]',
  '| Kennzahl | Dez. 15 | Mai. 16 | Dez. 16 | Mai. 17 | Dez. 17 | Mai. 18 | Dez. 18 | Mai. 19 |\n|---|---|---|---|---|---|---|---|---|\n'
  '| Inobhutnahmen §42 kumuliert | 23 | 96 | 163 | 17 | 30 | 8 | 13 | 6 |\n| Inobhutnahmen §42a | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |\n'
  '| Heimunterbringung / Betreutes Wohnen §§ 27/34 | 2 / 2 | 52 / 1 | 90 / 6 | 61 / 16 | 50 / 17 | 32 / 11 | 26 / 8 | 22 / 0 |\n'
  '| Hilfen für junge Volljährige / Betreutes Wohnen §§ 41/34 | 0 | 0 / 1 | 1 / 5 | 4 / 10 | 1 / 8 | 2 / 20 | 3 / 3 | 1 / 5 |\n'
  '| Tagesgruppe §§ 27/32 | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 1 |\n| Erziehungbeistand §§ 27/30 | 0 | 3 | 9 | 4 | 1 | 0 | 0 | 0 |\n'
  '| Nachbetreuung junge Volljährige | 0 | 0 | 0 | 7 | 4 | 6 | 2 | 8 |\n'
  '| Intensive sozialpädagogische Einzelbetreuung § 35 minderj. / vollj. | 0 | 2 / 0 | 1 / 0 | 0 | 0 | 0 | 1 | 1 |\n'
  '| Sozialpädagogische Familien-Hilfe §§ 27/31 |  |  | 1 | 2 | 2 | 0 | 0 |  |'),
 ('Plan', PDF, 64, '09', 'Liniendiagramm Abfallmengen 2011–2018 (Tonnen) [aus Grafik abgelesen]',
  'Reihen (Werte 2011 · 2012 · 2013 · 2014 · 2015 · 2016 · 2017 · 2018, abgelesen ± 300 t):\nRestabfall: 28.500 · 27.000 · 24.800 · 24.600 · 24.500 · 24.400 · 21.400 · 21.200\nBaum- und Strauchschnitt: 10.300 · 13.500 · 13.700 · 15.600 · 15.200 · 15.400 · 14.800 · 13.400\nAltpapier / Pappe: 11.600 · 10.500 · 10.400 · 10.200 · 10.200 · 10.400 · 10.200 · 10.100\n„gelbe Tonne“: 9.000 · 9.000 · 9.200 · 9.400 · 9.700 · 9.800 · 9.300 · 9.000\nSperrmüll: 8.800 · 8.600 · 8.600 · 8.800 · 8.700 · 8.900 · 8.300 · 9.100\nBioabfall: 3.100 · 2.900 · 2.800 · 2.900 · 2.800 · 2.800 · 3.200 · 3.300'),
 ('Nachtrag', PDF2, 22, '07', 'Tabelle Kennzahlen Hilfen zur Erziehung, Jahr / Mittelwerte 2015–2020 (als Bild eingefügt) [aus Grafik abgelesen]',
  '| Kennzahlen | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 (31.05.20) |\n|---|---|---|---|---|---|---|\n'
  '| Erziehungsbeistand / Betreuungshelfer | 84 | 77 | 78 | 88 | 89 | 95 |\n| Sozialpäd. Familienhilfe | 187 | 194 | 186 | 187 | 205 | 213 |\n'
  '| Triple P / Clearing / AFT | 17 | 12 | 8 | 9 | 18 | 24 |\n| Vollzeitpflege / minderj. Pflegekinder | 187 | 181 | 225 | 227 | 224 | 230 |\n'
  '| Tagesgruppe | 39 | 45 | 43 | 42 | 44 | 46 |\n| Heimerziehung / sonst. betreute Wohnform - Minderjährige | 123 | 115 | 114 | 140 | 149 | 156 |\n'
  '| Intensive sozialp. Einzelbetreuung | 3 | 5 | 5 | 3 | 4 | 4 |\n| Vollzeitpflege / vollj. Pflegekinder | 4 | 9 | 12 | 13 | 17 | 18 |\n'
  '| ambul. Eingliederungshilfe - seel. Behinderte | 59 | 53 | 42 | 75 | 94 | 96 |\n| stationäre Eingliederungshilfe - seel. Behinderte | 20 | 16 | 22 | 26 | 35 | 37 |\n'
  '| Betreuungshelfer / Nachbetreuung - Volljährige | 9 | 1 | 12 | 15 | 17 | 12 |\n| Heimerziehung / sonst. betreute Wohnform - Volljährige | 4 | 4 | 6 | 5 | 6 | 8 |\n'
  '| Gemeinsame Wohnform für Mütter/Väter + Kinder stationär | 13 | 16 | 17 | 14 | 19 | 20 |\n| Gemeinsame Wohnform für Mütter/Väter + Kinder ambulant |  |  | neu ab 2018 | 9 | 4 | 5 |'),
 ('Nachtrag', PDF2, 22, '07', 'Tabelle Kennzahlen Inobhutnahmen, Jahr / Mittelwerte 2015–2020 (als Bild eingefügt) [aus Grafik abgelesen]',
  '| Kennzahlen | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 (31.05.20) |\n|---|---|---|---|---|---|---|\n'
  '| Inobhutnahmen Heim | 62 | 38 | 46 | 68 | 80 | 35 |\n| Inobhutnahme Pflegefamilie | 17 | 24 | 9 | 9 | 15 | 1 |'),
]
ABB_PRODUKT = {41: ('24111', 'Schülerbeförderung'), 57: ('36331', 'Hilfen zur Erziehung'), 58: ('36341', 'Hilfen für junge Volljährige, Inobhutnahme'),
               59: ('36341', 'Hilfen für junge Volljährige, Inobhutnahme'), 60: ('36343', 'Eingliederungshilfen für seelisch behinderte Kinder und'),
               61: ('36332', 'Hilfen für unbegleitete minderjährige Flüchtlinge (UMA)'), 64: ('53710', 'Abfallwirtschaft')}
for dok, pdf, s_, th_, ueb, txt in ABB:
    ab = 'Tabelle' if ueb.startswith('Tabelle') else 'Abbildung'
    pn_, pna_ = ABB_PRODUKT.get(s_, (None, None)) if dok == 'Plan' else (None, None)
    rec(dok, pdf, s_, 'Vorbericht', ab, ueb, txt, th=th_, pnr=pn_, pname=pna_)
    ntab[(dok, ab)] += 1
print('Tabellen/Abbildungen', dict(ntab), file=sys.stderr)
print('Codeblock', CODEBLOCK, file=sys.stderr)

# Einheitliche Feldauslegung (SCHEMA_EINHEITLICH, Referenz PR #229)
for r in out:
    if r['ebene'] in ('Budget','Amt'):
        r['ebene'] = 'Teilhaushalt' if r['abschnitt']=='Beschreibung' else 'Vorbericht'
    if r['amt']:
        m = re.match(r'(\d{2}-\d)\s*[–-]?\s*(.*)', r['amt'])
        r['budget'] = m.group(1); r['amt'] = m.group(2).strip() or None
        # Überschriften mit Zeilenumbruch bzw. angehängter Tabellenzeile (NT S. 13, 19-21), Name wie gedruckt vervollständigt
        r['amt'] = {'Stabstelle Soziale': 'Stabstelle Soziale Steuerung', 'Grundsicherung für': 'Grundsicherung für Arbeitsuchende',
                    'IT Miete & Wartung keine Ergebnisse,': 'IT Miete & Wartung'}.get(r['amt'], r['amt'])
    else:
        r['budget'] = r['th']
    if r['th'] == '99': r['th'] = None  # Querbudget: th null, budget bleibt 99-x
    for k,v in r.items():
        if v == '': r[k] = None
with open('data/texte/texte_2020.jsonl','w') as f:
    for r in out: f.write(json.dumps(r,ensure_ascii=False)+'\n')
from collections import Counter
print(Counter((r['dokument'],r['ebene'],r['abschnitt']) for r in out), len(out), file=sys.stderr)
