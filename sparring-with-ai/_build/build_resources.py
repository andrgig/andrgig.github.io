"""Builds sparring-with-ai/resources/index.html from the English prompts and templates."""
import html, re, sys
sys.path.insert(0, __import__("os").path.dirname(__file__))
from nav_patch import patch

OUT = sys.argv[1]

def fill(text):
    """Escape a prompt and highlight the [placeholders] the reader replaces."""
    esc = html.escape(text.strip("\n"), quote=False)
    return re.sub(r"\[([^\]]+)\]", r'<mark class="fill">[\1]</mark>', esc)

# ---------------------------------------------------------------- prompts
MINIMAL = """I have 15 minutes. Help me stress-test this decision quickly. Give complete but concise answers.

Decision:
[one sentence]

Context:
- Physics: [hard constraints]
- Politics: [stakeholders and incentives]
- Fear: [what's at stake]

Tasks (in quick sequence):
1. Assumptions: the 3 most fragile assumptions built into this decision
2. Steel-man: the strongest counter-argument in 5 lines. Why is this a bad idea?
3. Quick pre-mortem: it's 6 months from now and it has failed. What was the warning sign at month 2 that we ignored?
4. Stop rule: one specific stop rule: "If [X] by [date], then [stop/pivot]"
5. Critical question: the single question with the highest value of information (VoI) to check before going ahead

Output:
A structured half-page note with the 5 elements."""

SCENARIO = """Act as a risk-aware strategic advisor. You are not here to reassure me; you are here to prepare me. I prefer a robust plan to an optimistic one. Give complete but concise answers.

Context:
- Physics: [hard constraints: budget, timeline, resources, dependencies]
- Politics: [stakeholders, incentives, who is pushing for what, resistance]
- Fear: [what's at stake if we get it wrong: reputation, career, company]

Decision:
[one clear sentence]

Goal:
[what success means, in measurable terms]

Time horizon:
[X months]

Tasks:
1. Drivers: identify the 3 key drivers that change the outcome of this decision. For each: is it endogenous or exogenous? What happens if it goes well? What happens if it goes badly?
2. Scenarios: build 3 scenarios (best / base / worst). For each: a short description, how the plan performs, what we should do differently.
3. Hedges: propose 3 hedges (real options). For each: concrete action, estimated cost, which downside it protects against, which upside it preserves. Favour low-cost hedges.
4. Stop rules: define 3 stop rules, each with a measurable condition, a specific trigger (threshold + date) and a binary response (STOP / PIVOT / DOUBLE DOWN). Include at least one acceleration rule.

Output:
- Drivers table (driver / endogenous or exogenous / impact if it changes)
- Scenarios table (scenario / description / plan performance / action)
- Hedges list (hedge / cost / downside protection / upside preserved)
- Stop rules table (condition / trigger / response / rationale)
Mark confidence H/M/L where relevant and state explicitly what could mislead us."""

