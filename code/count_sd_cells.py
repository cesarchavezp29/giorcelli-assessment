"""Count SD-bound cells on the audited side with the base-rate protocol.

Runs every audit script that applies an SD bound with the bound functions instrumented
and every ledger writer disabled (so reclassified ledger rows are not overwritten).
Each distinct (mean, sd, min, max, n) call is one cell. Output: 07_pdf_checks/sd_cells_audited.csv
"""
import sys, os, io, csv, runpy, contextlib
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(os.path.dirname(HERE))
import checks, agent_common, agent2_log

checks.log_finding = lambda *a, **k: None
agent2_log.log = lambda *a, **k: None
cells = {}
cur = {"script": ""}
_ub, _lb = checks.sd_upper_bound, agent_common.sd_lower_bound
_ubc, _lbc = checks.sd_bound_check, agent_common.sd_lb_check


def key(kind, mean, sd, lo, hi, n):
    return (cur["script"], kind, str(mean), str(sd), str(lo), str(hi), str(n))


def ub_check(mean, sd, lo, hi, n=None):
    r = _ubc(mean, sd, lo, hi, n)
    cells[key("upper", mean, sd, lo, hi, n)] = r["possible"]
    return r


def lb_check(mean, sd, lo, hi, n):
    r = _lbc(mean, sd, lo, hi, n)
    cells[key("lower", mean, sd, lo, hi, n)] = r["possible"]
    return r


def ub_raw(mean, lo, hi, n=None, integer_bounds_exact=True):
    v = _ub(mean, lo, hi, n, integer_bounds_exact)
    cells.setdefault(key("upper_raw", mean, "", lo, hi, n), round(v, 4))
    return v


def lb_raw(mean, lo, hi, n):
    v = _lb(mean, lo, hi, n)
    cells.setdefault(key("lower_raw", mean, "", lo, hi, n), round(v, 4))
    return v


checks.sd_bound_check, agent_common.sd_lb_check = ub_check, lb_check
scripts = ["aer2019_table1.py", "agent2_civvic.py", "agent2_pows.py", "agent2_sino.py", "agent3_faith_tables.py",
           "agent_esmwt_tables.py", "agent_twi_table1.py", "agent_twi_tableA15.py", "log_agent2.py"]
for s in scripts:
    cur["script"] = s
    # raw functions are patched only while no wrapper is running, to avoid double counting
    checks.sd_upper_bound, agent_common.sd_lower_bound = ub_raw, lb_raw
    _wrapped_ub = checks.sd_bound_check

    def ub_check_inner(mean, sd, lo, hi, n=None):
        checks.sd_upper_bound = _ub
        try:
            return ub_check(mean, sd, lo, hi, n)
        finally:
            checks.sd_upper_bound = ub_raw

    def lb_check_inner(mean, sd, lo, hi, n):
        agent_common.sd_lower_bound = _lb
        try:
            return lb_check(mean, sd, lo, hi, n)
        finally:
            agent_common.sd_lower_bound = lb_raw

    checks.sd_bound_check, agent_common.sd_lb_check = ub_check_inner, lb_check_inner
    buf = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
    try:
        sys.argv = [s] + (["downloads/extra/faith_interrupted.txt"] if s == "agent3_faith_tables.py" else [])
        with contextlib.redirect_stdout(buf):
            runpy.run_path(os.path.join(HERE, s), run_name="__main__")
        status = "ok"
    except SystemExit:
        status = "exit"
    except Exception as e:
        status = f"error {type(e).__name__}: {e}"
    print(s, status, sum(1 for k in cells if k[0] == s))
out = os.path.join(HERE, "..", "07_pdf_checks", "sd_cells_audited.csv")
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["script", "kind", "mean", "sd", "min", "max", "n", "possible_or_bound"])
    for k, v in cells.items():
        w.writerow(list(k) + [v])
print("cells:", len(cells), "->", out)
