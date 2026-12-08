"""Builds part3b/index.html (Part 3B: What did AI say back, and what did people do with the advice?)
from data/public/part3b_summary.json. Run from the repo root:  python build/build_part3b.py

Follows the December 2026 Canva deck, slide for slide. Every chart uses the same base of 48 people.
To refresh the numbers, run build/export_part3b_summary.py first (on your own computer).

Part 3B only: this script reads data/public/part3b_summary.json, build/template_part3b.html and
build/prior_pulses_part3b.py, and writes only part3b/index.html. It never touches Part 3A."""
import json, html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = json.load(open(ROOT / "data" / "public" / "part3b_summary.json", encoding="utf-8"))
N = D["N"]
E = html.escape
pct = lambda n, d: round(100 * n / d)

# ---------- tooltips ----------
TIPS = {}
def tip(key, title, stats, quotes=(), note=None, sub="From the conversations"):
    h = f'<p class="tt-title">{E(title)}</p>'
    if stats:
        h += '<dl class="tt-stats">' + "".join(f"<dt>{E(a)}</dt><dd>{E(b)}</dd>" for a, b in stats) + "</dl>"
    if note:
        h += f'<p class="tt-note">{E(note)}</p>'
    if quotes:
        h += f'<p class="tt-sub">{E(sub)}</p>' + "".join(f'<blockquote><span>{E(s)}</span>{E(t)}</blockquote>' for s, t in quotes)
    TIPS[key] = h
    return key
attrs = lambda k: f'data-tip="{k}" tabindex="0" role="button" aria-label="Show details"'

# ---------- AI excerpts (trimmed, spelling lightly corrected, nothing identifying; same set as the November page) ----------
Q = {
 "ref_stomach": ("AI", "Because this episode has lasted several days and you've said this happens repeatedly, please contact your healthcare provider today."),
 "ref_sleep": ("AI", "The best specialist to see is a sleep medicine physician."),
 "urg_chest": ("AI", "If you develop chest pressure, difficulty breathing, sudden severe pain, fainting, or new weakness, seek emergency care immediately."),
 "med_headache": ("AI", "For a typical headache, acetaminophen (Tylenol) or ibuprofen (Advil, Motrin) may help."),
 "med_knee": ("AI", "Short-term use of anti-inflammatory medications (like ibuprofen or naproxen) or topical gels can help manage pain and swelling."),
 "noref_cataract": ("AI", "No, it is not automatically a must to have cataract surgery on the second eye after the first eye is done."),
 "noref_diet": ("AI", "The key is to eat enough protein, fuel your workouts, include a variety of nutritious foods, and stay consistent over time."),
}
QA = {  # which excerpts sit behind each reply-type bar
 "Referred to a professional": ["ref_stomach", "ref_sleep"], "Suggested self-care steps": ["noref_diet"],
 "Flagged urgent or ER care": ["urg_chest"], "Recommended a medication": ["med_headache", "med_knee"],
 "Explained the condition": ["noref_cataract"],
}

NAVY, BLUE, CYAN, PALE, GREY, GREY2, DGREY, LGREY, INK = "#0b3373", "#2f6db5", "#00a4e4", "#9dc3e6", "#cfd4da", "#c9ccd1", "#5f6b7a", "#e6e9ee", "#1c2430"
EYEBROW = '<p class="eyebrow">Healogix &middot; Q4 &middot; November 2026 &middot; Pulse</p>'
BASE = (f"Base: {N} participants with a usable AI health chat, at least one message of their own, a coded next step "
        "and complete before and after distress scores.")
txt = lambda bg: "#fff" if bg in (NAVY, BLUE, DGREY) else (NAVY if bg == CYAN else INK)

def hlbox(bg, title, body, quote=None, key=None):
    a = f" {attrs(key)}" if key else ""
    qh = f'<p class="q">&ldquo;{E(quote)}&rdquo;</p>' if quote else ""
    bh = f"<p>{E(body)}</p>" if body else ""
    return f'<div class="hlbox" style="background:{bg};color:{txt(bg)}"{a}><h3>{E(title)}</h3>{bh}{qh}</div>'