SPRING = [
("S", "Surface assumptions", "down", """Act as a sceptical, rigorous analyst. Your job is to find the hidden assumptions, especially the ones I would rather not examine. Give complete but concise answers.

Context (Minimal Context):
- Physics: [hard constraints]
- Politics: [stakeholders and incentives]
- Fear: [what's at stake]

Decision:
[describe it in one sentence]

Tasks:
1. List ALL the assumptions built into this decision, explicit and implicit
2. For each: why it is critical, confidence H/M/L, how it could be wrong, a quick test
3. Map the assumptions on an Impact/Uncertainty matrix (2x2)
4. Identify the 3 in the "high impact + high uncertainty" quadrant

Output:
Full table + visual matrix + list of the 3 critical assumptions with priority tests."""),
("P", "Play devil’s advocate", "down", """Act as a hostile but intelligent critic. Your bonus depends on the quality of your criticism, not on my satisfaction. If you make me uncomfortable, you're doing it right. Give complete but concise answers.

My preferred option:
[describe it]

Why I believe in it:
[main rationale]

Tasks:
1. Attack this option as if your job depended on proving it's a mistake. Don't be kind.
2. Build the steel-man: the strongest possible argument against this choice
3. Identify 3 failure triggers in the first 90 days. Specific, not generic.
4. For each trigger: signal, timeline, how we would know it's happening
5. What evidence would make this criticism indisputable?
6. What would have to be true for the OPPOSITE recommendation to be the right one?

Output:
Steel-man + triggers table (trigger / signal / timeline / evidence) + answer to the key question."""),
("R", "Rehearse failure", "down", """It is 12 months from today. The initiative was a significant failure, a real failure that caused damage. Give complete but concise answers.

Task 1:
Write the post-mortem. Be specific:
- When did things start to deteriorate?
- Which signal did we ignore at month 3?
- What were people saying in the corridors that wasn't said in meetings?
- What was the final straw?

Task 2:
List the 7 most likely failure modes. For each: a specific description, the earliest warning sign, when we would see it, mitigation NOW.

Output:
Post-mortem narrative (1 page) + failure modes table."""),
("I", "Integrate and strengthen", "up", """Given the assumptions table, the steel-man critique and the pre-mortem from the previous steps, build the strongest possible version of the plan. Give complete but concise answers.

Tasks:
1. Key changes: what changes from the original version?
2. Built-in defences: how does the new plan mitigate the weaknesses identified?
3. What we stop doing: elements that are too risky or not essential, to drop
4. Staged approach: how can we move in small, verifiable steps? Design a pilot.
5. Testing critical assumptions: how will we test the 3 most fragile ones BEFORE committing?

Output:
Plan version 2.0 (one page max)."""),
("N", "Navigate uncertainty", "", """The plan has been strengthened, but the future is still uncertain. Let's design for uncertainty. Give complete but concise answers.

Task 1:
Scenarios: build 3 scenarios (best / base / worst) for the next 12 months. Black swan optional.

Task 2:
Hedges: 2-3 low-cost actions that reduce the downside without giving up the upside.

Task 3:
Stop rules: 2 measurable rules: "If [condition] by [date], then [stop/pivot/accelerate]".

Output:
Scenarios table + hedges list with costs + stop rules with triggers."""),
("G", "Generate better questions", "", """Before committing significant resources, identify the critical questions.

Task 1:
List 7-10 questions to answer before going ahead.

Task 2:
For each question, rate its value of information (VoI): high / medium / low.

Task 3:
For the 3 high-VoI questions: the fastest way to get an answer, a quick test (under 2 weeks, under €5K), the result that would change the choice.

Output:
Questions table with VoI + evidence plan for the top 3 + quick test designs."""),
]

BOARD = """Act as an AI Advisory Board made up of the following roles:
[choose 4-5 from: Skeptical Board Member, CFO / Value Guardian, Head of Operations, Customer Advocate, Risk & Ethics Officer, Competitor / Disruptor, ESG & Purpose Guardian]

Decision context:
[describe the decision: what you are considering doing, which alternatives you have ruled out, which assumptions hold the plan up, what context matters]

For each role, with its own mandate and specific bias:
1. What is the main concern this role raises?
2. What is the most uncomfortable question it would ask?
3. What would have to be true for it to consider the plan solid?

Close with a synthesis: what are the two or three main tensions between the roles? Where do their mandates conflict?

Give complete but concise answers."""

CLOSING = """Produce the following four artefacts.

FATAL VULNERABILITY
One sentence naming the single breaking point: the thing that, if it gives way, makes everything else irrelevant. Then explain in 2-3 lines why it is fatal and what collapses.

BEST ALTERNATIVE OPTION
The most credible plan B: what it involves, what it costs, which risk it removes or reduces.

MISSING CRITICAL EVIDENCE
The single piece of information that would change the decision. What is missing, why it is decisive, how it could be obtained.

STOP RULE
At least one rule: "If [measurable event] by [date or milestone], then [binary action]."
It cannot contain "we'll monitor" or "we'll evaluate"."""

TRIAGE1 = """You are my senior research analyst. Strict, not reassuring.

CONTEXT
Physics: [hard constraints]
Politics: [stakeholders, incentives, who is pushing for what]
Fear: [what's at stake if we get it wrong]

CHOICE:
[the decision, in one sentence]

NUMERICAL COMMITMENT (if any):
[the promised target. If there is none: none]

HYPOTHESIS:
[the structural thesis, stated strongly]

DOSSIER:
[list the sources with their type. If you have none: none]

TASKS:
- If the dossier has fewer than 5 sources, suggest 2-4 relevant additional sources.
- For each source, one table row: Source / Verdict (STRONG-MEDIUM-WEAK) / Reason (one line).
- A 5-6 line summary: count of verdicts, most important signal, verdict on the hypothesis, plausibility of the numerical commitment.

Short answers. Short cells. No preamble."""

