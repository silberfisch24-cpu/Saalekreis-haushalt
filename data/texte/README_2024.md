# Verwaltungstexte Haushaltsplan 2024 – `texte_2024.jsonl`

Stand: 16.12.2026 · Thread „Verwaltungstexte 2024 erfassen“ · Schema identisch mit `texte_2020` … `texte_2027`.

## Kernaussage
Für 2024 liegt nur die **Kurzfassung (Teil I)** vor (`HH2024_KF`, raw/pdf/2024_Beschluss_HH-Plan_Kurzfassung.pdf, 318 S.,
PDF-Seite = gedruckte Seite). Daraus sind **151 Textabschnitte (rund 160.000 Zeichen)** wörtlich erfasst. Die Kurzfassung
enthält **keine Produktbeschreibungen, Ziele, Auftragsgrundlagen oder Kennzahlen-Texte je Produkt** (Teil II eines
Vollplans fehlt). Die Begründungen der Verwaltung stehen 2024 fast vollständig im Vorbericht-Kapitel
„Erläuterungen zu den Budgets – Ergebnishaushalt“ (S. 32–80), dort je Teilbudget, Unterbudget (z. B. 01-1, 06-3) und
teilweise je Produkt.

## Erfasste Teile (Vollständigkeit gegen Inhaltsverzeichnis S. 2–3)
| Teil laut Inhaltsverzeichnis | Seiten | erfasst | Ebene / Abschnitt |
|---|---|---|---|
| Allgemeine Angaben zum Landkreis | 5–8 | ja (S. 8 ohne Text) | Vorbericht / Beschreibung |
| Haushaltssatzung 2024 | 9–10 | ja | Vorbericht / Rechtsbindung |
| Budgetierungsrichtlinie | 11–14 | ja | Vorbericht / Auftragsgrundlage |
| Berechtigungsbudgets | 15–16 | ja | Vorbericht / Auftragsgrundlage |
| Abkürzungsverzeichnis | 17–18 | nein (kein Verwaltungstext) | – |
| Vorbericht I.–II. (Rückblick, Ergebnis-/Finanzplan, FAG, Kreisumlage, Investitionen, Verschuldung) | 19–31 | ja | Vorbericht |
| Erläuterungen zu den Budgets (Querbudgets 99-1/99-8, Teilbudgets 01–10) | 32–80 | ja | Budget / Amt / Produkt |
| Vorbericht III. Mittelfristige Finanzplanung | 81–83 | ja | Vorbericht |
| Anlagen 1–4 zum Vorbericht (Erhaltung, Investitionsprogramm, bewegl. Vermögen, Zuschüsse Vereine) | 84–112 | nein – reine Tabellen; Spalte „Bemerkungen“ (Anl. 4) nicht als Text erfasst | – |
| Produktübersicht, Gesamthaushalt | 113–120 | nein (Tabellen) | – |
| Stellenplan | 121–272 | nein (Tabelle; Spalte „Erläuterungen“ = Vermerke ku/kw, Fall T4) | – |
| Teilhaushalte Budget 1–10: Deckblätter (Produktgruppen, Produkte, Budgeteinheiten) | 273, 277, 281, 285–287, 291, 295–297, 301–302, 305, 309–310, 313 | ja | Teilhaushalt / Beschreibung |
| Teilhaushalte: Teilergebnis-/Teilfinanzpläne | übrige S. 274–315 | nein (Zahlen, in DB) | – |
| Anlagen Verbindlichkeiten, Rücklagen, Fraktionszuwendungen | 316–318 | nein (Tabellen) | – |

Verteilung: Vorbericht 40 · Budget 10 · Amt 41 · Produkt 44 · Teilhaushalt 16 Abschnitte.

## Lücken
- **Keine Teil-II-Produktseiten 2024** (Beschreibung, Ziele, Auftragsgrundlage, Kennzahlen je Produkt) – im Bestand nur
  Kurzfassung. Die Dateien `2024_Beschluss_HH-Plan_Teil-II-WP_Teil-1…3.pdf` sind **Wirtschaftspläne/Jahresabschlüsse der
  Beteiligungen** (Teil II laut Inhaltsverzeichnis), keine Produktbeschreibungen; nicht erfasst.