def stack(label, segs):
    """segs: (n, color, key, label shown inside the segment)"""
    out = ""
    for n, col, key, lab in segs:
        p = 100 * n / N
        out += f'<div class="hseg" style="width:{p:.2f}%;background:{col};color:{txt(col)}" {attrs(key)}>{f"<b>{lab}</b>" if lab else ""}</div>'
    return f'<div class="stk"><div class="hlab">{E(label)}</div><div class="hbar">{out}</div></div>'

def section(sid, title, inner, foot):
    return f'<section class="slide" id="{sid}">\n  {EYEBROW}\n  <h2>{title}</h2>\n  {inner}\n  <p class="foot small">{foot}</p>\n</section>'

slides = []

# ---------- 1 title ----------
slides.append("""
<section class="slide s-title" id="s1">
  <p class="brand">HEALOGIX</p>
  <p class="kicker">Q4 &middot; November 2026 &middot; Pulse</p>
  <h1>Part 3B: What did AI say back, and what did people do with the advice?</h1>
  <p class="lede">Part 3A showed what people asked AI about their health. Part 3B follows what the AI said back, how people felt, and what they did next.</p>
  <p class="byline">Denicia Aragon Espinosa &amp; James Dunlea, Ph.D.</p>
  <p class="howto">Hover over or tap any chart to see the numbers and examples behind it.</p>
</section>""")

# ---------- 1b what we found in Parts 1 and 2 ----------
from prior_pulses_part3b import prior_slide
slides.append(prior_slide("s1b", "Part 3A looked at what people asked AI. Part 3B follows what the AI said back, how people felt, and what they did next."))

# ---------- 2 overview (same wording as the deck) ----------
pills = [("#a5306d", "Whatever people asked, the AI referred 4 in 5 to a professional", "s3"),
         ("#9b4c96", "Most people felt less distressed by the end of the chat", "s6"),
         ("#8467b6", "Half saw or planned to see a professional, though fewer than 1 in 5 had gone yet", "s4"),
         ("#627fcc", "People the AI referred, and the most distressed, were the most likely to seek care", "s8")]
slides.append(f"""
<section class="slide" id="s2">
  {EYEBROW}
  <h2 class="ov-title">The AI pointed most people to a professional, and half saw or planned to see one</h2>
  <p class="ov-sub">Overview of findings</p>
  <div class="pills">{''.join(f'<a class="pill" style="--pill:{c}" href="#{h}">{E(t)}</a>' for c, t, h in pills)}</div>
  <p class="foot small">Base: {N} U.S. adults on Prolific who shared an AI health chat, sent at least one message of their own, and rated how they felt before and after the chat. Pulse 3 fielded November 2, 2026. The chat took place a median of 1 month before the survey. Distress likely reflects, in part, how serious the health concern was.</p>
</section>""")

# ---------- 3 what the AI said ----------
AS = D["ai_said"]; d3 = dict(AS)
rows = ""
for i, (lab, n) in enumerate(AS):
    p = 100 * n / N; col = NAVY if i == 0 else PALE
    k = tip(f"t3_{i}", lab, [("Share", f"{round(p)}%"), ("People", f"{n} of {N}")], [Q[x] for x in QA.get(lab, [])])
    rows += (f'<div class="sbar" {attrs(k)}><div class="dlab{" b" if i == 0 else ""}">{E(lab)}</div><div class="strack">'
             f'<span class="sfill" style="width:{p:.2f}%;background:{col}"></span><span class="sval" style="left:{p:.2f}%">{round(p)}%</span></div></div>')
slides.append(section("s3", "The AI pointed 4 in 5 people to a professional",
    f"""<p class="sub">What the AI did in its replies, as a share of people</p>
  <div class="sbars">{rows}</div>
  {hlbox(NAVY, "Referral was the most common reply",
         f"The AI referred {pct(d3['Referred to a professional'], N)}% of people to a professional, more often than it suggested self-care ({pct(d3['Suggested self-care steps'], N)}%) "
         f"or explained the condition ({pct(d3['Explained the condition'], N)}%). The AI also flagged urgent or ER care for {pct(d3['Flagged urgent or ER care'], N)}%.")}""",
    BASE + " A reply could do more than one thing, so bars add to more than 100%. Codes cover every AI reply in the chat. Referred = the AI told the person to see a doctor or other professional."))