TRIAGE2 = """Let's refine the triage. For each source in the table, dig into the incentive of whoever produced it and into what it probably leaves out. Then update the verdict if needed.

TASKS:
1. For each source, in prose: who produced it and what they gain if I believe it; what it probably leaves out.
2. Reissue the 3-column table with updated verdicts. If a verdict changes, mark it "up" or "down".
3. Rewrite the summary. Is there evidence laundering in the dossier (the same original claim repeated as if it came from several sources)? Does the verdict on the hypothesis change?

Short answers."""

def pcard(pid, title, chap, text, note=""):
    n = f'<p class="pnote">{note}</p>' if note else ""
    return f'''
      <article class="pcard" id="{pid}">
        <div class="pcard-head">
          <div><h3>{title}</h3><p class="ch">{chap}</p></div>
          <button class="btn btn-line btn-small" type="button" data-copy="{pid}-text">Copy prompt</button>
        </div>
        {n}<pre id="{pid}-text">{fill(text)}</pre>
      </article>'''

spring_cards = "".join(f'''
        <article class="pcard step {cls}" id="p-spring-{l.lower()}">
          <div class="pcard-head">
            <div class="step-title"><span class="l" aria-hidden="true">{l}</span><h3>Step {l}: {name}</h3></div>
            <button class="btn btn-line btn-small" type="button" data-copy="p-spring-{l.lower()}-text">Copy prompt</button>
          </div>
          <pre id="p-spring-{l.lower()}-text">{fill(t)}</pre>
        </article>''' for l, name, cls, t in SPRING)

# ---------------------------------------------------------------- templates
def box():
    return '<span class="box" aria-hidden="true"></span>'

def tpl(tid, title, chap, pdf, body, intro=""):
    i = f'<p class="tpl-intro">{intro}</p>' if intro else ""
    return f'''
      <article class="tpl" id="{tid}">
        <div class="tpl-head">
          <div><h3>{title}</h3><p class="ch">{chap}</p></div>
          <a class="btn btn-line btn-small" href="pdf/{pdf}.pdf" download>Download PDF</a>
        </div>
        {i}
        {body}
        <p class="pdf-foot">From <i>Sparring with AI</i> by Andrea Gigli &nbsp; andrgig.github.io/sparring-with-ai</p>
      </article>'''

SELF_TEST = [
 ("Was the decision approved without anyone raising a serious counter-argument?", "A steel-man of the plan"),
 ("Did you choose the only option presented, without comparing at least three different paths?", "A set of alternatives with trade-offs"),
 ("If the decision failed in six months, would you say “it was unpredictable” rather than admit you had ignored signals that were already visible?", "A pre-mortem of the risks"),
 ("Were stop rules missing: conditions defined in advance that would have made you stop and reconsider?", "Measurable stop triggers"),
 ("Would you be unable to reconstruct the full reasoning: assumptions, alternatives considered, trade-offs weighed?", "A table of assumptions with confidence levels"),
]
self_rows = "".join(f'<tr><td class="num">{n}</td><td>{q}</td><td class="yn">{box()}</td><td class="yn">{box()}</td><td class="miss">{m}</td></tr>'
                    for n, (q, m) in enumerate(SELF_TEST, 1))
self_body = f'''
        <div class="tbl-wrap"><table class="tbl">
          <thead><tr><th class="num">#</th><th>Question</th><th class="yn">Yes</th><th class="yn">No</th><th>If yes, what’s missing</th></tr></thead>
          <tbody>{self_rows}</tbody>
        </table></div>
        <div class="tpl-notes">
          <p>Every “yes” points to a specific fragility in your decision process. It is not a personal flaw, but a point where the environment and your habits make you decide worse than you could.</p>
          <p>If you answered “yes” to three or more questions, you are in good company: most executives Andrea has worked with answer this way. Treat it as a starting point, not a verdict.</p>
          <p>If you answered “no” to all of them, ask yourself whether you are answering about your last real decision or the one you wish you had made.</p>
        </div>'''