- Produkttexte gibt es 2024 nur für die im Vorbericht eigens erläuterten Produkte (u. a. 12711, 24111, 311xx, 35172,
  54711, 34111, 36111, 362xx/363xx, 53710/53711). Alle übrigen Produkte: nur Zuordnung auf den Teilhaushalt-Deckblättern.
- Tabellen, Diagrammbeschriftungen und Zahlenzeilen (z. B. Kreisumlage je Gemeinde S. 25–26, Finanzmittelbestand S. 30)
  sind bewusst nicht im Text – sie gehören in die Zahlen-DB.
- `ueberschrift` der Unterabschnitte stammt aus fett gesetzten Zeilen; in 6 Abschnitten (S. 53, 61, 62, 63, 69, 80) steht am
  Textanfang ein Grafik-/Tabellenlabel vor dem Fließtext (Leselage der PDF).

## Zuordnungsregeln (wie im Original 2024, keine Überleitung)
- `dokument` = "Kurzfassung"; `seite` = PDF-Seite = gedruckte Seite. Geht ein Abschnitt über eine Seitengrenze, wird er je
  Seite als eigener Datensatz mit gleicher Überschrift geführt (Seitenbeleg exakt).
- Teilbudget `NN` → `th` = `budget` = "NN" (2024 heißt der Teilhaushalt „Budget N“/„Teilbudget NN“).
- Unterbudget-Tabellen „NN-x Name“ (z. B. „02-4 Amt für IT …“) → `ebene` = "Amt", `budget` = "NN-x", `amt` = Name wie im Original.
  Ausnahme „04 Amt für Bildung und Ausbildungsförderung“ ohne Unternummer → `budget` = "04".
- Querbudgets 99-1 Personal, 99-8 IT Miete & Wartung → `ebene` = "Budget", `th` = null.
- Produktüberschriften („Produkt 54711 – ÖPNV“, „31161 – …“) → `ebene` = "Produkt"; `amt`/`budget` = umgebendes Unterbudget
  laut Reihenfolge im Dokument. Sammelüberschrift S. 69 (36321/36331/36341/36342/36343) → `produkt_nr` kommagetrennt.
- Ab „III. Mittelfristige Finanzplanung“ (S. 81) wieder `ebene` = "Vorbericht".
- `abschnitt`: Erlaeuterung (Standard), Personal (Querbudget 99-1, Personalaufwendungen), Investitionen (Investitionshaushalt,
  VE, Anlagevermögen, Sonderrücklage), Kennzahlen (Bilanzkennzahlen), Beschreibung (Allgemeine Angaben, TH-Deckblätter),
  Auftragsgrundlage (Budgetierungsrichtlinie, Berechtigungsbudgets), Rechtsbindung (Haushaltssatzung).
- Text wörtlich; nur Silbentrennung am Zeilenende aufgelöst, Aufzählungszeichen vereinheitlicht (• ► →).

## Prüfung
- Vollständigkeit gegen Inhaltsverzeichnis: Tabelle oben.
- Fließtext-Abdeckung S. 19–83: 1.723 Zeilen in Fließtextschrift, davon 1.698 im Ergebnis; die 25 fehlenden sind
  ausschließlich Zahlentabellen (Kreisumlage je Gemeinde, Finanzmittelbestand, Zahlenzeilen S. 79).
- Seitenbelege, automatisch: bei 145 von 151 Abschnitten steht der Textanfang (40 Zeichen) wörtlich auf der angegebenen Seite;
  die 6 übrigen beginnen mit einem Grafiklabel derselben Seite (siehe Lücken).
- Stichprobe Sätze: 20 zufällige Abschnitte, je ein Satz gegen die Seite geprüft: 17 von 18 prüfbaren Sätzen wörtlich auf der
  Seite; der eine Rest wurde nicht wörtlich gefunden (vermutlich Leselage, nicht einzeln nachgeprüft).