# ---------- 4 what people did after the chat ----------
G = D["groups"]; GF = D["groups_followed"]; GA = D["group_actions"]
GDEF = [("did_own_only", NAVY, "took action at home only", "Most did self-care, like exercise, diet changes or heat. A few also decided a doctor was not needed.",
         "I tried some of the suggestions like heat... and the pain started to lessen until it was gone."),
        ("did_own_and_care", BLUE, "took action at home and saw or planned to see a professional", "Most planned to see a doctor and tried home care or watched the symptom in the meantime.",
         "I tried using the ice treatments and applying the pain cream... If I still experience sharp knee pain, I will go get steroid shots at orthopedic clinic."),
        ("care_only", CYAN, "saw or planned to see a professional only", "Some said the chat helped them prepare for the appointment.",
         "I went ahead with my appointment with the retina specialist... It was actually pretty helpful to know ahead of time."),
        ("neither", GREY, "had done neither yet", "Most waited for the symptom to pass. Two decided against care.",
         "I decided the injury was minor enough that I would just give it time and rest.")]
segs, thin, boxes = [], "", ""
for g, col, lab, desc, quote in GDEF:
    n, f = G[g], GF[g]
    k = tip(f"t4_{g}", f"{pct(n, N)}% {lab}", [("People", f"{n} of {N}"), ("Followed the AI's main advice", f"{f} of {n}")] +
            [(a, str(v)) for a, v in GA[g]], note="Rows after the first two count every action a person mentioned, so one person can appear in more than one row.")
    segs.append((n, col, k, f"{pct(n, N)}%"))
    thin += (f'<div style="width:{100*n/N:.2f}%" {attrs(k)}><div class="tt"><span style="width:{100*f/n:.2f}%;background:{col}"></span></div>'
             f'<small style="color:{NAVY}">{f} of {n}</small></div>')
    boxes += hlbox(col, f"{pct(n, N)}% {lab}", desc, quote, k)
slides.append(section("s4", "Most people acted after the chat, and most of them followed the AI's advice",
    f"""<p class="h3l">What people did after the chat (all {N} people)</p>
  {stack(f"All {N} people", segs)}
  <div class="stk"><div class="hlab" style="font-size:13px">Followed the AI's main advice</div><div class="thin">{thin}</div></div>
  <div class="hlboxes">{boxes}</div>""",
    f"Base: {N} participants with a usable AI health chat and complete distress scores. Each person is counted in one group. Action at home = self-care, a medication, "
    "avoiding a trigger or watching the symptom. A professional = saw, booked or firmly planned to see one. Thin bars = followed the AI's main advice. Quotes are excerpts."))

# ---------- 5 decided against care ----------
DN = D["decided_no_care"]; n6 = DN["All"]
tiles = [(NAVY, f"{n6} of {N}", "decided not to see a professional"), (BLUE, f"{DN['AI had referred']} of {n6}", "had been referred by the AI"),
         (CYAN, f"{DN['AI had flagged urgent care']} of {n6}", "had been flagged for urgent or ER care")]
th = "".join(f'<div class="tile" style="background:{c};color:{txt(c)}"><b>{E(a)}</b><span>{E(b)}</span></div>' for c, a, b in tiles)
qs = ["It wasn't something serious enough to require making an appointment.",
      "I did not make an appointment right away because the symptoms were more likely from something like sleeping awkwardly and I had no other warning signs.",
      "After the AI said it resolves on its own in most cases it made me feel better not seeking treatment."]
big = (f'<div class="hlbox" style="background:{NAVY};color:#fff"><h3>3 decided the problem was not serious enough</h3>'
       + "".join(f'<p class="q" style="margin-top:6px">&ldquo;{E(x)}&rdquo;</p>' for x in qs) + "</div>")