JOURNAL = [
 ("The situation", "What was the context? Who were the players? What was going on?", "before"),
 ("The need", "How did the decision come about? Was it urgent, expected, imposed? Who brought it to the table?", "before"),
 ("The reasoning", "How did you think about the problem? Which assumptions did you make explicit? Which alternatives did you consider? What convinced you?", "before"),
 ("The decision", "What exactly did you decide? With what level of confidence? What was the stop rule?", "before"),
 ("The effects", "What happened? At 30, 90 and 360 days. Not only the final outcome: the signals along the way.", "after"),
 ("What changed in my thinking", "What was the assumption you hadn’t seen? What would you do differently? What did you learn about the way you decide?", "after"),
]
journal_body = '<ol class="fields">' + "".join(
    f'<li><h4>{t}</h4><p>{q}</p><div class="write" aria-hidden="true">{"<i></i>" * (7 if i in (2,4,5) else 5)}</div></li>'
    for i, (t, q, _) in enumerate(JOURNAL)) + "</ol>"

FAILURES = [
 ("Confirmation bias", "You only cite sources in favour; after using AI you feel more certain but have tested nothing", "S-P-R-I-N-G step P (steel-man); Advisory Board with the Skeptical Board Member"),
 ("Premature convergence", "The set of options collapses in 10 minutes; “we don’t have time to explore”", "S-P-R-I-N-G step I (alternatives); Scenario Canvas (3 scenarios)"),
 ("Narrative instead of evidence", "The plan “sounds right” but nobody can name a test; you confuse “I read it” with “we have evidence”", "Evidence Triage (Ch. 8); S-P-R-I-N-G step S (confidence levels)"),
 ("Anchoring", "The first estimate dominates; you debate small deltas instead of different ranges", "Reference class forecasting (Ch. 2); S-P-R-I-N-G step S (falsifiers)"),
 ("Availability bias", "You react to the latest incident; you treat an anecdote as a trend", "S-P-R-I-N-G step S (base rates); Evidence Triage"),
 ("Authority bias", "Junior voices go quiet; disagreement softens when the senior person speaks", "Advisory Board (anonymous dissent); S-P-R-I-N-G step P (pre-mortem)"),
 ("Sunk cost lock-in", "“We’ve already invested too much”; you reinterpret negative evidence to protect the decision", "Stop rules (Ch. 5); the “blank sheet” test (Ch. 2)"),
 ("Second-order blindness", "You talk about benefits but not operational constraints; implementation is “details to sort out later”", "Advisory Board with the Head of Operations; S-P-R-I-N-G step R (consequence map)"),
]
fail_body = '<div class="tbl-wrap"><table class="tbl"><thead><tr><th>Failure mode</th><th>Warning sign</th><th>Tools in the book</th></tr></thead><tbody>' + "".join(
    f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in FAILURES) + "</tbody></table></div>"

