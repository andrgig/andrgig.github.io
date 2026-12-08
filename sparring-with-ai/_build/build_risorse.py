"""Builds sparring-con-ai/risorse/index.html with the Appendix prompts and templates in the original Italian."""
import html, re, sys
sys.path.insert(0, __import__("os").path.dirname(__file__))
from nav_patch import patch

OUT = sys.argv[1]
CSS = open(sys.argv[2]).read()

def fill(text):
    esc = html.escape(text.strip("\n"), quote=False)
    return re.sub(r"\[([^\]]+)\]", r'<mark class="fill">[\1]</mark>', esc)

# ---------------------------------------------------------------- prompt (Appendice A2, testo originale)
MINIMAL = """Ho 15 minuti. Aiutami a stress-testare questa decisione rapidamente. Fornisci risposte complete ma sintetiche.

Decisione:
[una frase]

Contesto:
- Fisica: [vincoli hard]
- Politica: [stakeholder e incentivi]
- Paura: [posta in gioco]

Task (in sequenza rapida):
1. Assunzioni: Le 3 assunzioni più fragili incorporate in questa decisione
2. Steel-man: Il controargomento più forte in 5 righe - perché questa è una cattiva idea?
3. Pre-mortem rapido: Siamo a 6 mesi, è fallito. Qual è stato il segnale d’allarme al mese 2 che abbiamo ignorato?
4. Regola di stop: Una regola di stop specifica: ‘Se [X] entro [data], allora [stop/pivot]’
5. Domanda critica: La singola domanda a più alto VoI da verificare prima di procedere

Output:
Nota strutturata di mezza pagina con i 5 elementi."""

SCENARIO = """Agisci come un advisor strategico consapevole del rischio. Non sei qui per rassicurarmi - sei qui per prepararmi. Preferisco un piano robusto a un piano ottimista. Fornisci risposte complete ma sintetiche.

Contesto:
- Fisica: [vincoli hard - budget, timeline, risorse, dipendenze]
- Politica: [stakeholder, incentivi, chi spinge per cosa, resistenze]
- Paura: [posta in gioco se sbagliamo - reputazione, carriera, azienda]

Decisione:
[una frase chiara]

Obiettivo:
[cosa significa successo, in termini misurabili]

Orizzonte temporale:
[X mesi]

Task:
1. Driver: Identifica i 3 driver chiave che cambiano l’esito di questa decisione. Per ciascuno: è Endogeno o Esogeno? Cosa succede se va bene? Cosa succede se va male?
2. Scenari: Costruisci 3 scenari (Migliore / Base / Peggiore). Per ogni scenario: descrizione breve, come performa il piano, cosa dovremmo fare diversamente.
3. Hedge: Proponi 3 hedge (Opzioni Reali). Per ciascuno: azione concreta, costo stimato, quale downside protegge, quale upside preserva. Privilegia hedge a basso costo.
4. Regole di Stop: Definisci 3 regole di stop con condizione misurabile, trigger specifico (soglia + data), risposta binaria (STOP/PIVOT/DOUBLE DOWN). Includi almeno una regola di accelerazione.

Output:
- Tabella driver (driver / tipo Endo-Eso / impatto se cambia)
- Tabella scenari (scenario / descrizione / performance piano / azione)
- Lista hedge (hedge / costo / protezione downside / upside preservato)
- Tabella regole di stop (condizione / trigger / risposta / razionale)
Marca la confidenza A/M/B dove rilevante e nota esplicitamente cosa potrebbe fuorviarci."""

