"""Refreshes data/public/part3b_summary.json (Part 3B, all slides on the same base of 48) from the script 13 and 14 outputs.
Run on your own computer, from the repo root:

  python build/export_part3b_summary.py "C:/path/to/13_Q4_3_shared_base_summary.csv" "C:/path/to/14_Q4_3_what_people_did_summary.csv" "C:/path/to/PRIVATE_14_quotes_by_action.csv"

The two summary files already hold counts only. The PRIVATE file is read for one cross-tab
(who followed the AI's main advice, by action group) and only the counts are written out:
no pids, no answers, no quotes. Needs pandas.

Part 3B only: this script never reads or writes anything that Part 3A uses."""
import json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
if len(sys.argv) != 4:
    sys.exit(__doc__)
s13, s14, priv = (pd.read_csv(p) for p in sys.argv[1:4])

def get(df, section, group, measure, cast=float):
    r = df[(df.section == section) & (df.group == group) & (df.measure == measure)]
    if len(r) != 1:
        sys.exit(f"Could not find exactly one row for {section} / {group} / {measure}")
    v = r.value.iloc[0]
    return cast(float(v))

i = lambda *a: get(*a, cast=int)
N = i(s13, "overview", "All", "n")

out = {"N": N}
out["ai_said"] = [[g, i(s13, "ai_said", g, "n")] for g in s13[s13.section == "ai_said"].group.unique()]
out["feelings"] = {k: i(s13, "feelings_overall", k, "n") for k in ("lower", "same", "higher")}
out["feelings"].update(mean_pre=get(s13, "overview", "All", "mean_pre"), mean_post=get(s13, "overview", "All", "mean_post"),
                       mean_change=get(s13, "feelings_overall", "All", "mean_change"), effect_r=get(s13, "feelings_overall", "All", "effect_r"))

groups = ["did_own_only", "did_own_and_care", "care_only", "neither"]
out["groups"] = {g: i(s14, "own_vs_care", g, "n") for g in groups}
fol = pd.crosstab(priv.own_group, priv.act_followed_ai)
out["groups_followed"] = {g: int(fol.loc[g].get("followed", 0)) for g in groups}
out["group_actions"] = {g: [[a, int(v)] for a, v in s14[s14.section == f"group_actions_{g}"][["group", "value"]].values] for g in groups}
out["everything"] = [[g, i(s14, "everything", g, "n")] for g in s14[s14.section == "everything"].group.unique()]

fl = {k: i(s14, "followed", k, "n") for k in ("Followed", "Partly followed", "Did not follow", "No clear advice to follow", "Can't tell")}
out["followed"] = fl
out["followed_by_referral"] = {k: i(s14, "followed_by_referral", k, "n") for k in s14[s14.section == "followed_by_referral"].group}
a2a = {}
for adv in s14[s14.section == "advice_to_action"].group.unique():
    a2a[adv] = {m: i(s14, "advice_to_action", adv, m) for m in ("n_gave", "did_if_gave", "n_not", "did_if_not")}
out["advice_to_action"] = a2a
out["urgent_not_seen"] = i(s14, "short", "AI flagged urgent or ER care; had not seen a professional yet", "n")
out["decided_no_care"] = {k: i(s14, "decided_no_care", k, "n") for k in ("All", "AI had referred", "AI had flagged urgent care")}

out["sought_by_referral"] = {"Referred": [i(s13, "referral_split", "Referred | Saw or planned to see a professional", "n"), i(s13, "referral", "Referred", "n")],
                             "Not referred": [i(s13, "referral_split", "Not referred | Saw or planned to see a professional", "n"), N - i(s13, "referral", "Referred", "n")]}
out["sought_by_thirds"] = [[g, i(s13, "thirds", g, "lo"), i(s13, "thirds", g, "hi"), i(s13, "thirds", g, "n_care"), i(s13, "thirds", g, "n")] for g in ("Lower", "Middle", "Higher")]
out["referral_by_question"] = [[g, i(s13, "referral_by_question", g, "n_referred"), i(s13, "referral_by_question", g, "n_asked")]
                               for g in s13[s13.section == "referral_by_question"].group.unique()]
out["by_action"] = [[g, i(s13, "by_action", g, "n"), get(s13, "by_action", g, "mean_pre"), get(s13, "by_action", g, "mean_post")]
                    for g in ("Saw a professional", "Planned to see a professional", "Handled it on their own", "Looked into it or decided against care", "Nothing yet")]
out["medication"] = {g: {m: i(s13, "medication", g, m) for m in ("n", "n_calmer5", "n_took_med")} for g in ("AI recommended a medication", "Did not")}
out["positive"] = [[g, i(s13, "positive", g, "n"), get(s13, "positive", g, "mean_pa_change"), i(s13, "positive", g, "n_rose")] for g in ("1", "2", "3", "4 or more")]
out["positive_test"] = {"rho": get(s13, "positive", "tests", "rho"), "p": get(s13, "positive", "tests", "p_rho"),
                        "partial_rho": get(s13, "positive", "tests", "partial_rho"), "p_partial": get(s13, "positive", "tests", "p_partial_rho")}
out["goal_met"] = {k: i(s14, "goal_met", k, "n") for k in ("Yes", "Partly", "No")}

assert sum(out["groups"].values()) == N, "Action groups do not add up to the base"
assert sum(out["followed"].values()) == N, "Followed-advice categories do not add up to the base"
assert sum(out["feelings"][k] for k in ("lower", "same", "higher")) == N, "Feelings do not add up to the base"

dest = ROOT / "data" / "public" / "part3b_summary.json"
dest.write_text(json.dumps(out, indent=1), encoding="utf-8")
print("Wrote", dest, "base =", N)
