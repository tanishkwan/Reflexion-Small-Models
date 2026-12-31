import json, os, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "..", "results")
# Usage: python src/analysis/three_seeds.py  (reads results/*_seed{1,2,3}.jsonl)
M=["baseline","retry","epm","reflexion","oracle_retry","oracle_reflexion"]
SELF=["retry","epm","reflexion"]
res={m:[] for m in M}; extra={k:[] for k in ["suite_ok","test_ok","corr_fail_own","p_corr_pass","refl_break_wrongtest","refl_breaks","q_test"]}
broke={m:[] for m in M[1:]}; fixed={m:[] for m in M[1:]}
for s in (1,2,3):
    rows=[json.loads(l) for l in open(os.path.join(RES, f"results_v32_Qwen2.5-Coder-1.5B-Instruct_seed{s}.jsonl"))]; N=len(rows)
    fin=lambda r,m: r["methods"][m]["attempts"][-1]["hidden_pass"]
    res["baseline"].append(100*sum(r["baseline_hidden_pass"] for r in rows)/N)
    for m in M[1:]:
        res[m].append(100*sum(fin(r,m) for r in rows)/N)
        broke[m].append(sum(r["baseline_hidden_pass"] and not fin(r,m) for r in rows))
        fixed[m].append(sum((not r["baseline_hidden_pass"]) and fin(r,m) for r in rows))
    flags=[x for r in rows for x in r["self_tests_correct"]]
    extra["test_ok"].append(100*sum(flags)/len(flags))
    su=[r for r in rows if r["self_tests"]]
    extra["suite_ok"].append(100*sum(all(r["self_tests_correct"]) for r in su)/len(su))
for m in M:
    v=res[m]; print(f"{m:>17}: " + " / ".join(f"{x:.1f}" for x in v) + f"  -> mean {st.mean(v):.1f} ± {st.stdev(v):.1f}")
print()
for m in M[1:]:
    print(f"{m:>17}: broke correct {broke[m]} mean {st.mean(broke[m]):.1f} | fixed wrong {fixed[m]} mean {st.mean(fixed[m]):.1f}")
for k in ["test_ok","suite_ok"]:
    v=extra[k]; print(k, [round(x,1) for x in v], f"mean {st.mean(v):.1f} ± {st.stdev(v):.1f}")