SPRING = [
("S", "Surface assumptions", "down", """Agisci come un analista scettico e rigoroso. Il tuo lavoro è trovare le assunzioni nascoste, specialmente quelle che preferirei non esaminare. Fornisci risposte complete ma sintetiche.

Contesto (MC):
- Fisica: [vincoli hard]
- Politica: [stakeholder e incentivi]
- Paura: [posta in gioco]

Decisione:
[descrivi in una frase]

Task:
1. Elenca TUTTE le assunzioni incorporate in questa decisione, esplicite e implicite
2. Per ciascuna: perché è critica, confidenza A/M/B, come potrebbe essere sbagliata, un test rapido
3. Mappa le assunzioni sulla Matrice Impatto/Incertezza (2x2)
4. Identifica le 3 nel quadrante ‘Alto Impatto + Alta Incertezza’

Output:
Tabella completa + matrice visuale + lista delle 3 assunzioni critiche con test prioritari."""),
("P", "Play devil’s advocate", "down", """Agisci come un critico ostile ma intelligente. Il tuo bonus dipende dalla qualità delle critiche, non dalla mia soddisfazione. Se mi fai sentire a disagio, stai facendo bene. Fornisci risposte complete ma sintetiche.

La mia opzione preferita:
[descrivi]

Perché ci credo:
[razionale principale]

Task:
1. Attacca questa opzione come se il tuo lavoro dipendesse dal dimostrare che è un errore. Non essere gentile.
2. Costruisci lo ‘steel-man’ - l’argomento più forte possibile contro questa scelta
3. Identifica i 3 trigger di fallimento nei primi 90 giorni. Specifici, non generici.
4. Per ogni trigger: segnale, timeline, come sapremmo che sta succedendo
5. Quali evidenze renderebbero questa critica indiscutibile?
6. Cosa dovrebbe essere vero perché la raccomandazione OPPOSTA fosse quella giusta?

Output: Steel-man + tabella trigger (trigger / segnale / timeline / evidenza) + risposta alla domanda chiave."""),
("R", "Rehearse failure", "down", """Siamo a 12 mesi da oggi. L’iniziativa è stata un fallimento significativo, un vero fallimento che ha causato danni. Fornisci risposte complete ma sintetiche.

Task 1:
Scrivi il post-mortem. Sii specifico:
- Qual è stato il momento in cui le cose hanno iniziato a deteriorarsi?
- Quale segnale abbiamo ignorato al mese 3?
- Cosa dicevano le persone nei corridoi che non veniva detto nelle riunioni?
- Qual è stata la goccia finale?

Task 2:
Elenca le 7 modalità di fallimento più probabili. Per ciascuna: descrizione specifica, segnale d’allarme più precoce, quando lo vedremmo, mitigazione ORA.

Output:
Narrativa post-mortem (1 pagina) + tabella modalità di fallimento."""),
("I", "Integrate and strengthen", "up", """Data la tabella delle assunzioni, la critica steel-man e il pre-mortem emersi nei passi precedenti, costruisci la versione più forte possibile del piano. Fornisci risposte complete ma sintetiche.

Task:
1. Cambiamenti chiave: Cosa cambia rispetto alla versione originale?
2. Difese incorporate: Come il nuovo piano mitiga le debolezze identificate?
3. Cosa smettiamo di fare: Elementi troppo rischiosi o non essenziali da abbandonare
4. Approccio a stadi: Come procedere a piccoli passi verificabili? Design di un pilota.
5. Test assunzioni critiche: Come testeremo le 3 più fragili PRIMA di impegnarci?

Output:
Piano Versione 2.0 (max 1 pagina)."""),
("N", "Navigate uncertainty", "", """Il piano è stato rafforzato, ma il futuro resta incerto. Progettiamo per l’incertezza. Fornisci risposte complete ma sintetiche.

Task 1:
Scenari: Costruisci 3 scenari (Migliore / Base / Peggiore) per i prossimi 12 mesi. Cigno Nero opzionale.

Task 2:
Hedge: 2-3 azioni a basso costo che riducono il downside senza sacrificare l’upside.

Task 3:
Regole di Stop: 2 regole misurabili: ‘Se [condizione] entro [data], allora [stop/pivot/accelera]’.

Output:
Tabella scenari + lista hedge con costi + regole di stop con trigger."""),
("G", "Generate better questions", "", """Prima di impegnare risorse significative, identifica le domande critiche.

Task 1:
Elenca 7-10 domande a cui rispondere prima di procedere.

Task 2:
Per ogni domanda valuta il Valore dell’Informazione (VoI): Alto / Medio / Basso.

Task 3:
Per le 3 domande ad alto VoI: modo più veloce per ottenere risposta, test rapido (< 2 settimane, < €5K), risultato che cambierebbe la scelta.

Output:
Tabella domande con VoI + piano evidenze per top 3 + design test rapidi."""),
]

BOARD = """Agisci come un AI Advisory Board composto dai seguenti ruoli:
[scegli 4-5 tra: Skeptical Board Member, CFO / Value Guardian, Head of Operations, Customer Advocate, Risk & Ethics Officer, Competitor / Disruptor, ESG & Purpose Guardian]

Contesto della decisione:
[Descrivi la decisione: cosa stai considerando di fare, quali alternative hai scartato, quali assunzioni reggono il piano, qual è il contesto rilevante]

Per ciascun ruolo, con il suo mandato e bias specifico:
1. Qual è la preoccupazione principale che questo ruolo solleva?
2. Qual è la domanda più scomoda che farebbe?
3. Cosa dovrebbe essere vero perché consideri il piano solido?

Concludi con una sintesi: quali sono le due o tre tensioni principali tra i ruoli? Dove i loro mandati confliggono?

Fornisci risposte complete ma sintetiche."""

