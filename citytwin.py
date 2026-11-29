"""One entry point for the backend.

  python3 citytwin.py build                 rebuild registry JSON from authoring files
  python3 citytwin.py validate              check every record and cross-reference
  python3 citytwin.py ask "question"        answer from the registry and models
  python3 citytwin.py ingest [--dry-run]    add contributions from contrib/inbox
  python3 citytwin.py demo                  write example outputs to outputs/
  python3 citytwin.py export                write dist/bundle.json for the frontend
  python3 citytwin.py coverage              methods and cases per topic
  python3 citytwin.py models                which open-source engines are installed (else fallbacks run)
  python3 citytwin.py sensitivity           rank model inputs by influence (Sobol), cached for the briefs
  python3 citytwin.py briefs                issue-to-solution briefs for the dashboard (cities/bengaluru/briefs, dist/briefs.md)"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)


def export():
    from engine.registry import Registry
    from engine import transfer, scenario
    from engine.modules import household as H, budget as BU
    reg = Registry()
    F, hp = H.factors(reg.factors), reg.params("household")
    base, rows = H.compare(hp, F, reg.practices)
    rank = {}
    for t in reg.topics:
        recs, warns = transfer.rank(reg.cases, reg.city, t["id"])
        rank[t["id"]] = dict(candidates=recs[:15], warnings=warns)
    bundle = dict(version=open(os.path.join(HERE, "registry", "VERSION")).read().strip() if os.path.exists(os.path.join(HERE, "registry", "VERSION")) else "0.2.0",
                  city=reg.city, topics=reg.topics, methods=reg.methods, cases=reg.cases, evidence=reg.evidence, factors=reg.factors,
                  practices=reg.practices, parameters=reg.parameters, capabilities=reg.capabilities, budget_lines=reg.budget_lines,
                  budget_variance=reg.budget_variance, rankings=rank, baseline=scenario.run(reg)["results"],
                  household=dict(baseline=base, practices=rows, segments=H.segments(hp, F)),
                  budget=dict(allocations=BU.compare(reg.budget_lines), credibility=BU.credibility(reg.budget_variance)))
    os.makedirs(os.path.join(HERE, "dist"), exist_ok=True)
    from engine import briefs as BR
    bundle["briefs"] = BR.build(reg, HERE)
    p = os.path.join(HERE, "dist", "bundle.json")
    json.dump(bundle, open(p, "w", encoding="utf-8"), ensure_ascii=False, default=str)
    print("wrote", p, f"{os.path.getsize(p) / 1e6:.1f} MB")


def coverage():
    from engine.registry import Registry
    reg = Registry(); n = len(reg.topics)
    print(f"{'topic':26s} {'specific':>8s} {'cross':>6s} {'cases':>6s} {'failed+abandoned':>17s}")
    for t in reg.topics:
        ms = [m for m in reg.methods if t["id"] in m["topics"]]
        cs = [c for c in reg.cases if t["id"] in c["topics"]]
        print(f"{t['id']:26s} {sum(len(m['topics']) < n / 2 for m in ms):8d} {sum(len(m['topics']) >= n / 2 for m in ms):6d} {len(cs):6d} "
              f"{sum(c['outcome']['status'] in ('failed', 'abandoned') for c in cs):17d}")


if __name__ == "__main__":
    cmd, rest = (sys.argv[1] if len(sys.argv) > 1 else "help"), sys.argv[2:]
    if cmd == "build": subprocess.run([sys.executable, os.path.join(HERE, "authoring", "build.py")], check=True)
    elif cmd == "validate":
        from engine.registry import Registry
        e = Registry().validate(); print(f"{len(e)} problems"); [print(" ", x) for x in e[:50]]
    elif cmd == "ask":
        from engine.registry import Registry
        from engine.ask import answer, render
        print(render(answer(Registry(), " ".join(rest))))
    elif cmd == "ingest":
        sys.path.insert(0, os.path.join(HERE, "authoring"))
        import ingest
        contrib = rest[rest.index("--contributor") + 1] if "--contributor" in rest else "unknown"
        for r in ingest.run(contributor=contrib, dry="--dry-run" in rest): print(r)
    elif cmd == "demo": subprocess.run([sys.executable, os.path.join(HERE, "run_demo.py")], check=True)
    elif cmd == "export": export()
    elif cmd == "coverage": coverage()
    elif cmd == "models":
        from engine.adapters import status
        for k, v in status().items(): print(f"{k:12s} {'REAL' if v['installed'] else 'fallback':9s} {v['real']}  |  fallback: {v['fallback']}")
    elif cmd == "sensitivity":
        from engine.registry import Registry
        from engine import briefs
        out = briefs.sensitivity(Registry())
        p = os.path.join(HERE, "cities", "bengaluru", "data", "sensitivity.json")
        json.dump(out, open(p, "w"), indent=1, default=float)
        for m, s in out.items():
            print(f"{s['metric']} (baseline {s['baseline']:,}): " + "; ".join(f"{r['id']} {r['ST']:.2f} [{r['status']}]" for r in s["ranking"][:4]))
    elif cmd == "briefs":
        from engine.registry import Registry
        from engine import briefs
        bs = briefs.build(Registry(), HERE)
        print(f"wrote {len(bs)} briefs to cities/bengaluru/briefs/ and dist/briefs.md")
    else: print(__doc__)