small = [(BLUE, "1 cited cost", "I decided to do nothing and wait it out, as I'd rather not see a medical professional because of my financial situation."),
         (CYAN, "1 felt care was not needed yet", "My mother decided that her other eye is functioning well, and there is no necessity to get the surgery this early."),
         (GREY, "1 did not say why", "I didn't make an appointment but I did stop taking electrolyte and creatine.")]
sm = "".join(f'<div class="hlbox" style="background:{c};color:{txt(c)}"><h3>{E(t)}</h3><p class="q">&ldquo;{E(x)}&rdquo;</p></div>' for c, t, x in small)
slides.append(section("s5", f"{n6} people decided against seeing a professional, and the AI had flagged half of them for urgent care",
    f"""<div class="tiles">{th}</div>
  <p class="h3l">Why they did not go, in their own words</p>
  {big}
  <div class="rbox3">{sm}</div>""",
    f"Base: {N} participants with a usable AI health chat and complete distress scores; {n6} said they decided not to see a professional. Reasons come from each person's own answer "
    "about what they did after the chat. A small group, so read these as examples, not rates. Quotes are excerpts."))

# ---------- 6 how people felt ----------
F = D["feelings"]
fdef = [("lower", NAVY, "felt less distressed by the end of the chat", "rated their distress lower after the chat than before."),
        ("same", PALE, "felt no change", "gave the same distress score before and after the chat."),
        ("higher", GREY2, "felt more distressed", "rated their distress higher after the chat than before.")]
segs, boxes = [], ""
for key, col, lab, desc in fdef:
    n = F[key]
    k = tip(f"t6_{key}", f"{pct(n, N)}% {lab}", [("People", f"{n} of {N}")],
            note=f"Average distress for all {N}: {F['mean_pre']:.1f} before the chat, {F['mean_post']:.1f} after (10 = none, 50 = extreme).")
    segs.append((n, col, k, f"{pct(n, N)}%"))
    boxes += hlbox(col, f"{pct(n, N)}% {lab}", f"{n} of the {N} people {desc}", key=k)
r_txt = f"{F['effect_r']:.2f}".lstrip("0")
slides.append(section("s6", "Most people felt less distressed by the end of the chat",
    f"""<p class="sub">How each person's distress (feeling upset, nervous or afraid) changed by the end of the chat</p>
  {stack(f"All {N} people", segs)}
  <div class="hlboxes">{boxes}</div>
  <p class="key">Box colors match the bar above. Both ratings were recalled in the survey, a median of 1 month after the chat.</p>""",
    BASE + " Distress = PANAS negative affect (10 items, 10 = none, 50 = extreme). Both ratings were recalled in the survey, a median of 1 month after the chat. "
    f"Less distressed = any drop in score. Distress dropped {abs(F['mean_change']):.1f} points on average (Wilcoxon signed-rank p &lt; .001, BH-adjusted p &lt; .001; "
    f"effect size r = {r_txt}). How much distress dropped did not differ reliably by what people did next once distress before the chat was taken into account "
    "(ANCOVA p = .16; see More from the data)."))

# ---------- 7 did people follow the advice ----------
FL = D["followed"]; A2 = D["advice_to_action"]; FBR = D["followed_by_referral"]
cant = FL["Can't tell"]
unclear = FL["No clear advice to follow"] + cant
fsegs = [(FL["Followed"], NAVY, "followed", f"{pct(FL['Followed'], N)}% followed"), (FL["Partly followed"], PALE, "partly", f"{pct(FL['Partly followed'], N)}% partly"),
         (FL["Did not follow"], DGREY, "did_not", ""), (unclear, LGREY, "unclear", f"{pct(unclear, N)}%")]
names = {"followed": "Followed the AI's main advice", "partly": "Partly followed", "did_not": "Did not follow", "unclear": "No clear advice to follow, or could not be judged"}
segs = []
for n, col, key, lab in fsegs:
    st = [("People", f"{n} of {N} ({pct(n, N)}%)")]
    if key in ("partly", "did_not"):
        st.append(("Had been referred by the AI", f"{FBR['Referred | ' + ('partly' if key == 'partly' else 'did_not_follow')]} of {n}"))
    if key == "unclear":
        st += [("No clear advice to follow", str(FL["No clear advice to follow"])), ("Could not be judged", str(FL["Can't tell"]))]
    segs.append((n, col, tip(f"t7_{key}", names[key], st), lab))
