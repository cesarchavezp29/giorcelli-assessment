"""1940 college graduates by age/sex/race from Census Table A-1 / A-2 (hst_attain01/02.xlsx)."""
import sys, openpyxl
sys.stdout.reconfigure(encoding="utf-8")
base = "D:/Giorcelli_Audit/08_history/census1940/"
for f in ["hst_attain01", "hst_attain02"]:
    ws = openpyxl.load_workbook(base + f + ".xlsx", data_only=True).active
    sec = None
    for r in ws.iter_rows(values_only=True):
        v = [c for c in r if c is not None]
        if not v: continue
        if isinstance(v[0], str) and len(v) == 1: sec = v[0]; continue
        if v[0] == 1940: print(f, "|", sec, "|", v[1:9])