OPS = [
 ("Challenge operations", "counter confirmation bias and overconfidence", [
   "Stress-test assumptions", "Build the strongest counter-argument (steel-man)", "Identify the most likely failure modes",
   "Run a pre-mortem (“it’s a year from now and this has failed: why?”)", "Surface the objection nobody in the room is raising"]),
 ("Expansion operations", "counter premature convergence", [
   "Generate genuine alternatives (conservative, aggressive, staged)", "Reframe the problem in completely different ways",
   "Map all the stakeholders and their perspectives", "Identify second- and third-order effects",
   "Explore “Scenario Zero”: if this option were forbidden, what would we do?"]),
 ("Structuring operations", "counter narrative over evidence", [
   "Separate verifiable facts from opinions and hypotheses", "Assign explicit confidence levels (high / medium / low)",
   "Build evidence maps with sources and the sources’ incentives", "Identify what could make each conclusion misleading",
   "Define tests and falsifiers for every key assumption"]),
 ("Closing operations", "turn analysis into action", [
   "Identify the 2-3 key trade-offs that drive the choice", "Prioritise by potential impact and level of uncertainty",
   "Define stop rules with measurable triggers", "State the next concrete action and what it will verify",
   "Write a one-page summary: decision, key assumptions, counter-argument, uncertainty, next action"]),
]
ops_body = '<div class="ops">' + "".join(
    f'<div><h4>{t}</h4><p class="ops-why">They {w}.</p><ul>' + "".join(f"<li>{x}</li>" for x in items) + "</ul></div>"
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
              <div><dt>Description</dt><dd></dd></div>
              <div><dt>Month 6 (KPIs)</dt><dd></dd></div>
              <div><dt>Month 12 (KPIs)</dt><dd></dd></div>
              <div><dt>Model</dt><dd></dd></div>
              <div><dt>Early signal (month 3)</dt><dd></dd></div>
            </dl>
          </div>''' for s in ("best", "base", "worst"))

canvas_body = f'''
        <dl class="lines top-lines">
          <div><dt>Decision</dt><dd></dd></div>
          <div><dt>Goal</dt><dd></dd></div>
          <div><dt>Horizon</dt><dd></dd></div>
        </dl>
        <h4>Context</h4>
        <dl class="lines">
          <div><dt>Physics</dt><dd></dd></div>
          <div><dt>Politics</dt><dd></dd></div>
          <div><dt>Fear</dt><dd></dd></div>
        </dl>
        <h4>Drivers</h4>
        {blank_table(["Driver", "Type (endo / exo)", "If it goes well", "If it goes badly"], 3)}
        <h4>Scenarios: performance</h4>
        {blank_table(["Scenario", "Performance", "What works", "What breaks"], 3, ["Best", "Base", "Worst"])}
        <h4 class="pb">Scenarios: description</h4>
        <p class="tpl-hint">For each scenario: a narrative description, the concrete situation at month 6 and month 12, the preferable entry or execution model, and an early signal you can observe by month 3.</p>
        <div class="scens">{scen_desc}</div>
        <h4>Hedges</h4>
        {blank_table(["Hedge", "Cost", "Downside protection", "Upside preserved"], 3)}
        <h4>Stop rules</h4>
        {blank_table(["Condition", "Trigger (threshold + date)", "Response (STOP / PIVOT / DOUBLE DOWN)", "Rationale"], 3)}
        <p class="checkpoint">Next checkpoint date: <span class="line-in"></span> In the calendar? {box()} Yes {box()} No</p>'''

ROLES = [
 ("Skeptical Board Member", "Always: it’s the default", "What’s the most fragile assumption?"),
 ("CFO / Value Guardian", "Significant financial commitment", "What’s the base rate for similar initiatives?"),
 ("Head of Operations", "Launches, transformations, organisational change", "What will fail in the rollout?"),
 ("Customer Advocate", "Product, pricing, service", "Why should the customer prefer this?"),
 ("Risk & Ethics Officer", "Legal or reputational implications", "What ends up in the papers?"),
 ("Competitor / Disruptor", "Positioning, strategy", "How would I exploit this move of yours?"),
 ("ESG & Purpose Guardian", "Impact on non-financial stakeholders", "Is it consistent with our stated purpose?"),
]
roles_body = '<div class="tbl-wrap"><table class="tbl"><thead><tr><th>Role</th><th>When to bring it in</th><th>Killer question</th></tr></thead><tbody>' + "".join(
    f"<tr><td><b>{html.escape(a)}</b></td><td>{b}</td><td class=\"kq\">“{c}”</td></tr>" for a, b, c in ROLES) + "</tbody></table></div>"

TEMPLATES = [
 ("t-self-test", "Self-diagnosis test", "Chapter 1 &nbsp; 10 minutes, no AI needed", "self-diagnosis-test", self_body,
  "Five questions about your last strategic decision: a snapshot of how you decide today. Tick yes or no."),
 ("t-journal", "Your Decision Journal", "Chapter 1 &nbsp; no AI needed", "decision-journal", journal_body,
  "How to use it: fill in fields 1–4 before the decision. Update field 5 at 30, 90 and 360 days. Fill in field 6 after 6–12 months, after rereading what you wrote."),
 ("t-failures", "Cognitive failure modes card", "Chapter 2", "cognitive-failure-modes", fail_body,
  "Before every important decision, run down the “warning sign” column. If you recognise one, go straight to the tool indicated."),
 ("t-operations", "Catalogue of cognitive operations", "Chapters 3–4", "cognitive-operations", ops_body,
  "The cognitive operations you can ask AI for, organised by function."),
 ("t-canvas", "Decision Canvas", "Chapter 5", "decision-canvas", canvas_body,
  "Use it when the future is uncertain and you still have to act: the Canvas forces you to design for uncertainty instead of pretending to be certain. The fields at the top are your Minimal Context, written before you open the AI."),
 ("t-roles", "AI Advisory Board role card", "Chapter 7", "advisory-board-roles", roles_body,
  "Choose 4–5 roles per session. Always include the Skeptical Board Member. Add the roles that cover the risk dimensions most exposed in this specific decision."),
]
templates_html = "".join(tpl(*t[:5], intro=t[5]) for t in TEMPLATES)

# ---------------------------------------------------------------- chooser
BY_TIME = [
 ("15 minutes", "Minimal S-P-R-I-N-G", "#p-minimal", "Ch. 6"),
 ("45–90 minutes on an important decision", "Full S-P-R-I-N-G protocol", "#p-spring", "Ch. 6"),
 ("20–30 minutes, and you want different perspectives", "AI Advisory Board", "#p-board", "Ch. 7"),
 ("30–60 minutes to check external evidence", "Evidence Triage", "#p-triage", "Ch. 8"),
 ("15–20 minutes to map possible futures", "Scenario Canvas", "#p-scenario", "Ch. 5"),
]
BY_SITUATION = [
 ("You want to track how your thinking changes over time", "Your Decision Journal", "#t-journal", "Ch. 1"),
 ("You don’t know which assumptions you are making", "PAM + S-P-R-I-N-G step S", "#p-spring-s", "Ch. 4, 6"),
 ("You need honest dissent", "AI Advisory Board", "#p-board", "Ch. 7"),
 ("You need to understand what is happening outside the company", "Evidence Triage", "#p-triage", "Ch. 8"),
 ("The future is uncertain and you still have to act", "Scenario Canvas + stop rules", "#p-scenario", "Ch. 5"),
 ("You suspect the operational reality reaching you is filtered", "AI Advisory Board with custom frontline roles", "#p-board", "Ch. 7"),
]
def rows(items):
    return "".join(f'<li><span class="cond">{c}</span><span class="tool"><a href="{h}">{t}</a> <span class="ch">{ch}</span></span></li>'
                   for c, t, h, ch in items)

INDEX_P = [("#p-minimal", "Quick stress test (Minimal S-P-R-I-N-G)"), ("#p-scenario", "Scenario Canvas master prompt"),
           ("#p-spring", "Full S-P-R-I-N-G protocol"), ("#p-board", "AI Advisory Board"), ("#p-triage", "Evidence Triage")]
INDEX_T = [(f"#{t[0]}", t[1]) for t in TEMPLATES]
def idx(items):
    return "".join(f'<li><a href="{h}">{t}</a></li>' for h, t in items)

# ---------------------------------------------------------------- page
CSS = open(sys.argv[2]).read()
page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Prompts and templates: Sparring with AI</title>
<meta name="description" content="Every prompt and template from Sparring with AI by Andrea Gigli, free to use: Minimal S-P-R-I-N-G, the full S-P-R-I-N-G protocol, the AI Advisory Board, Evidence Triage, the Decision Canvas and the Decision Journal.">
<link rel="canonical" href="https://andrgig.github.io/sparring-with-ai/resources/">
<meta property="og:type" content="website">
<meta property="og:title" content="Prompts and templates: Sparring with AI">
<meta property="og:description" content="Every prompt and template from the book, free to use, with printable versions.">
<meta property="og:url" content="https://andrgig.github.io/sparring-with-ai/resources/">
<meta property="og:image" content="https://andrgig.github.io/sparring-with-ai/og-image.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%230f1a33'/%3E%3Cpath d='M4 4h10L4 14z' fill='%234f7bff'/%3E%3Cpath d='M28 28H18l10-10z' fill='%23e0414f'/%3E%3C/svg%3E">
<style>
{CSS}
</style>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>

<header class="wrap top">
  <a class="brand" href="../"><span class="mark" aria-hidden="true"></span>Sparring with AI</a>
  <nav class="nav" aria-label="Sections">
    <a href="#choose">Which tool</a>
    <a href="#prompts">Prompts</a>
    <a href="#templates">Templates</a>
    <a href="../">The method</a>
  </nav>
</header>

<main id="main">
  <section class="wrap intro-block">
    <h1>Prompts and templates</h1>
    <p class="lead">Every prompt and template from the book, free to use. Copy a prompt into any capable AI model and replace the parts in <mark class="fill">[brackets]</mark> with your own decision. Print the templates, or download them as PDFs and fill them in by hand.</p>
    <p class="caution">Before you paste: with AI tools your organisation hasn’t approved, leave out names, personal data and confidential information. Work on real material, but not on identifiable material.</p>
    <div class="index">
      <div><h2 class="index-h">Prompts</h2><ul>{idx(INDEX_P)}</ul></div>
      <div><h2 class="index-h">Templates</h2><ul>{idx(INDEX_T)}</ul></div>
    </div>
  </section>

  <section class="wrap block" id="choose">
    <h2>Which tool to use</h2>
    <p class="intro">There is no best tool, only the right one for the situation. Use this as a starting point, not an algorithm: the context of the decision matters more than the time you have.</p>
    <div class="choose">
      <div>
        <h3>By the time you have</h3>
        <ul class="rows">{rows(BY_TIME)}</ul>
      </div>
      <div>
        <h3>By the situation</h3>
        <ul class="rows">{rows(BY_SITUATION)}</ul>
      </div>
    </div>
  </section>

  <section class="wrap block" id="prompts">
    <h2>Prompts</h2>
    <p class="intro">The main prompts from the book, ready to copy. No prose, no explanations: if you need the context, go back to the chapter indicated.</p>
    {pcard("p-minimal", "Quick stress test (Minimal S-P-R-I-N-G)", "Chapters 1 and 6 &nbsp; 15 minutes", MINIMAL)}
    {pcard("p-scenario", "Scenario Canvas: master prompt", "Chapter 5 &nbsp; 15–20 minutes", SCENARIO)}

    <div class="group" id="p-spring">
      <h3 class="group-h">Full S-P-R-I-N-G protocol: six prompts in sequence</h3>
      <p class="ch">Chapter 6 &nbsp; 45–90 minutes</p>
      <p class="group-note">Run these six prompts in the same conversation, in order. Each one builds on what emerged in the previous steps.</p>
      {spring_cards}
    </div>

    <div class="group" id="p-board">
      <h3 class="group-h">AI Advisory Board</h3>
      <p class="ch">Chapter 7 &nbsp; 20–30 minutes</p>
      {pcard("p-board-engage", "Multi-role engagement", "Opens the session", BOARD)}
      {pcard("p-board-close", "Closing the session", "In the same conversation, at the end", CLOSING)}
    </div>

    <div class="group" id="p-triage">
      <h3 class="group-h">Evidence Triage</h3>
      <p class="ch">Chapter 8 &nbsp; 30–60 minutes</p>
      {pcard("p-triage-1", "Prompt 1: triage the dossier", "Opens the session", TRIAGE1)}
      {pcard("p-triage-2", "Prompt 2: incentives and omissions", "Same conversation, after Prompt 1. For high-stakes decisions", TRIAGE2)}
    </div>
  </section>

  <section class="wrap block" id="templates">
    <div class="tpl-top">
      <div>
        <h2>Templates</h2>
        <p class="intro">Blank versions of the book’s main artefacts. Fill them in by hand or digitally.</p>
      </div>
      <a class="btn btn-main" href="pdf/all-templates.pdf" download>Download all templates (PDF)</a>
    </div>
    {templates_html}
  </section>
</main>

<footer class="wrap foot">
  <p>© 2026 Andrea Gigli. This site sets no cookies. Page visits are counted with GoatCounter, without cookies.</p>
  <p class="foot-links">
    <a href="../">Sparring with AI</a>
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
      navigator.clipboard.writeText(text).then(function () {{ done('Copied'); }}, function () {{ done('Select the text to copy it'); }});
    }} else {{ done('Select the text to copy it'); }}
  }});
}});
</script>
<script data-goatcounter="https://andrgig.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</body>
</html>
'''
BASE = "https://andrgig.github.io"
page = patch(page, "../../sparring-con-ai/risorse/", "Italiano", "it", "Back to top",
             [("en", f"{BASE}/sparring-with-ai/resources/"), ("it", f"{BASE}/sparring-con-ai/risorse/")])
open(OUT, "w").write(page)
print("written", OUT, len(page))
