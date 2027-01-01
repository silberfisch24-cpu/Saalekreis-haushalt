// Prüft jede Seite des Atlas gegen dashboard/KONSISTENZ_CHECKLISTE.md (T11). Aufruf: ATLAS_URL=http://127.0.0.1:8765/index.html node tests/atlas_konsistenz.js
// Ergebnis: Befundliste auf der Konsole, Einzelwerte je Seite in atlas_konsistenz.json im aktuellen Ordner.
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:900}});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto((process.env.ATLAS_URL||'http://127.0.0.1:8765/index.html'));await p.waitForSelector('footer',{timeout:30000});
await p.evaluate(()=>document.fonts.ready);console.log('Diagnose Schriften:',JSON.stringify(await p.evaluate(()=>[...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family+' '+f.weight))),'Viewport',JSON.stringify(await p.evaluate(()=>[innerWidth,innerHeight,devicePixelRatio])));if(!await p.evaluate(()=>[...document.fonts].some(f=>/IBM Plex Sans/.test(f.family)&&f.status==='loaded'))){console.log('Befunde: 1\nSchriften: IBM Plex Sans nicht geladen – Layoutmessung nicht aussagekräftig');await b.close();return;}
const keys=await p.evaluate(()=>({a:Object.keys(AMT),t:Object.keys(TH),p:Object.keys(P)}));
const NS=['gesamt','teilhaushalte','aemter','stellenplan','orte','jahre','aenderungen',...keys.t.map(k=>'t-'+k),...keys.a.filter(k=>!k.startsWith('99')).map(k=>'a-'+k),...keys.p.map(k=>'p-'+k)];
const AU=[]; // bisherige Auswertungsseiten: seit 05.12.2026 Umleitung auf die Kategorien, Prüfung unten
const ALT=['lage','lage~A1','lage~A2','lage~A3','lage~A4','lage~A5','lage~A6','lage~wzm','schulden','leuna','stellen','jugendhilfe','aufgaben','freiwillig'];
const KA=['kat-lage','kat-geld','kat-ausgaben','kat-spielraum','kat-risiken']; // Kategorien der Auswertungen (Checkliste 1.11)
const SO=['start','auswertungen','querbudgets','pruefung','hilfe','hilfe-farben','hilfe-begriffe','hilfe-quellen'];
const rows=[];
for(const h of [...NS,...AU,...KA,...SO]){errs.length=0;
  await p.evaluate(x=>{location.hash=x},h);await p.waitForTimeout(h.startsWith('p-')?60:250);
  const r=await p.evaluate(()=>{const app=document.getElementById('app');
    const vis=el=>{for(let e=el.parentElement;e&&e!==app;e=e.parentElement){if(e.tagName==='DETAILS'&&!e.open&&!el.closest('summary'))return false}return true};
    const txt=n=>{const w=document.createTreeWalker(n,NodeFilter.SHOW_TEXT);let s="",x;while(x=w.nextNode()){const el=x.parentElement;if(el.closest('table,figure,summary,svg,select,option,nav'))continue;if(!vis(el))continue;s+=x.textContent+" "}return s};
    const m=app.querySelector('section.muster');const h3=m?[...m.querySelectorAll('h3')].filter(x=>!x.closest('details')).map(x=>x.textContent.trim()):[];
    const kern=m?.querySelector('.m-kern');const kt=kern?kern.textContent.replace(/^(Auf einen Blick|Kernaussage)/,'').trim():"";
    const tabs=[...app.querySelectorAll('.tbl')].filter(vis);
    const sums=[...app.querySelectorAll('details.spez > summary')].map(s=>s.textContent.trim()).filter(t=>!/^Weitere Details/.test(t));
    const sumsOhne=[...app.querySelectorAll('details.spez > summary')].filter(s=>!/^(Weitere Details|Rohdaten und Rohanalysen)/.test(s.textContent.trim())&&!s.closest('section.weitere')&&!s.closest('section[data-g]')).map(s=>s.textContent.trim().slice(0,50));
    const all=txt(app);
    // Kategorien (Checkliste 1.11): höchstens 3 Sätze im Kopf und je Teilauswertung; Satzzählung mit saetze() aus index.html
    const ns=el=>el?saetze(el.innerHTML.replace(/^\s*<b>Auf einen Blick:<\/b>\s*/,'')).length:0;
    const kat=app.querySelector('section.kteil')?{kopfS:ns(m?.querySelector('.m-kern p')),kopfG:m?m.querySelectorAll('figure.graf').length:0,
      teile:[...app.querySelectorAll('section.kteil')].map(s=>({t:s.querySelector('h2').textContent.trim(),n:ns(s.querySelector('.ta-kern p')),g:s.querySelectorAll('figure.graf').length}))}:null;
    const top5=app.querySelectorAll('.awk.top5').length;
    const lang2=[...app.querySelectorAll('details.ebene2 .tbl')].filter(t=>!t.closest('.ebene3')&&t.querySelectorAll('tr').length-1>30).length; // Ebene 2: keine Tabelle über 30 Zeilen
    const bw=[...app.querySelectorAll('.ki, .fcbox, .badge.warn')].filter(vis).filter(x=>!/kein Produktblatt/.test(x.textContent));const bewertungSichtbar=bw.length;window.__bw=bw.map(x=>x.outerHTML.slice(0,120));
    return {h3,kernW:kt.split(/\s+/).filter(Boolean).length,kernS:(kt.replace(/\b(Mio|Mrd|S|Nr|bzw|z|B|u|a|lt|Abs|vgl|ca|i|d|v|H|Anl|Z|Tz|ggf|insb|Ziff|Kap)\./g,"$1").replace(/(^|[\s(„"])([A-ZÄÖÜ])\.(?=\s)/g,"$1$2").replace(/\b(\d{1,2})\.(?=\s+(Kap|Buch|Nachtrag|Änderung|Quartal|Halbjahr)\b)/g,"$1").match(/[.!?](?=\s+[A-ZÄÖÜ„(]|\s*$)/g)||[]).length,graf:app.querySelectorAll('section.muster figure.graf').length,
      offTab:tabs.length,offZeilen:tabs.reduce((t,x)=>t+x.querySelectorAll('tr').length,0),worte:all.split(/\s+/).filter(Boolean).length,
      spez:/Spezialisten/.test(app.innerText),kat,top5,lang2,pfeil:/-->|→/.test(all),muster:/\[Muster\]/.test(all),bew:bewertungSichtbar,sumsOhne};});
  if(['aenderungen',...AU,...KA].includes(h)) await p.waitForTimeout(150); // Sprungleiste wird nach musterAnwenden() gezeichnet
  await p.evaluate(()=>document.fonts.ready); // Schriften erst fertig laden, sonst misst der Test die Kopfzeile mit Ersatzschrift (CI, 17.12.2026)
  const nv=await p.evaluate(()=>({kopf:document.querySelector('header.top').offsetHeight,kopfZeilen:[...document.querySelectorAll('header.top .wrap, #nav3 .wrap')].map(w=>{const k=[...w.children].filter(e=>e.offsetParent);return new Set(k.map(e=>Math.round(e.getBoundingClientRect().top/8))).size+'/'+Math.round(k.reduce((s,e)=>s+e.getBoundingClientRect().width,0))+'/'+w.clientWidth}).join(' '),n2akt:!!document.querySelector('nav.n2 [aria-current]'),
    n3:document.querySelectorAll('#nav3 .wrap > a, #nav3 .wrap > button, #nav3 .grp > a').length,n3akt:!!document.querySelector('#nav3 [aria-current]'),
    jahre:[...document.querySelectorAll('figure.graf rect.plan')].filter(r=>r.closest('svg').querySelector('rect.j-ist,rect.j-27')).length,
    // Vorzeichen (Checkliste 4.6): Produktnummer mit Vorzeichen im Text der Kurzfassung = Vorzeichen derselben Zeile in der Veränderungsgrafik
    vz:(()=>{const k=(document.querySelector('.m-kern')?.textContent||'').split(/Bis 20\d\d/)[0],f=[]; /* nur 2026 bis 2027; die Finanzplanung bis 2030 hat eigene Zahlen */const g={};
      document.querySelectorAll('figure.graf .hbz').forEach(z=>{const m=z.querySelector('.hbl')?.textContent.match(/^(\d{5})/),v=z.querySelector('.hbb b')?.textContent.trim();if(m&&v)g[m[1]]=v[0]});
      for(const m of k.matchAll(/\((\d{5})\)\s*\(([+−-])/g)){if(g[m[1]]&&(g[m[1]]==='+')!==(m[2]==='+'))f.push(m[1]+' Text '+m[2]+' Grafik '+g[m[1]]);}
      const ohne=[...document.querySelectorAll('figure.graf')].filter(x=>x.querySelector('.hbb b')&&/^[+−]/.test(x.querySelector('.hbb b').textContent)&&!/Veränderung (des|je)/.test(x.querySelector('figcaption').textContent)).length;
      if(ohne)f.push(ohne+' Grafik(en) mit Vorzeichen ohne genannte Größe');
      /* Reihenfolge nach Wirkung (Checkliste 4.7): von der größten Belastung (orange) zur größten Entlastung (blau) */
      document.querySelectorAll('figure.graf.rang').forEach(fg=>{
        const w=[...fg.querySelectorAll('.hbz:not(.dvkopf)')].map(z=>{const i=z.querySelector('.hbb i'),v=parseFloat((z.querySelector('.hbb b')?.textContent||'0').replace(/[+−]/g,'').replace(/\./g,'').replace(',','.'));return /schlecht/.test(i?.getAttribute('style')||'')?-v:v;});
        for(let n=1;n<w.length;n++)if(w[n]<w[n-1]-1e-9){f.push('Reihenfolge nicht nach Wirkung: '+(fg.querySelector('figcaption b')?.textContent||''));break;}
        /* Richtung = Vorzeichen der genannten Größe: + rechts der Mittellinie, − links; Farbe = Wirkung (Checkliste 4.7) */
        fg.querySelectorAll('.hbz:not(.dvkopf) .hbb').forEach(hb=>{const i=hb.querySelector('i'),b=hb.querySelector('b');if(!i||!b)return;const r=!!i.closest('.dr'),plus=b.textContent.trim().startsWith('+');if(r!==plus)f.push('Balkenrichtung falsch: '+(hb.closest('.hbz').querySelector('.hbl')?.textContent||''));});});
      /* Baustein „Wer zahlt mit?“ (Checkliste 4.8): Abschnitt mit Einführung und Kernaussage; Deckungsquote in den Säulen 0–100 % */
      document.querySelectorAll('section.wzm').forEach(s=>{if(!s.querySelector('.abs-einf')||!s.querySelector('.m-kern'))f.push('Wer zahlt mit: Einführung oder Kernaussage fehlt');
        s.querySelectorAll('figure.ggraf text.val').forEach(x=>{const q=parseFloat(x.textContent);if(q>100||q<0)f.push('Deckungsquote außerhalb 0–100 %: '+x.textContent);});});
      if(/^(lage|freiwillig|aufgaben|jugendhilfe|stellen|gesamt)$/.test(location.hash.slice(1))&&!document.querySelector('section.wzm'))f.push('Abschnitt „Wer zahlt mit?“ fehlt');
      /* Jede Teilauswertung hat eine Aussage (Checkliste 1.8, Christian 04.12.2026 11:33): Abschnitt mit h2, Zwischenüberschrift h3
         und Aufklappblock einer Gruppe; ausgenommen „Weitere Details“ und „Hintergrund“ (Recht und Methode) */
      if(/^(lage|schulden|leuna|stellen|jugendhilfe|aufgaben|freiwillig)$/.test(location.hash.slice(1))){
        document.querySelectorAll('#app section.block').forEach(s=>{const h=s.querySelector(':scope > h2');if(!h||s.classList.contains('muster')||s.classList.contains('weitere')||/^(Hintergrund|Weitere Details)/.test(h.textContent.trim()))return;
          if(!s.querySelector('.ta-kern,.m-kern'))f.push('Teilauswertung ohne Aussage: '+h.textContent.trim().slice(0,60));
          s.querySelectorAll('h3').forEach(x=>{if(x.closest('details,.muster,figure,.ta-kern'))return;const n=x.nextElementSibling;if(!n||!n.classList.contains('ta-kern'))f.push('Zwischenüberschrift ohne Aussage: '+x.textContent.trim().slice(0,60));});
          if(s.dataset.g)s.querySelectorAll(':scope > details').forEach(d=>{const p=d.previousElementSibling;if(!p||!p.classList.contains('ta-kern'))f.push('Aufklappblock ohne Aussage: '+d.querySelector('summary').textContent.trim().slice(0,60));});});}
      return f;})()}));
  rows.push({h,teil:NS.includes(h)?'N':AU.includes(h)?'A':KA.includes(h)?'K':'S',...r,...nv,err:errs.join('|')});
}
fs.writeFileSync('atlas_konsistenz.json',JSON.stringify(rows,null,1));
const fehler=[];
for(const r of rows){const f=[];
  if(r.err)f.push('JS-Fehler '+r.err);
  if(r.teil==='K'){ if(!r.h3.includes('Worum es geht'))f.push('ohne „Worum es geht“'); if(!r.h3.includes('Auf einen Blick'))f.push('ohne „Auf einen Blick“');
    if(!r.kat)f.push('ohne Teilauswertungen'); else { if(r.kat.kopfS>3)f.push(`Kopf ${r.kat.kopfS} Sätze`); r.kat.teile.filter(t=>t.n>3||t.n<1).forEach(t=>f.push(`${t.t}: ${t.n} Sätze`)); }
    if(r.n3<3)f.push(`Sprungleiste mit ${r.n3} Einträgen`); if(r.lang2)f.push(`${r.lang2} Tabellen über 30 Zeilen in Ebene 2`);}
  if(r.h==='auswertungen'&&r.top5!==5)f.push(`${r.top5} statt 5 wichtigste Befunde`);
  if(r.teil!=='S'&&r.teil!=='K'){ if(!r.h3.includes('Worum es geht'))f.push('ohne „Worum es geht“');
    const soll=r.teil==='N'?'Auf einen Blick':'Kernaussage'; if(!r.h3.includes(soll)&&!(r.h.startsWith('p-')))f.push('ohne „'+soll+'“');
    if(r.h3.includes(r.teil==='N'?'Kernaussage':'Auf einen Blick'))f.push('falscher Begriff');
    if(r.kernS>6)f.push(`Kurzfassung ${r.kernS} Sätze`);
    if(!r.graf&&!r.h.startsWith('p-'))f.push('keine Grafik');}
  if(r.teil==='N'&&r.offTab>1)f.push(`${r.offTab} offene Tabellen`);
  if(r.teil==='A'&&r.offTab>0)f.push(`${r.offTab} offene Tabellen`);
  if(r.spez)f.push('„Spezialisten“');if(r.pfeil)f.push('Pfeil');if(r.teil==='N'&&r.muster)f.push('[Muster] sichtbar');if(r.teil==='N'&&r.bew)f.push(`${r.bew} Wertungen sichtbar`);
  if(r.sumsOhne.length)f.push('Aufklapper ohne „Weitere Details“: '+r.sumsOhne.slice(0,3).join(' / '));
  // Reiter in drei Stufen (Checkliste 1.9): Kopfzeile kompakt, aktiver Reiter markiert, Stufe 3 wo vorgesehen
  if(r.kopf>160)f.push(`Kopfzeile ${r.kopf} px hoch`)+console.log(`Diagnose ${r.h}: Kopfzeile ${r.kopf} px, je Zeile Umbrüche/belegt/Breite: ${r.kopfZeilen}`); // drei Stufen einzeilig
  if(!['start','auswertungen','gesamt','orte','jahre','pruefung'].includes(r.h)&&!r.n2akt&&!r.h.startsWith('p-')&&!/^[tak]-/.test(r.h))f.push('kein aktiver Reiter in Stufe 2');
  if(/^(t|a|p)-/.test(r.h)||['teilhaushalte','aemter','querbudgets'].includes(r.h)){if(!r.n3)f.push('ohne Stufe 3');else if(!r.n3akt&&!['teilhaushalte','aemter'].includes(r.h))f.push('Stufe 3 ohne markierten Eintrag');}
  if(['aenderungen',...AU].includes(r.h)&&r.n3<3)f.push(`Sprungleiste mit ${r.n3} Einträgen`);
  if(r.jahre)f.push('Jahresfarben und Plan-Schraffur gemischt');
  if(r.vz&&r.vz.length)f.push('Vorzeichen: '+r.vz.join(', '));
  if(f.length)fehler.push(r.h+': '+f.join('; '));}
/* Umleitung der bisherigen Auswertungsseiten: Ziel ist eine Kategorie, die Teilauswertung existiert */
for(const h of ALT){await p.evaluate(x=>{location.hash=x},h);await p.waitForTimeout(250);
  const z=await p.evaluate(()=>{const m=decodeURIComponent(location.hash).match(/^#(kat-[a-z]+)(?:~([\w-]+))?$/);return m?{h:location.hash,ok:!m[2]||!!document.getElementById('ta-'+m[2])}:{h:location.hash,ok:false}});
  if(!z.ok)fehler.push(h+': Umleitung fehlt oder Ziel fehlt ('+z.h+')');}
const n=rows.filter(r=>r.teil==='N'), pr=n.filter(r=>r.h.startsWith('p-'));
console.log('Seiten geprüft:',rows.length,'davon Produkte',pr.length);
console.log('Produkte ohne „Auf einen Blick“:',pr.filter(r=>!r.h3.includes('Auf einen Blick')).length,' ohne Grafik:',pr.filter(r=>!r.graf).length);
const kw=n.filter(r=>r.kernW).map(r=>r.kernW).sort((a,b)=>a-b);console.log('Kurzfassung Wörter Median',kw[kw.length>>1],'max',kw[kw.length-1]);
console.log('Befunde:',fehler.length);console.log(fehler.slice(0,60).join('\n'));
await b.close();})();