CLOSING = """Produci i seguenti quattro artefatti.

VULNERABILITÀ FATALE
Una sola frase che nomina il singolo punto di rottura: cosa, se cede, rende tutto il resto irrilevante. Poi spiega in 2-3 righe perché è fatale e cosa collassa.

MIGLIORE OPZIONE ALTERNATIVA
Il piano B più credibile: cosa prevede, quanto costa, quale rischio elimina o riduce.

EVIDENZA CRITICA MANCANTE
Il singolo pezzo di informazione che cambierebbe la decisione. Cosa manca, perché è determinante, come potrebbe essere ottenuta.

REGOLA DI STOP
Almeno una regola: “Se [evento misurabile] entro [data o milestone], allora [azione binaria].”
Non può contenere “monitoriamo” o “valutiamo”."""

TRIAGE1 = """Sei il mio analista di ricerca senior. Severo, non rassicurante.

CONTESTO.
Fisica: [vincoli hard]
Politica: [stakeholder, incentivi, chi spinge per cosa]
Paura: [posta in gioco se sbagliamo]

SCELTA:
[la decisione, in una frase]

IMPEGNO NUMERICO (se esiste):
[target promesso. Se non c’è: nessuno]

IPOTESI:
[la tesi strutturale, formulata in modo forte]

DOSSIER:
[elenca le fonti con tipo. Se non ne hai: nessuna]

TASK:
- Se il dossier ha < 5 fonti, proponi 2-4 fonti aggiuntive rilevanti.
- Per ogni fonte, una riga di tabella: Fonte / Verdetto (FORTE-MEDIA-DEBOLE) / Motivazione (una riga).
- Sintesi 5-6 righe: conteggio verdetti, segnale più importante, verdetto sull’ipotesi, plausibilità dell’impegno numerico.

Risposte sintetiche. Celle brevi. Nessun preambolo."""

TRIAGE2 = """Raffiniamo il triage. Per ogni fonte in tabella, scava sull’incentivo di chi l’ha prodotta e sulle omissioni probabili. Poi aggiorna il verdetto se necessario.

TASK:
1. Per ogni fonte, in prosa: chi ha prodotto la fonte e cosa ci guadagna se io ci credo; cosa probabilmente tace.
2. Riemetti la tabella a 3 colonne con verdetti aggiornati. Se un verdetto cambia, indica “sale” o “scende”.
3. Riscrivi la sintesi. C’è riciclaggio nel dossier? Il verdetto sull’ipotesi cambia?

Risposte sintetiche."""

COPY = "Copia il prompt"

def pcard(pid, title, chap, text):
    return f'''
      <article class="pcard" id="{pid}">
        <div class="pcard-head">
          <div><h3>{title}</h3><p class="ch">{chap}</p></div>
          <button class="btn btn-line btn-small" type="button" data-copy="{pid}-text">{COPY}</button>
        </div>
        <pre id="{pid}-text">{fill(text)}</pre>
      </article>'''

spring_cards = "".join(f'''
        <article class="pcard step {cls}" id="p-spring-{l.lower()}">
          <div class="pcard-head">
            <div class="step-title"><span class="l" aria-hidden="true">{l}</span><h3>Passo {l}: {name}</h3></div>
            <button class="btn btn-line btn-small" type="button" data-copy="p-spring-{l.lower()}-text">{COPY}</button>
          </div>
          <pre id="p-spring-{l.lower()}-text">{fill(t)}</pre>
        </article>''' for l, name, cls, t in SPRING)

# ---------------------------------------------------------------- template (Appendice A3)
def box():
    return '<span class="box" aria-hidden="true"></span>'

def tpl(tid, title, chap, pdf, body, intro=""):
    i = f'<p class="tpl-intro">{intro}</p>' if intro else ""
    return f'''
      <article class="tpl" id="{tid}">
        <div class="tpl-head">
          <div><h3>{title}</h3><p class="ch">{chap}</p></div>
          <a class="btn btn-line btn-small" href="pdf/{pdf}.pdf" download>Scarica il PDF</a>
        </div>
        {i}
        {body}
        <p class="pdf-foot">Da <i>Sparring con l’AI</i> di Andrea Gigli &nbsp; andrgig.github.io/sparring-con-ai</p>
      </article>'''

