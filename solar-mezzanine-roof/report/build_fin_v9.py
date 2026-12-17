"""proposal_fin_v9.json: 299 x 550 W (164.45 kWp). Energy = PVsyst P50 (185.38 kWp run) scaled by kWp; capex/BOQ from the workings."""
import json
from openpyxl import load_workbook
F = json.load(open("proposal_fin_v8.json"))
wb = load_workbook("Kampala_Marriott_PV_Workings_P50_PVsyst.xlsx", data_only=True); b = wb["BOQ"]
KWP, KWP0 = wb["Layout"]["B28"].value, 185.38; k = KWP / KWP0
F["kwp"] = KWP
capex = float(int(b["F14"].value + 0.5))   # quoted price, whole USD (half-up)
F["boq"] = {str(r): b[f"F{r}"].value for r in range(4, 18)}
F["epc"], F["margin"] = b["H14"].value, b["H15"].value
F["gen"] = [g * k for g in F["gen"]]; F["gen25"] = F["gen25"] * k
F["pvsyst_monthly"] = [round(m * k) for m in F["pvsyst_monthly"]]
F["hourly"] = [h * k for h in F["hourly"]]
tar = F["tar"]; T = F["tou_rows"]
sol = T["Shoulder"][2] * k
for key in ("Shoulder", "Total"):
    r = T[key]; dem = r[1]; r[2] = sol; r[4] = dem - sol; r[5] = sol / dem
    r[8] = sol * 1000 * tar; r[7] = r[6] - r[8]
gen, r_ = F["gen"], 0.10
def cfs(t): return [-capex] + [g * t * 1.02 ** y for y, g in enumerate(gen)]
def npv(c, d=r_): return sum(v / (1 + d) ** i for i, v in enumerate(c))
def irr(c):
    lo, hi = -0.5, 2.0
    for _ in range(200):
        m = (lo + hi) / 2; lo, hi = (m, hi) if npv(c, m) > 0 else (lo, m)
    return m
def payback(c):
    s = 0
    for i, v in enumerate(c):
        if s + v >= 0 and i: return i - 1 + (-s) / v
        s += v
cf = cfs(tar); cum = []; s = 0
for v in cf: s += v; cum.append(s)
dgen = sum(g / (1 + r_) ** (i + 1) for i, g in enumerate(gen))
F.update(capex=capex, cf=cf, cum=cum, npv=npv(cf), irr=irr(cf), pb=payback(cf), lcoe=capex / dgen, sav25=sum(cf[1:]), net25=sum(cf[1:]))
F["sens"] = [[t, cfs(t)[1], payback(cfs(t)), irr(cfs(t)), npv(cfs(t))] for t, *_ in F["sens"]]
F["breakeven"] = tar * capex / (npv(cf) + capex)
json.dump(F, open("proposal_fin_v9.json", "w"))
print({x: round(F[x], 4) for x in ["kwp", "capex", "pb", "irr", "npv", "lcoe", "sav25", "breakeven"]}, round(gen[0]), round(cum[25]))
