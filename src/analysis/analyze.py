# Usage: python src/analysis/analyze.py results/results_v32_Qwen2.5-Coder-1.5B-Instruct_seed1.jsonl
import json, sys, statistics as st
rows = [json.loads(l) for l in open(sys.argv[1])]
N = len(rows)
M = ["retry", "epm", "reflexion", "oracle_retry", "oracle_reflexion"]
SELF = ["retry", "epm", "reflexion"]
fin = lambda r, m: r["methods"][m]["attempts"][-1]
print("problems:", N, "| model:", rows[0]["model"], "| seed:", rows[0]["seed"])

print("\n== 1. pass rates (HumanEval+ | original HumanEval) ==")
print(f"  {'baseline':>17}: {sum(r['baseline_hidden_pass'] for r in rows)/N:.1%} | {sum(r['baseline_he_base_pass'] for r in rows)/N:.1%}")
for m in M:
    print(f"  {m:>17}: {sum(fin(r,m)['hidden_pass'] for r in rows)/N:.1%} | {sum(fin(r,m)['he_base_pass'] for r in rows)/N:.1%}")

print("\n== 2. pass rate after attempt k (carry final forward) ==")
for m in M:
    vals = []
    for k in range(3):
        vals.append(sum((r["methods"][m]["attempts"][min(k, len(r["methods"][m]["attempts"])-1)]["hidden_pass"]) for r in rows)/N)
    print(f"  {m:>17}: " + "  ".join(f"k={k+1}: {v:.1%}" for k, v in enumerate(vals)))

print("\n== 3. self-test quality ==")
flags = [x for r in rows for x in r["self_tests_correct"]]
print(f"  individual tests correct: {sum(flags)}/{len(flags)} = {sum(flags)/len(flags):.1%}")
suites = [r for r in rows if r["self_tests"]]
allok = sum(all(r["self_tests_correct"]) for r in suites)
print(f"  problems whose WHOLE suite is correct: {allok}/{len(suites)} = {allok/len(suites):.1%}")
print(f"  avg tests/problem: {st.mean(len(r['self_tests']) for r in rows):.2f} | zero-test problems: {[r['task_id'] for r in rows if not r['self_tests']]}")
print(f"  problems with converted (unittest/pytest) tests: {sum(r['tests_converted_from_unittest']>0 for r in rows)}")

print("\n== 4. confusion matrix (attempt 1 once + all later self-test-method attempts) ==")
cm = dict(TP=0, FN=0, FP=0, TN=0)
def add(a):
    s, h = a["self_pass"], a["hidden_pass"]
    cm["TP" if s and h else "FN" if h else "FP" if s else "TN"] += 1
for r in rows:
    add(r["methods"]["retry"]["attempts"][0])
    for m in SELF:
        for a in r["methods"][m]["attempts"][1:]: add(a)
print(" ", cm)
print(f"  P(code correct | self-tests PASS) = {cm['TP']/max(cm['TP']+cm['FP'],1):.1%}   (Reflexion paper, GPT-4 HumanEval: 99%)")
print(f"  P(code correct | self-tests FAIL) = {cm['FN']/max(cm['FN']+cm['TN'],1):.1%}   (Reflexion paper: 40%)")
a1 = [r["methods"]["retry"]["attempts"][0] for r in rows]
corr1 = [a for a in a1 if a["hidden_pass"]]
print(f"  attempt 1: correct code that FAILED its own tests: {sum(not a['self_pass'] for a in corr1)}/{len(corr1)} = {sum(not a['self_pass'] for a in corr1)/len(corr1):.1%}")
wrong1 = [a for a in a1 if not a["hidden_pass"]]
print(f"  attempt 1: wrong code that PASSED its own tests:  {sum(a['self_pass'] for a in wrong1)}/{len(wrong1)} = {sum(a['self_pass'] for a in wrong1)/len(wrong1):.1%}")

print("\n== 5. false-alarm recovery: correct code + failed self-test → was the NEXT attempt still correct? ==")
for m in SELF:
    tot = keep = 0
    for r in rows:
        at = r["methods"][m]["attempts"]
        for i in range(len(at) - 1):
            if at[i]["hidden_pass"] and not at[i]["self_pass"]:
                tot += 1; keep += at[i+1]["hidden_pass"]
    print(f"  {m:>10}: stayed correct {keep}/{tot} = {keep/max(tot,1):.1%}")

print("\n== 6. broken correct first answers: did the problem have a WRONG self-test? ==")
for m in SELF:
    br = [r for r in rows if r["baseline_hidden_pass"] and not fin(r, m)["hidden_pass"]]
    bad = sum((not all(r["self_tests_correct"])) for r in br if r["self_tests"])
    print(f"  {m:>10}: broken {len(br)}, of which had ≥1 wrong self-test: {bad} ({bad/max(len(br),1):.0%})")

print("\n== 7. reflections ==")
R = [(r["task_id"], m, a) for r in rows for m in ("reflexion", "oracle_reflexion") for a in r["methods"][m]["attempts"] if a["raw_reflection"]]
for m in ("reflexion", "oracle_reflexion"):
    rr = [a for t, mm, a in R if mm == m]
    print(f"  {m:>17}: {len(rr)} reflections | wrote code despite 'no code': {sum(a['wrote_code'] for a in rr)/max(len(rr),1):.0%} | "
          f"next attempt correct: {sum(a['hidden_pass'] for a in rr)/max(len(rr),1):.1%} | avg words: {st.mean(len(a['reflection'].split()) for a in rr):.0f}")
doubt = [a for t, m, a in R if any(w in a["reflection"].lower() for w in ("test is wrong", "test case is incorrect", "test is incorrect", "expected output is wrong", "assertion is incorrect", "test itself", "incorrect test", "wrong test"))]
print(f"  reflections that question the TEST (keyword search): {len(doubt)}/{len(R)}")