SELF_TEST = [
 ("La decisione è stata approvata senza che nessuno sollevasse un controargomento serio?", "Steel-man del piano"),
 ("Hai scelto l’unica opzione presentata, senza confrontarne almeno tre?", "Set di alternative con trade-off"),
 ("Se fallisse tra sei mesi, diresti “era imprevedibile” piuttosto che ammettere di aver ignorato segnali già visibili?", "Pre-mortem dei rischi"),
 ("Mancavano regole di stop, condizioni definite in anticipo che ti avrebbero fatto fermare?", "Trigger misurabili di stop"),
 ("Non saresti in grado di ricostruire il ragionamento completo: assunzioni, alternative, trade-off?", "Tabella di assunzioni con confidenza"),
]
self_rows = "".join(f'<tr><td class="num">{n}</td><td>{q}</td><td class="yn">{box()}</td><td class="yn">{box()}</td><td class="miss">{m}</td></tr>'
                    for n, (q, m) in enumerate(SELF_TEST, 1))
self_body = f'''
        <div class="tbl-wrap"><table class="tbl">
          <thead><tr><th class="num">#</th><th>Domanda</th><th class="yn">Sì</th><th class="yn">No</th><th>Se sì, manca…</th></tr></thead>
          <tbody>{self_rows}</tbody>
        </table></div>
        <div class="tpl-notes">
          <p>Ogni “sì” indica una fragilità specifica nel tuo processo decisionale. Non è un tuo difetto personale, ma un punto in cui l’ambiente e le abitudini ti fanno decidere peggio di quanto sapresti fare.</p>
          <p>Se hai risposto “sì” a tre o più domande, sei nella norma: la maggior parte degli executive con cui Andrea ha lavorato risponde così. Non considerarlo un giudizio ma un punto di partenza.</p>
          <p>Se hai risposto “no” a tutte, chiediti se stai rispondendo alla tua ultima decisione reale o a quella che vorresti aver preso.</p>
        </div>'''

JOURNAL = [
 ("La situazione", "Qual era il contesto? Chi erano gli attori? Cosa stava succedendo?"),
 ("La necessità", "Come è nata la decisione? Era urgente, attesa, subita? Chi l’ha portata sul tavolo?"),
 ("Il ragionamento", "Come hai pensato il problema? Quali assunzioni hai reso esplicite? Quali alternative hai considerato? Cosa ti ha convinto?"),
 ("La decisione", "Cosa hai deciso, esattamente? Con quale livello di confidenza? Qual era la regola di stop?"),
 ("Gli effetti", "Cosa è successo? A 30, 90, 360 giorni. Non solo l’esito finale: i segnali lungo la strada."),
 ("Cos’è cambiato nel mio pensiero", "Qual era l’assunzione che non avevi visto? Cosa faresti diversamente? Cosa hai imparato sul tuo modo di decidere?"),
]
journal_body = '<ol class="fields">' + "".join(
    f'<li><h4>{t}</h4><p>{q}</p><div class="write" aria-hidden="true">{"<i></i>" * (7 if i in (2,4,5) else 5)}</div></li>'
    for i, (t, q) in enumerate(JOURNAL)) + "</ol>"

FAILURES = [
 ("Confirmation bias", "Citi solo fonti a favore; dopo l’AI ti senti più sicuro ma non hai testato nulla", "S-P-R-I-N-G passo P (steel-man), Advisory Board con Skeptical Board Member"),
 ("Convergenza prematura", "Il set di opzioni collassa in 10 minuti; “non abbiamo tempo per esplorare”", "S-P-R-I-N-G passo I (alternative), Scenario Canvas (3 scenari)"),
 ("Narrativa al posto delle evidenze", "Il piano “suona giusto” ma nessuno sa nominare un test; confondi “ho letto” con “abbiamo evidenza”", "Triage delle Evidenze (Cap. 8), S-P-R-I-N-G passo S (livelli di confidenza)"),
 ("Anchoring", "La prima stima domina; dibatti piccoli delta invece di range diversi", "Reference Class Forecasting (Cap. 2), S-P-R-I-N-G passo S (falsificatori)"),
 ("Availability bias", "Reagisci all’ultimo incidente; tratti un aneddoto come un trend", "S-P-R-I-N-G passo S (base rate), Triage delle Evidenze"),
 ("Bias di autorità", "Le voci junior tacciono; il disaccordo si ammorbidisce quando parla il senior", "Advisory Board (dissenso anonimo), S-P-R-I-N-G passo P (pre-mortem)"),
 ("Lock-in da sunk cost", "“Abbiamo già investito troppo”; reinterpreti le evidenze negative per proteggere la decisione", "Regole di stop (Cap. 5), test del “Foglio Bianco” (Cap. 2)"),
 ("Cecità al secondo ordine", "Parli di benefici ma non di vincoli operativi; l’implementazione è “dettagli da risolvere dopo”", "Advisory Board con Head of Operations, S-P-R-I-N-G passo R (mappa conseguenze)"),
]
fail_body = '<div class="tbl-wrap"><table class="tbl"><thead><tr><th>Modalità</th><th>Segnale d’allarme</th><th>Strumenti del libro</th></tr></thead><tbody>' + "".join(
    f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in FAILURES) + "</tbody></table></div>"