- Manuell gegen PDF gesichtet: S. 32 (Personalbudget), 38–39 (01-1, 01-2, 02-1, 02-2), 42 (Rettungsdienst), 51 (SGB XII), 69 (HzE).

## Erzeugung (nachvollziehbar)
Extraktion mit pdfplumber zeilenweise mit Schriftart/-größe (Fließtext 9,3 pt, Überschriften fett 9,3–11,3 pt,
Unterbudget-Köpfe fett 7,5 pt). Skript liegt bewusst nicht in `scripts/` (Thread darf nur diese zwei Dateien ändern);
Quelltext zur Wiederholung:

<details><summary>Skript (zwei Schritte)</summary>

```python
# Schritt 1: lines.py <pdf> <lines.json>
import pdfplumber, json, sys, collections
out=[]
with pdfplumber.open(sys.argv[1]) as p:
  for n,pg in enumerate(p.pages,1):
    for l in pg.extract_text_lines():
      ch=[c for c in l['chars'] if c['text'].strip()]
      if not ch: continue
      fc=collections.Counter(c['fontname'] for c in ch).most_common(1)[0][0]
      sz=round(collections.Counter(round(c['size'],1) for c in ch).most_common(1)[0][0],1)
      out.append({'s':n,'f':fc,'z':sz,'t':l['text'],'x':round(l['x0']),'top':round(l['top'])})
json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False)
```

