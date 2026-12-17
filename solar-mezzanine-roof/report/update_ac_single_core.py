"""Site finding (Dec 2026): AC cable ACCP -> MLVS is 4 x single-core 120 mm2 Cu XLPE/LSHF 0.6/1 kV (Tororo spares), unarmoured."""
import openpyxl
from openpyxl.styles import Font
P = "Kampala_Marriott_PV_Workings_P50_PVsyst.xlsx"
wb = openpyxl.load_workbook(P)
e = wb["DC & AC Earthing System"]
e["B35"] = "Cable 4 × 1C × 120 mm² Cu XLPE/LSHF 0.6/1 kV, trefoil (ACCP → MLVS)"
e["G35"] = "Available spares at Tororo PV (site check Dec 2026: single core × 4, unarmoured)"
e["B36"] = "Protective earth 1C × 70 mm² Cu (ACCP → MLVS)"
e["C36"] = 300
e["G36"] = "REQUIRED – single-core LSHF has no armour, so a separate earth conductor is needed (IEC 60364-5-54: S/2 for S > 35 mm²). Rate to be priced / check spares."
s = wb["AC Cable Sizing"]
B = Font(bold=True)
rows = [
 (61, ["4. Site cable found (Dec 2026): 4 × 1C × 120 mm² Cu XLPE/LSHF 0.6/1 kV, unarmoured"], True),
 (62, ["Option", "Cable", "Circuits (runs)", "Length per run (m)", "Ib nominal (A)", "Ib max (A)", "Protection In (A)", "Iz table (A)", "Grouping factor", "Iz derated (A)", "Current check", "R 90 °C (Ω/km)", "Voltage drop (V)", "Voltage drop (%)", "VD check", "Power loss at nominal (kW)"], True),
]
for r, vals, bold in rows:
    for i, v in enumerate(vals):
        c = s.cell(r, 1 + i, v); c.font = B if bold else c.font
for r, (opt, runs, ib, ibm, inn) in zip((63, 64), (("Combined – 1 set (4 cores found)", 1, "=B22", "=C22", 280), ("Per inverter – 2 sets (8 cores)", 2, "=B21", "=C21", 160))):
    s[f"A{r}"] = opt; s[f"B{r}"] = "1C Cu 120 trefoil"; s[f"C{r}"] = runs; s[f"D{r}"] = "=B11"
    s[f"E{r}"] = ib; s[f"F{r}"] = ibm; s[f"G{r}"] = inn; s[f"H{r}"] = 299; s[f"I{r}"] = 1 if runs == 1 else 0.8
    s[f"J{r}"] = f"=H{r}*I{r}*B13"; s[f"K{r}"] = f'=IF(AND(F{r}<=G{r},G{r}<=J{r}),"OK","FAIL")'
    s[f"L{r}"] = "=F27"; s[f"M{r}"] = f"=SQRT(3)*E{r}*D{r}/1000*L{r}*B10"; s[f"N{r}"] = f"=M{r}/B9"
    s[f"O{r}"] = f'=IF(N{r}<=B12,"OK","FAIL")'; s[f"P{r}"] = f"=C{r}*3*E{r}^2*L{r}*D{r}/1000/1000"
    s[f"N{r}"].number_format = "0.0%"; s[f"M{r}"].number_format = "0.0"; s[f"J{r}"].number_format = "0"; s[f"P{r}"].number_format = "0.00"
notes = ["Iz 299 A: IEC 60364-5-52 Table B.52.5, Method B1 (single cores in conduit/duct), XLPE, 3 loaded conductors – confirm with maker. One set needs an adjustable MCCB set at 280 A (267.4 ≤ 280 ≤ 299).",
         "Voltage drop with one set over 300 m ≈ 5.9 % at nominal output – above the 3 % target. Two sets (one per inverter, 8 cores) give ≈ 2.9 %, or shorten the route.",
         "Single-core installation: lay L1-L2-L3 in trefoil with N alongside, all in the same duct/tray; non-magnetic (aluminium/brass) gland plates; no steel clamps around single cores.",
         "No armour: run a separate 1C × 70 mm² Cu protective earth with the circuit (IEC 60364-5-54 Table 54.2)."]
for i, n in enumerate(notes): s[f"A{66+i}"] = n
wb.save(P)