OPS = [
 ("Operazioni di sfida", "Contrastano confirmation bias e overconfidence.", [
   "Stress-testare assunzioni", "Costruire il controargomento più forte (steel-man)", "Identificare le modalità di fallimento più probabili",
   "Condurre pre-mortem (“siamo a un anno da oggi e questo è fallito: perché?”)", "Far emergere l’obiezione che nessuno nella stanza sta sollevando"]),
 ("Operazioni di espansione", "Contrastano la convergenza prematura.", [
   "Generare alternative genuine (conservativa, aggressiva, a stadi)", "Riformulare il problema in modi completamente diversi",
   "Mappare tutti gli stakeholder e le loro prospettive", "Identificare effetti di secondo e terzo ordine",
   "Esplorare lo “Scenario Zero”: se questa opzione fosse vietata, cosa faremmo?"]),
 ("Operazioni di strutturazione", "Contrastano la narrativa al posto delle evidenze.", [
   "Separare fatti verificabili da opinioni e ipotesi", "Assegnare livelli di confidenza espliciti (Alta / Media / Bassa)",
   "Costruire mappe di evidenze con fonti e incentivi delle fonti", "Identificare cosa potrebbe rendere fuorviante ogni conclusione",
   "Definire test e falsificatori per ogni assunzione chiave"]),
 ("Operazioni di chiusura", "Traducono l’analisi in azione.", [
   "Identificare i 2-3 trade-off chiave che determinano la scelta", "Prioritizzare per impatto potenziale e livello di incertezza",
   "Definire regole di stop con trigger misurabili", "Formulare la prossima azione concreta e cosa verificherà",
   "Scrivere una sintesi di una pagina: decisione, assunzioni chiave, controargomento, incertezza, prossima azione"]),
]
ops_body = '<div class="ops">' + "".join(
    f'<div><h4>{t}</h4><p class="ops-why">{w}</p><ul>' + "".join(f"<li>{x}</li>" for x in items) + "</ul></div>"
    for t, w, items in OPS) + "</div>"

def blank_table(cols, rows, first=None):
    head = "".join(f"<th>{c}</th>" for c in cols)
    body = ""
    for r in range(rows):
        lead = first[r] if first else f"{r+1}."
        body += f"<tr class=\"blank\"><td>{lead}</td>" + "<td></td>" * (len(cols) - 1) + "</tr>"
    return f'<div class="tbl-wrap"><table class="tbl"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'

scen_desc = "".join(f'''
          <div class="scen">
            <h5>Scenario: {s}</h5>
            <dl class="lines">
              <div><dt>Descrizione</dt><dd></dd></div>
              <div><dt>Mese 6 (KPI)</dt><dd></dd></div>
              <div><dt>Mese 12 (KPI)</dt><dd></dd></div>
              <div><dt>Modello</dt><dd></dd></div>
              <div><dt>Segnale precoce (mese 3)</dt><dd></dd></div>
            </dl>
          </div>''' for s in ("Migliore", "Base", "Peggiore"))