def pairrow(label, adv, k):
    a = A2[adv]; g, ng, o, no = a["did_if_gave"], a["n_gave"], a["did_if_not"], a["n_not"]
    kk = tip(f"t7p_{k}", label.replace("<br>", " "), [("AI gave that advice", f"{g} of {ng} ({pct(g, ng)}%)"), ("AI did not", f"{o} of {no} ({pct(o, no)}%)")])
    bars = "".join(f'<div class="pb"><span style="width:{100*x/d_:.2f}%;background:{c}"></span><b style="left:{100*x/d_:.2f}%">{pct(x, d_)}% ({x} of {d_})</b></div>'
                   for x, d_, c in ((g, ng, NAVY), (o, no, PALE)))
    return f'<div class="pair" {attrs(kk)}><div class="plab">{label}</div><div class="pbars">{bars}</div></div>'
U = A2["Flagged urgent or ER care"]
slides.append(section("s7", "Nearly 2 in 3 followed the AI's main advice, and urgent warnings got more people seen",
    f"""<p class="sub">Comparing what people said they did with what the AI advised</p>
  <p class="h3l">Did people follow the AI's main advice?</p>
  {stack(f"All {N} people", segs)}
  <p class="key">Dark gray ({pct(FL['Did not follow'], N)}%) = did not follow. Pale gray ({pct(unclear, N)}%) = no clear advice to follow, or could not be judged.</p>
  <p class="h3l">Did each kind of advice turn into the matching step?</p>
  <div class="pairs">{pairrow("Urgent or ER warning:<br>saw a professional", "Flagged urgent or ER care", "urg")}{pairrow("Self-care advice:<br>did self-care", "Suggested self-care", "self")}</div>
  <p class="key">Dark bars = the AI gave that advice. Light bars = it did not.</p>
  {hlbox(NAVY, f"Urgent warnings turned into visits more often: {pct(U['did_if_gave'], U['n_gave'])}% of people the AI flagged saw a professional, "
         f"vs. {pct(U['did_if_not'], U['n_not'])}% of those not flagged. Still, {D['urgent_not_seen']} of the {U['n_gave']} flagged had not seen one yet.", "")}""",
    BASE + f" Followed the advice compares each person's answer about what they did with the AI's main recommendation; {unclear} of the {N} could not be compared "
    f"({FL['No clear advice to follow']} got no clear advice to follow, {cant} could not be judged). Urgent warning = the AI advised urgent care, the ER or 911, "
    "or listed red-flag symptoms. Fisher's exact tests, BH-adjusted across the four advice types tested: urgent warning p = .02 (BH .045); referral p = .02 (BH .045, see next slide); "
    "self-care p = .36 (BH .36), not significant. Percentages may not add to 100 because of rounding."))

# ---------- 8 who sought care ----------
SR = D["sought_by_referral"]; TH = D["sought_by_thirds"]
def hb(label, n, d_, col, key, note=None):
    p = 100 * n / d_
    plain = label.replace("<br>", " ").replace("<span class='muted'>", "").replace("</span>", "")
    k = tip(key, plain, [("Saw or planned to see a professional", f"{n} of {d_} ({round(p)}%)")], note=note)
    return (f'<div class="sbar" {attrs(k)}><div class="dlab b">{label}</div><div class="strack" style="background:none">'
            f'<span class="sfill" style="width:{p:.2f}%;background:{col}"></span><span class="sval" style="left:{p:.2f}%">{round(p)}% ({n} of {d_})</span></div></div>')
r1 = hb(f"Referred<br><span class='muted'>(n = {SR['Referred'][1]})</span>", *SR["Referred"], NAVY, "t8_ref")
r2 = hb(f"Not referred<br><span class='muted'>(n = {SR['Not referred'][1]})</span>", *SR["Not referred"], PALE, "t8_nor",
        f"Only {SR['Not referred'][1]} people were not referred, so read this row with caution.")