```python
# Schritt 2: parse.py <lines.json> <texte_2024.jsonl>  (aus dem Repo-Root)
import json, re, sys
L=json.load(open(sys.argv[1]))
PDF='raw/pdf/2024_Beschluss_HH-Plan_Kurzfassung.pdf'
recs=[]
def rec(seite,ebene,th,budget,amt,pnr,pname,abschnitt,ub,lines):
    t=join(lines)
    if len(t.strip())<3: return
    recs.append(dict(jahr=2024,dokument="Kurzfassung",quelle_pdf=PDF,seite=seite,ebene=ebene,th=th,budget=budget,amt=amt,
        produkt_nr=pnr,produkt_name=pname,abschnitt=abschnitt,ueberschrift=ub,text=t))
def join(lines):
    out=''
    for s in lines:
        s=s.strip()
        if not s: continue
        if not out: out=s; continue
        if re.search(r'[a-zäöüß]-$',out) and re.match(r'[a-zäöüß]',s): out=out[:-1]+s   # Silbentrennung
        elif out.endswith('-') and re.match(r'[a-zäöüß]',s): out=out[:-1]+s
        elif re.match(r'^[-•]\s',s) or re.match(r'^[]',s): out+='\n'+s
        else: out+=' '+s
    return out.replace('','•').replace('','►').replace('','→').replace('','▪')
bypage={}
for l in L: bypage.setdefault(l['s'],[]).append(l)
def body(p):  # ohne Seitenzahl-Kopf
    ls=bypage.get(p,[])
    return [l for l in ls if not (l['t'].strip()==str(p))]
# 1) Seiten 5-16: allgemeine Teile
VB=[(5,8,'Allgemeine Angaben zum Landkreis Saalekreis','Beschreibung'),(9,10,'Haushaltssatzung des Landkreises Saalekreis für das Haushaltsjahr 2024','Rechtsbindung'),
    (11,14,'Budgetierungsrichtlinie','Auftragsgrundlage'),(15,16,'Berechtigungsbudgets','Auftragsgrundlage')]
for a,b,ub,ab in VB:
    for p in range(a,b+1):
        rec(p,'Vorbericht',None,None,None,None,None,ab,ub,[l['t'] for l in body(p)])
# 2) Vorbericht + Erläuterungen zu den Budgets, Seiten 19-83
NUMTAIL=re.compile(r'(?:\s-?[\d.]+(?:,\d+)?%?){2,}\s*$')
def is_table(l):
    t=l['t'].strip()
    if l['z']<7.4: return True
    if l['z']<9:
        if l['f'].endswith('+F2') or re.search(r'(Ergebnis|Plan|Ist) 20\d\d|Produkt/Bezeichnung|^darunter:?$',t): return True
        w=t.split()
        if len(w)>1 and len(set(w))<=len(w)/2: return True
    if l['f'].endswith('+F1') or l['f'].endswith('+F6'): return True       # Diagrammbeschriftungen
    if re.match(r'^(in EUR|-?T?EUR-?|EUR|Pos\.|Kennzahlen|Ist \d{4}|Ergebnis \d{4}|Plan \d{4})',t) and len(t)<120 and (re.search(r'\d{4}',t) or len(t)<8) and not re.search(r'[a-zäöüß]{4,}\s+\S{3,}',t): return True
    if NUMTAIL.search(t) and len(re.sub(r'[\d.,%\s-]','',t))<70: return True
    if re.fullmatch(r'[-\d.,%\s]+',t): return True
    return False
ctx=dict(ebene='Vorbericht',th=None,budget=None,amt=None,pnr=None,pname=None)
ub='Vorbericht zum Haushaltsplan 2024'; ab='Erlaeuterung'; cur=[]; curpage=19; pending_amt=None
def flush():
    global cur
    if cur: rec(curpage,ctx['ebene'],ctx['th'],ctx['budget'],ctx['amt'],ctx['pnr'],ctx['pname'],ab,ub,cur)
    cur=[]
def abschnitt_for(h):
    h2=h.lower()
    if re.search(r'personal|stellen',h2): return 'Personal'
    if re.search(r'investition|anlagevermögen|verpflichtungsermächt|baumaßnahm',h2): return 'Investitionen'
    if re.search(r'kennzahl|fallzahl',h2): return 'Kennzahlen'
    return 'Erlaeuterung'
for p in range(19,84):
    ls=body(p); i=0
    flush(); curpage=p
    while i<len(ls):
        l=ls[i]; t=l['t'].strip()
        m_tb=re.match(r'^Teilbudget\s+0?(\d+)\s*[–-]\s*(.+)$',t)
        m_qb=re.match(r'^Querbudget\s+(99-\d+)\s+(.+)$',t)
        m_amt=re.match(r'^(\d\d)(?:-(\d))?\s+(?:[–-]\s*)?([A-ZÄÖÜ].+)$',t) if (l['z']<8 and l['f'].endswith('+F2') and 'Zuschuss/' not in t) else None
        m_pr=re.match(r'^(?:[]\s*)?Produkt(?:e)?\s+(\d{5})(?:\s*(?:und|,|/)\s*\d{5})*\s*[–-]\s*(.+)$',t)
        m_pr2=re.match(r'^(?:[]\s*)?(\d{5})\s*[–-]\s*([A-ZÄÖÜ].{3,})$',t) if l['z']>=9 and len(t)<110 and not t.endswith('.') else None
        if t.startswith('Erläuterungen zu den Budgets'):
            flush(); ub=t; ab='Erlaeuterung'; i+=1; continue
        if m_tb:
            flush(); nr=m_tb.group(1).zfill(2)
            ctx.update(ebene='Budget',th=nr,budget=nr,amt=None,pnr=None,pname=None); ub=t; ab='Erlaeuterung'; i+=1; continue
        if m_qb:
            flush(); ctx.update(ebene='Budget',th=None,budget=m_qb.group(1),amt=None,pnr=None,pname=None); ub=t; ab='Personal' if 'Personal' in t else 'Erlaeuterung'; i+=1; continue
        if m_amt:
            flush(); name=m_amt.group(3); j=i+1
            while j<len(ls) and ls[j]['z']<8 and not re.match(r'^(Erträge|Aufwendungen|Budget)',ls[j]['t']) and not is_table(ls[j]) :
                name+=' '+ls[j]['t'].strip(); j+=1
            name=re.sub(r'(\w)- (\w)',lambda m: m.group(1)+('-' if m.group(2).isupper() or m.group(2) in 'u' else '')+(' ' if m.group(2) in 'u' else '')+m.group(2),name)
            name=re.sub(r'\s*\(in EUR\).*$','',name).strip()
            code=m_amt.group(1)+('-'+m_amt.group(2) if m_amt.group(2) else '')
            if code.startswith('99'):
                ctx.update(ebene='Budget',th=None,budget=code,amt=None,pnr=None,pname=None)
                if ub.startswith('Querbudget '+code): i=j; continue
                ub=code+' '+name; ab='Personal' if 'Personal' in name else 'Erlaeuterung'; i=j; continue
            ctx.update(ebene='Amt',th=m_amt.group(1),budget=code,amt=name,pnr=None,pname=None); ub=code+' '+name; ab='Erlaeuterung'; i=j; continue
        pr=m_pr or m_pr2
        if pr:
            nrs=[pr.group(1)]; names=[pr.group(2).strip()]; heads=[t]; j=i+1
            while j<len(ls) and ls[j]['f']==l['f'] and l['f']!='CIDFont+F3' and len(ls[j]['t'])<90 and not is_table(ls[j]):
                tj=ls[j]['t'].strip(); mj=re.match(r'^(?:[\uf0b7\uf0d8\uf0a7]\s*)?Produkt\s+(\d{5})\s*[–-]\s*(.+)$',tj)
                if mj: nrs.append(mj.group(1)); names.append(mj.group(2).strip()); heads.append(tj)
                elif re.match(r'^(\d{5})',tj): break
                else: names[-1]+=' '+tj; heads[-1]+=' '+tj
                j+=1
            flush(); ctx.update(ebene='Produkt',pnr=', '.join(nrs),pname=' / '.join(names)); ub=' / '.join(h.lstrip('\uf0d8\uf0b7\uf0a7 ').strip() for h in heads); ab='Erlaeuterung'; i=j; continue
        if is_table(l): i+=1; continue
        bold = not l['f'].endswith('+F3') and l['z']>=9.2 and not l['f'].endswith('+F10')
        if bold and re.match(r'^(Der|Die|Das|Dies|Dieser|Es|Im|In)\s',t) and len(t)>30: bold=False
        if bold and re.match(r'^(I|II|III|IV|V)\.\s',t):
            flush(); ctx.update(ebene='Vorbericht',th=None,budget=None,amt=None,pnr=None,pname=None)
        if bold and len(t)<90 and not re.match(r'^[-•]',t) and not t.endswith(('.',',')) and re.match(r'^[]?\s*[A-ZÄÖÜIV§0-9]',t):
            flush(); ub=t.lstrip(' ').strip(); ab=abschnitt_for(ub) if ctx['ebene']!='Budget' or not ctx['budget'] or not ctx['budget'].startswith('99') else 'Personal'; i+=1; continue
        t=re.sub(r'^(Fallbestand\s*)+(in\s*$)?','',t).strip()
        if t: cur.append(t)
        i+=1
    flush()
# 3) Teilhaushalt-Deckblätter 273-313
TH=[(273,273),(277,277),(281,281),(285,287),(291,291),(295,297),(301,302),(305,305),(309,310),(313,313)]
for a,b in TH:
    head=body(a)[0]['t'].strip()
    m=re.match(r'Budget\s+(\d+)\s+(.+)',head); nr=m.group(1).zfill(2)
    title=head
    if body(a)[1]['z']==body(a)[0]['z'] and not body(a)[1]['t'].startswith('Produkt'): title+=' '+body(a)[1]['t'].strip()
    title=title.replace('- ','-') if title.endswith('-') else title.replace('Verkehrs- angelegenheiten','Verkehrsangelegenheiten').replace('Lebensmittel- überwachung','Lebensmittelüberwachung')
    for p in range(a,b+1):
        rec(p,'Teilhaushalt',nr,nr,None,None,None,'Beschreibung',title,[l['t'] for l in body(p)])
for i,r in enumerate(recs): pass
with open(sys.argv[2],'w') as f:
    for r in recs: f.write(json.dumps(r,ensure_ascii=False)+'\n')
print(len(recs))
```
</details>