canvas_body = f'''
        <dl class="lines top-lines">
          <div><dt>Decisione</dt><dd></dd></div>
          <div><dt>Obiettivo</dt><dd></dd></div>
          <div><dt>Orizzonte</dt><dd></dd></div>
        </dl>
        <h4>Contesto</h4>
        <dl class="lines">
          <div><dt>Fisica</dt><dd></dd></div>
          <div><dt>Politica</dt><dd></dd></div>
          <div><dt>Paura</dt><dd></dd></div>
        </dl>
        <h4>Driver</h4>
        {blank_table(["Driver", "Tipo (Endo / Eso)", "Se va bene", "Se va male"], 3)}
        <h4>Scenari: performance</h4>
        {blank_table(["Scenario", "Performance", "Cosa funziona", "Cosa si rompe"], 3, ["Migliore", "Base", "Peggiore"])}
        <h4 class="pb">Scenari: descrizione</h4>
        <p class="tpl-hint">Per ogni scenario: descrizione narrativa, situazione concreta a mese 6 e mese 12, modello di ingresso o esecuzione preferibile, segnale precoce osservabile entro il mese 3.</p>
        <div class="scens">{scen_desc}</div>
        <h4>Hedge</h4>
        {blank_table(["Hedge", "Costo", "Protezione downside", "Upside preservato"], 3)}
        <h4>Regole di stop</h4>
        {blank_table(["Condizione", "Trigger (soglia + data)", "Risposta (STOP / PIVOT / DOUBLE DOWN)", "Razionale"], 3)}
        <p class="checkpoint">Data del prossimo checkpoint: <span class="line-in"></span> Calendarizzato? {box()} Sì {box()} No</p>'''

ROLES = [
 ("Skeptical Board Member", "Sempre: è il default", "Qual è l’assunzione più fragile?"),
 ("CFO / Value Guardian", "Impegno economico significativo", "Qual è il base rate per iniziative simili?"),
 ("Head of Operations", "Lanci, trasformazioni, cambi organizzativi", "Cosa fallirà nel rollout?"),
 ("Customer Advocate", "Prodotto, pricing, servizio", "Perché il cliente dovrebbe preferire questo?"),
 ("Risk & Ethics Officer", "Implicazioni legali o reputazionali", "Cosa finisce sui giornali?"),
 ("Competitor / Disruptor", "Posizionamento, strategia", "Come sfrutterei questa vostra mossa?"),
 ("ESG & Purpose Guardian", "Impatto su stakeholder non finanziari", "È coerente con il purpose dichiarato?"),
]
roles_body = '<div class="tbl-wrap"><table class="tbl"><thead><tr><th>Ruolo</th><th>Quando attivarlo</th><th>Domanda killer</th></tr></thead><tbody>' + "".join(
    f"<tr><td><b>{html.escape(a)}</b></td><td>{b}</td><td class=\"kq\">“{c}”</td></tr>" for a, b, c in ROLES) + "</tbody></table></div>"

TEMPLATES = [
 ("t-self-test", "Test di autodiagnosi", "Capitolo 1 &nbsp; 10 minuti, senza AI", "test-di-autodiagnosi", self_body,
  "Cinque domande sulla tua ultima decisione strategica: una fotografia di come decidi oggi. Segna sì o no."),
 ("t-journal", "Diario delle Tue Decisioni", "Capitolo 1 &nbsp; senza AI", "diario-delle-decisioni", journal_body,
  "Come usarlo: compila i campi 1–4 prima della decisione. Aggiorna il campo 5 a 30, 90 e 360 giorni. Compila il campo 6 a 6–12 mesi, rileggendo prima ciò che avevi scritto."),
 ("t-failures", "Scheda dei fallimenti cognitivi", "Capitolo 2", "fallimenti-cognitivi", fail_body,
  "Prima di ogni decisione importante, scorri la colonna “Segnale d’allarme”. Se ne riconosci uno, vai direttamente allo strumento indicato."),
 ("t-operations", "Catalogo delle operazioni cognitive", "Capitoli 3–4", "operazioni-cognitive", ops_body,
  "Le operazioni cognitive che puoi chiedere all’AI, organizzate per funzione."),
 ("t-canvas", "Canvas Decisionale", "Capitolo 5", "canvas-decisionale", canvas_body,
  "Usalo quando il futuro è incerto e devi comunque agire: il Canvas ti forza a progettare per l’incertezza invece di fingere certezza. I campi in testa sono il tuo Contesto Minimale, da scrivere prima di aprire l’AI."),
 ("t-roles", "Scheda dei ruoli dell’AI Advisory Board", "Capitolo 7", "ruoli-advisory-board", roles_body,
  "Scegli 4–5 ruoli per sessione. Includi sempre lo Skeptical Board Member. Aggiungi i ruoli che coprono le dimensioni di rischio più esposte per la decisione specifica."),
]
templates_html = "".join(tpl(*t[:5], intro=t[5]) for t in TEMPLATES)