tcol = {"Lower": PALE, "Middle": CYAN, "Higher": NAVY}
t3 = "".join(hb(f"{g} distress<br><span class='muted'>(scores {lo} to {hi})</span>", n, d_, tcol[g], f"t8_{g}") for g, lo, hi, n, d_ in TH)
lo_, hi_ = TH[0], TH[2]
slides.append(section("s8", "People the AI referred, and the most distressed, were the most likely to seek care",
    f"""<p class="sub">Share who saw or planned to see a professional after the chat</p>
  <p class="h3l">By whether the AI referred them to a professional</p>
  <div class="sbars">{r1}{r2}</div>
  <p class="h3l">By how distressed people felt before the chat</p>
  <div class="sbars">{t3}</div>
  {hlbox(NAVY, f"Seeking care was highest among people the AI referred ({pct(*SR['Referred'])}% vs. {pct(*SR['Not referred'])}% not referred) "
         f"and among the most distressed ({pct(hi_[3], hi_[4])}% vs. {pct(lo_[3], lo_[4])}% of the least distressed).", "")}""",
    BASE + " Saw or planned = saw, booked or firmly planned to see a doctor or other professional. Referred = the AI told the person to see a professional, coded from the chat text; "
    f"only {SR['Not referred'][1]} people were not referred, so read that row with caution. Distress = PANAS negative affect (10 items, 10 = none, 50 = extreme), recalled for the moment "
    "before the first message; participants split into thirds (no one scored 21). Not proof of cause: people the AI referred were also more distressed before the chat, and distress "
    "partly reflects how serious the concern was. Fisher's exact tests: by referral p = .02 (BH-adjusted p = .04); across distress thirds p = .003 (BH-adjusted p = .01)."))

# ---------- 9 what this means (deck wording) ----------
take = [("For research", "#a5306d", "Code what the AI said as well as what people asked.",
         " Following the same chat from the question to how people felt to what they did shows where AI advice turns into care."),
        ("For healthcare & pharma", "#627fcc", "AI chats are already sending worried people toward HCPs.",
         " Half saw or planned to see an HCP, and the most distressed were the most likely to."),
        ("Where the risk sits", "#8467b6", "A referral may not signal urgency.",
         " The AI referred 4 in 5 people regardless of what they asked, and 16 of 39 referred people had not moved toward care.")]
tk = "".join(f'<div class="tk"><p class="tk-lab" style="background:{c}">{E(h)}</p><ul><li><b style="color:{c}">{E(a)}</b>{E(b)}</li></ul></div>' for h, c, a, b in take)
slides.append(f"""
<section class="slide" id="s9">
  {EYEBROW}
  <h2 class="cyan">What this means</h2>
  <div class="tks">{tk}</div>
  <p class="foot small">Notes: Exploratory pulse; group sizes are small, so group differences are directional. Each chart slide lists its base and any statistical tests. Everything people mentioned doing, referral by question type, distress by next step, medication advice and positive feelings are in More from the data, below. All use the same {N} people.</p>
</section>""")

# ---------- More from the data (same base of 48) ----------
MORE = '<p class="more">More from the data</p>'
def share_rows(items, prefix, note, first_dark=True):
    out = ""
    for i, (lab, n, d_) in enumerate(items):
        p = 100 * n / d_
        k = tip(f"{prefix}{i}", lab, [("People", f"{n} of {d_} ({round(p)}%)")], note=note)
        lab_h = E(lab) + (f' <span class="muted">(n = {d_})</span>' if d_ != N else "")
        val = f"{round(p)}%" + (f" ({n} of {d_})" if d_ != N else "")
        out += (f'<div class="sbar" {attrs(k)}><div class="dlab">{lab_h}</div><div class="strack">'
                f'<span class="sfill" style="width:{p:.2f}%;background:{NAVY if (i == 0 or not first_dark) else PALE}"></span><span class="sval" style="left:{p:.2f}%">{val}</span></div></div>')
    return f'<div class="sbars">{out}</div>'

slides.append(section("m1", "Everything people said they did after the chat",
    MORE + '<p class="sub">Share of people who mentioned each action</p>' +
    share_rows([(a, n, N) for a, n in D["everything"]], "tm1_", "Counts every action a person mentioned, so one person can count in more than one row."),
    BASE + " Coded from each person's open-ended answer about what they did after the chat. People could mention more than one action, so bars add to more than 100%. "
    "The four groups on the What people did slide are built from these actions."))

slides.append(section("m2", "Whatever people asked, the AI usually referred them to a professional",
    MORE + '<p class="sub">Share referred to a professional, by what the person asked</p>' +
    share_rows([(f"Asked: {a.lower()}", n, d_) for a, n, d_ in D["referral_by_question"]], "tm2_", "A person can be in more than one row.", first_dark=False),
    BASE + " Question types coded from the participant's own messages; a person can be in more than one row. Several rows are very small, so read them as examples, not rates."))

BA = D["by_action"]; LO, HI = 10, 28
pos = lambda v: (v - LO) / (HI - LO) * 100
dr = ""
for i, (lab, n, pre, post) in enumerate(BA):
    k = tip(f"tm3_{i}", lab, [("Before the chat", f"{pre:.1f}"), ("After the chat", f"{post:.1f}"), ("Change", f"{post - pre:+.1f}"), ("People", str(n))],
            note="Distress score = PANAS negative affect, 10 = none, 50 = extreme. Lower = calmer.")
    lo, hi = sorted([pre, post])
    dr += (f'<div class="drow" {attrs(k)}><div class="dlab">{E(lab)} <span class="muted">(n = {n})</span><span class="dval">{pre:.1f} before, {post:.1f} after</span></div>'
           f'<div class="track"><span class="seg" style="left:{pos(lo):.2f}%;width:{pos(hi)-pos(lo):.2f}%"></span>'
           f'<span class="dot pre" style="left:{pos(pre):.2f}%"></span><span class="dot post" style="left:{pos(post):.2f}%"></span></div></div>')
ticks = "".join(f'<span style="left:{pos(t):.2f}%">{t}</span>' for t in range(10, 29, 3))
slides.append(section("m3", "Distress fell after most next steps, and the drop did not differ reliably by what people did",
    f"""{MORE}<p class="sub">Average distress before and after the chat, by each person's main next step</p>
  <div class="legend"><span><i class="lg-dot" style="background:#29abe2"></i>Before the chat</span><span><i class="lg-dot" style="background:#0b3d68"></i>After the chat</span></div>
  <div class="dchart">{dr}<div class="axis"><div></div><div class="ticks">{ticks}</div></div><p class="axis-title">Distress score (lower = calmer)</p></div>""",
    BASE + " Each person is counted once, by their biggest step: saw a professional, then planned to, then handled it on their own, then looked into it or decided against care, "
    "then nothing yet. People who went on to see a professional started out the most distressed. Adjusting for distress before the chat, after-chat distress did not differ "
    "reliably across the five groups (ANCOVA p = .16, BH-adjusted .18)."))

MD = D["medication"]; mr, mn = MD["AI recommended a medication"], MD["Did not"]
mrows = [("Felt calmer (distress fell 5 or more points)", "n_calmer5"), ("Took, started or changed a medication", "n_took_med")]
tb = ""
for lab, k_ in mrows:
    kk = tip(f"tm4_{k_}", lab, [("AI recommended a medication", f"{mr[k_]} of {mr['n']}"), ("AI did not", f"{mn[k_]} of {mn['n']}")])
    tb += f'<tr {attrs(kk)}><td>{E(lab)}</td><td class="n">{mr[k_]} of {mr["n"]}</td><td class="n">{mn[k_]} of {mn["n"]}</td></tr>'
slides.append(section("m4", f"The AI recommended a medication to {mr['n']} people; none felt clearly calmer and {mr['n_took_med']} took one",
    f"""{MORE}<table class="tbl"><tr><th></th><th style="text-align:right">AI recommended a medication (n = {mr['n']})</th><th style="text-align:right">Did not (n = {mn['n']})</th></tr>{tb}</table>""",
    BASE + " Medication recommendation coded from the AI's text; what people did comes from their own answer. Groups are small, so read this as a direction only. "
    "Adjusting for distress before the chat, after-chat distress did not differ by medication recommendation (ANCOVA p = .18)."))