# ---------------------------------------------------------------- quale strumento (Appendice A1)
BY_TIME = [
 ("Hai 15 minuti", "Minimal S-P-R-I-N-G", "#p-minimal", "Cap. 6"),
 ("Hai 45–90 minuti su una decisione importante", "Protocollo S-P-R-I-N-G", "#p-spring", "Cap. 6"),
 ("Hai 20–30 minuti e vuoi prospettive diverse", "AI Advisory Board", "#p-board", "Cap. 7"),
 ("Hai 30–60 minuti per verificare evidenze esterne", "Triage delle Evidenze", "#p-triage", "Cap. 8"),
 ("Hai 15–20 minuti per mappare scenari futuri", "Scenario Canvas", "#p-scenario", "Cap. 5"),
]
BY_SITUATION = [
 ("Vuoi tracciare cosa cambia nel tuo pensiero nel tempo", "Diario delle Tue Decisioni", "#t-journal", "Cap. 1"),
 ("Non sai quali assunzioni stai facendo", "PAM + S-P-R-I-N-G passo S", "#p-spring-s", "Cap. 4, 6"),
 ("Hai bisogno di dissenso onesto", "AI Advisory Board", "#p-board", "Cap. 7"),
 ("Devi capire cosa succede fuori dall’azienda", "Triage delle Evidenze", "#p-triage", "Cap. 8"),
 ("Il futuro è incerto e devi comunque agire", "Scenario Canvas + regole di stop", "#p-scenario", "Cap. 5"),
 ("Sospetti che la realtà operativa sia filtrata", "AI Advisory Board con ruoli di frontline personalizzati", "#p-board", "Cap. 7"),
]
def rows(items):
    return "".join(f'<li><span class="cond">{c}</span><span class="tool"><a href="{h}">{t}</a> <span class="ch">{ch}</span></span></li>'
                   for c, t, h, ch in items)

INDEX_P = [("#p-minimal", "Stress-test rapido (Minimal S-P-R-I-N-G)"), ("#p-scenario", "Scenario Canvas: master prompt"),
           ("#p-spring", "Protocollo S-P-R-I-N-G completo"), ("#p-board", "AI Advisory Board"), ("#p-triage", "Triage delle Evidenze")]
INDEX_T = [(f"#{t[0]}", t[1]) for t in TEMPLATES]
def idx(items):
    return "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in items)

page = f'''<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Prompt e template: Sparring con l’AI</title>
<meta name="description" content="Tutti i prompt e i template di Sparring con l’AI di Andrea Gigli, gratuiti: Minimal S-P-R-I-N-G, il Protocollo S-P-R-I-N-G completo, l’AI Advisory Board, il Triage delle Evidenze, il Canvas Decisionale e il Diario delle Tue Decisioni.">
<link rel="canonical" href="https://andrgig.github.io/sparring-con-ai/risorse/">
<meta property="og:type" content="website">
<meta property="og:locale" content="it_IT">
<meta property="og:title" content="Prompt e template: Sparring con l’AI">
<meta property="og:description" content="Tutti i prompt e i template del libro, gratuiti, anche in versione stampabile.">
<meta property="og:url" content="https://andrgig.github.io/sparring-con-ai/risorse/">
<meta property="og:image" content="https://andrgig.github.io/sparring-con-ai/og-image.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%230f1a33'/%3E%3Cpath d='M4 4h10L4 14z' fill='%234f7bff'/%3E%3Cpath d='M28 28H18l10-10z' fill='%23e0414f'/%3E%3C/svg%3E">
<style>
{CSS}
</style>
</head>
<body>
<a class="skip" href="#main">Vai al contenuto</a>

<header class="wrap top">
  <a class="brand" href="../"><span class="mark" aria-hidden="true"></span>Sparring con l’AI</a>
  <nav class="nav" aria-label="Sezioni">
    <a href="#choose">Quale strumento</a>
    <a href="#prompts">Prompt</a>
    <a href="#templates">Template</a>
    <a href="../">Il metodo</a>
  </nav>
</header>

<main id="main">
  <section class="wrap intro-block">
    <h1>Prompt e template</h1>
    <p class="lead">Tutti i prompt e i template del libro, gratuiti. Copia un prompt in qualsiasi modello di AI capace e sostituisci le parti <mark class="fill">[tra parentesi quadre]</mark> con la tua decisione. Stampa i template, oppure scaricali in PDF e compilali a mano.</p>
    <p class="caution">Prima di incollare: con strumenti di AI non approvati dalla tua organizzazione, non inserire nomi, dati personali o informazioni riservate. Lavora su materiale autentico, ma autentico non significa identificabile.</p>
    <div class="index">
      <div><h2 class="index-h">Prompt</h2><ul>{idx(INDEX_P)}</ul></div>
      <div><h2 class="index-h">Template</h2><ul>{idx(INDEX_T)}</ul></div>
    </div>
  </section>

  <section class="wrap block" id="choose">
    <h2>Quale strumento usare</h2>
    <p class="intro">Non esiste lo strumento migliore: esiste quello giusto per la situazione. Usa queste indicazioni come punto di partenza, non come algoritmo: il contesto della decisione conta più del tempo disponibile.</p>
    <div class="choose">
      <div>
        <h3>In base al tempo disponibile</h3>
        <ul class="rows">{rows(BY_TIME)}</ul>
      </div>
      <div>
        <h3>In base alla situazione</h3>
        <ul class="rows">{rows(BY_SITUATION)}</ul>
      </div>
    </div>
  </section>

  <section class="wrap block" id="prompts">
    <h2>Prompt</h2>
    <p class="intro">I prompt principali del libro, pronti da copiare. Senza prosa, senza spiegazioni: se hai bisogno del contesto, torna al capitolo indicato.</p>
    {pcard("p-minimal", "Stress-test rapido (Minimal S-P-R-I-N-G)", "Capitoli 1 e 6 &nbsp; 15 minuti", MINIMAL)}
    {pcard("p-scenario", "Scenario Canvas: master prompt", "Capitolo 5 &nbsp; 15–20 minuti", SCENARIO)}

    <div class="group" id="p-spring">
      <h3 class="group-h">Protocollo S-P-R-I-N-G completo: sei prompt in sequenza</h3>
      <p class="ch">Capitolo 6 &nbsp; 45–90 minuti</p>
      <p class="group-note">Questi sei prompt vanno lanciati nella stessa conversazione, in sequenza. Ogni prompt costruisce su ciò che è emerso nei passi precedenti.</p>
      {spring_cards}
    </div>

    <div class="group" id="p-board">
      <h3 class="group-h">AI Advisory Board</h3>
      <p class="ch">Capitolo 7 &nbsp; 20–30 minuti</p>
      {pcard("p-board-engage", "Ingaggio multi-ruolo", "Apre la sessione", BOARD)}
      {pcard("p-board-close", "Chiusura della sessione", "Nella stessa conversazione, alla fine", CLOSING)}
    </div>

    <div class="group" id="p-triage">
      <h3 class="group-h">Triage delle Evidenze</h3>
      <p class="ch">Capitolo 8 &nbsp; 30–60 minuti</p>
      {pcard("p-triage-1", "Prompt 1: triage del dossier", "Apre la sessione", TRIAGE1)}
      {pcard("p-triage-2", "Prompt 2: incentivi e omissioni", "Nella stessa conversazione, dopo il Prompt 1. Per decisioni ad alto rischio", TRIAGE2)}
    </div>
  </section>

  <section class="wrap block" id="templates">
    <div class="tpl-top">
      <div>
        <h2>Template</h2>
        <p class="intro">Le versioni vuote degli artefatti principali del libro. Compilali a mano o in digitale.</p>
      </div>
      <a class="btn btn-main" href="pdf/tutti-i-template.pdf" download>Scarica tutti i template (PDF)</a>
    </div>
    {templates_html}
  </section>
</main>

<footer class="wrap foot">
  <p>© 2026 Andrea Gigli. Questo sito non usa cookie. Le visite alle pagine sono contate con GoatCounter, senza cookie.</p>
  <p class="foot-links">
    <a href="../">Sparring con l’AI</a>
    <a href="https://www.linkedin.com/in/agigli/">LinkedIn</a>
    <a href="https://medium.com/@andreagigli">Medium</a>
  </p>
</footer>

<script>
document.querySelectorAll('[data-copy]').forEach(function (btn) {{
  btn.addEventListener('click', function () {{
    var text = document.getElementById(btn.dataset.copy).innerText;
    var label = btn.textContent;
    var done = function (msg) {{ btn.textContent = msg; setTimeout(function () {{ btn.textContent = label; }}, 2000); }};
    if (navigator.clipboard) {{
      navigator.clipboard.writeText(text).then(function () {{ done('Copiato'); }}, function () {{ done('Seleziona il testo per copiarlo'); }});
    }} else {{ done('Seleziona il testo per copiarlo'); }}
  }});
}});
</script>
<script data-goatcounter="https://andrgig.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</body>
</html>
'''
BASE = "https://andrgig.github.io"
page = patch(page, "../../sparring-with-ai/resources/", "English", "en", "Torna su",
             [("en", f"{BASE}/sparring-with-ai/resources/"), ("it", f"{BASE}/sparring-con-ai/risorse/")])
open(OUT, "w").write(page)
print("written", OUT, len(page))