PO = D["positive"]; PT = D["positive_test"]; YLO, YHI = -4, 4
py = lambda v: (YHI - v) / (YHI - YLO) * 100
cols = ""
for kk, n, mu, rose in PO:
    lab = "1 message" if kk == "1" else (kk if kk == "4 or more" else f"{kk} messages")
    k = tip(f"tm5_{kk[0]}", lab, [("People", str(n)), ("Average change", f"{mu:+.1f}"), ("Felt more positive", f"{rose} of {n}")],
            note="Change in PANAS positive affect (10 to 50), after minus before.")
    top, bot = sorted([py(mu), py(0)])
    grid = "".join(f'<span class="hl{" z" if t == 0 else ""}" style="top:{py(t):.2f}%"></span>' for t in range(-4, 5, 2))
    cols += (f'<div class="vcol" {attrs(k)}><div class="vplot">{grid}<span class="vbar" style="top:{top:.2f}%;height:{bot-top:.2f}%;background:{NAVY if mu > 0 else "#29abe2"}"></span>'
             f'<span class="vval" style="top:{(py(mu) - 9 if mu >= 0 else py(mu) + 1.5):.2f}%">{mu:+.1f}</span></div><p class="vlab">{lab}<br><span class="muted">(n = {n})</span></p></div>')
yt = "".join(f'<span style="top:{py(t):.2f}%">{"0" if t == 0 else f"{t:+d}"}</span>' for t in range(-4, 5, 2))
fmtp = lambda x: f"{x:.2f}".lstrip("0")
slides.append(section("m5", "People who kept the conversation going ended up feeling somewhat more positive",
    f"""{MORE}<p class="sub">Average change in positive feelings, by messages sent to the AI</p>
  <div class="vchart"><div class="yaxis">{yt}</div><div class="vgrid">{cols}</div></div>
  <p class="axis-title">Messages the participant sent to the AI &middot; bars = average change</p>""",
    BASE + f" PANAS positive affect (10 items, 10 to 50), after minus before. Spearman rho = {fmtp(PT['rho'])}, p = {fmtp(PT['p'])}. Once positive feelings before the chat are "
    f"taken into account, the link weakens (partial rho = {fmtp(PT['partial_rho'])}, p = {fmtp(PT['p_partial'])}), so read as a pattern."))

# ---------- contact ----------
slides.append("""
<section class="slide s-title" id="s10">
  <p class="brand">HEALOGIX</p>
  <h2 class="white">Want to learn more?</h2>
  <div class="people">
    <div><p class="pname">Denicia Aragon Espinosa</p><p>Senior Associate, Behavioral Science</p><p class="sel">denicia.aragon.espinosa@healogix.com</p><p class="sel">+1.445.867.0680</p></div>
    <div><p class="pname">James Dunlea, Ph.D.</p><p>SVP, Head of Behavioral Science</p><p class="sel">james.dunlea@healogix.com</p><p class="sel">+1.267.410.9872</p></div>
  </div>
  <p class="lede">Meet Behavioral Science at Healogix. We like to get a feel for how people really think and act, so each month we run a short online study on a behavioral question worth asking.</p>
  <p class="howto"><a href="../part3a/" style="color:inherit">&larr; Back to Part 3A: What did people ask AI?</a></p>
</section>""")

body = "\n".join(slides)
tpl = open(ROOT / "build" / "template_part3b.html", encoding="utf-8").read()
out = tpl.replace("%%TITLE%%", "AI and Trust, Part 3B").replace("%%SLIDES%%", body).replace("%%TIPS%%", json.dumps(TIPS)).replace("%%NSLIDES%%", str(len(slides)))
(ROOT / "part3b").mkdir(exist_ok=True)
open(ROOT / "part3b" / "index.html", "w", encoding="utf-8").write(out)
print("Wrote part3b/index.html", len(slides), "slides,", len(TIPS), "tooltips")
