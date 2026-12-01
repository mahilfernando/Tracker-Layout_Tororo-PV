"""Tororo Police Station – grid-failure back-up: load list, inverter (3.3 kW vs 5 kW) and battery sizing.
Usage: python3 build_backup_sizing.py <in.xlsx> <out.xlsx>"""
import sys
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import FormulaRule

wb = load_workbook(sys.argv[1])
NAVY = "FF1E3F8F"; thin = Side(style="thin", color="FF999999"); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
F = lambda **k: Font(name="Arial", size=k.pop("size", 10), **k)
BLUE = F(color="FF0000FF"); HDRF = F(b=True, color="FFFFFFFF"); HDR = PatternFill("solid", fgColor=NAVY)
TOT = PatternFill("solid", fgColor="FF92D050"); KEY = PatternFill("solid", fgColor="FFFFFF00")
def put(ws, a, v, font=None, fmt=None, fill=None, box=True, al=None):
    c = ws[a]; c.value = v; c.font = font or F()
    if fmt: c.number_format = fmt
    if fill: c.fill = fill
    if box: c.border = BOX
    if al: c.alignment = al
    return c
def header(ws, row, labels, col0=1, h=30):
    for i, t in enumerate(labels):
        c = ws.cell(row, col0 + i, t); c.font = HDRF; c.fill = HDR; c.border = BOX
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[row].height = h

# ================= Sheet1 -> Inputs =================
ws = wb["Sheet1"]; ws.title = "Inputs"
for row in ws["A1:D30"]:
    for c in row: c.value = None; c.border = Border(); c.fill = PatternFill()
ws["A1"] = "TORORO POLICE STATION – GRID-FAILURE BACK-UP (inverter + battery)"; ws["A1"].font = F(b=True, size=12, color=NAVY)
ws["A2"] = "Blue = input. Change a value and every check recalculates."; ws["A2"].font = F(i=True, color="FF5B6673")
header(ws, 4, ["Parameter", "Value", "Unit", "Note"])
inputs = [
    ("Supply voltage", 230, "V", "Single-phase", "0"),
    ("Inverter option 1 – continuous rating", 3.3, "kW", "Planned (e.g. 3.5 kVA / 24 V off-grid inverter)", "0.0"),
    ("Inverter option 2 – continuous rating", 5.0, "kW", "Alternative (5 kVA / 48 V off-grid inverter)", "0.0"),
    ("Inverter surge rating (× continuous, ≈ 5 s)", 2, "x", "Typical off-grid inverter – confirm datasheet", "0.0"),
    ("Design margin on running load", 1.25, "x", "Inverter should not run above 80 % continuously", "0.00"),
    ("Inverter efficiency (battery → AC)", 0.9, "", "Off-grid inverter at part load", "0%"),
    ("Battery type", "LiFePO4", "", "", "@"),
    ("Usable depth of discharge", 0.9, "", "LiFePO4", "0%"),
    ("Battery module – 24 V system (25.6 V 100 Ah)", 2.56, "kWh", "per module", "0.00"),
    ("Battery module – 48 V system (51.2 V 100 Ah)", 5.12, "kWh", "per module", "0.00"),
    ("Battery module max. continuous current", 100, "A", "100 A BMS – confirm datasheet", "0"),
    ("Office hours", 8, "h", "Equipment running time on a normal working day", "0"),
    ("Back-up time – short outage (office hours)", 4, "h", "Design case A", "0"),
    ("Back-up time – full working day", 8, "h", "Design case B", "0"),
    ("Laser printers on the back-up circuit?", "No", "Yes/No", "Budget option: print only when the grid is on", "@"),
]
for i, (p, v, u, n, fm) in enumerate(inputs):
    r = 5 + i
    put(ws, f"A{r}", p); put(ws, f"B{r}", v, BLUE, fm, al=Alignment(horizontal="center")); put(ws, f"C{r}", u); put(ws, f"D{r}", n, F(size=9, color="FF5B6673"))
ws["B19"].fill = KEY
ws.column_dimensions["A"].width = 44; ws.column_dimensions["B"].width = 12; ws.column_dimensions["C"].width = 8; ws.column_dimensions["D"].width = 50
IN = {k: f"Inputs!$B${5+i}" for i, k in enumerate(["V", "INV1", "INV2", "SURGE", "MARGIN", "EFF", "TYPE", "DOD", "B24", "B48", "IBAT", "OFFH", "HA", "HB", "LASER"])}

# ================= Sheet2 -> Load List =================
ls = wb["Sheet2"]; ls.title = "Load List"
ls["A2"] = "2. Load assessment – loads kept on during a grid failure"
ls["A3"] = "  Day = 07:00–18:00, night = 18:00–07:00. kW each from measured W / A (kW = A × 230 V ÷ 1000) or typical values (blue)."
ls["M7"] = None
for c in "ABCDEFGHIJKLM":
    for r in range(43, 53): ls[f"{c}{r}"].value = None; ls[f"{c}{r}"].fill = PatternFill(); ls[f"{c}{r}"].border = Border()
header(ls, 5, ["Load", "Qty", "kW each", "Day h", "Night h", "Factor", "Day kWh", "Night kWh", "Daily kWh",
               "Connected kW", "Office-hours avg kW", "Laser printer?", "Reading / basis"])
# typical values: (kW expression, day h, night h, factor, laser, note)
T = {"light": ("=7/1000", 4, 12, 0.7, "", "7 W LED"),
     "socket": (0.1, 8, 4, 0.3, "", "Phone chargers / small fan – typical 100 W"),
     "pc": (0.1, 8, 0, 0.7, "", "Office desktop running ≈ 100 W (label 4.2 A is max., not running)"),
     "mon": (0.025, 8, 0, 0.7, "", "24\" LED monitor ≈ 25 W"),
     "dvr": (0.06, 11, 13, 1, "", "DVR + cameras ≈ 60 W, 24 h")}
rows = {7: "light", 8: "socket", 10: "pc", 12: "mon", 13: "light", 15: "light", 16: "socket", 17: "pc", 19: "mon",
        21: "pc", 22: "mon", 24: "dvr", 25: "light", 28: "mon", 29: "pc", 30: "light", 32: "light", 33: "mon", 34: "pc",
        36: "pc", 38: "light", 39: "mon", 41: "light"}
printers = {11: ("=9/1000", 0.5, "", "9 W (measured)"), 18: ("=2.9*230/1000", 0.05, "Yes", "2.9 A × 230 V – laser, fuser only while printing"),
            23: ("=18/1000", 0.5, "", "18 W (measured)"), 27: ("=2.5*230/1000", 0.05, "Yes", "2.5 A × 230 V – laser"),
            37: ("=3.7*230/1000", 0.05, "Yes", "3.7 A × 230 V – laser")}
for r in (19, 25):  # qty missing in the list – assume 1
    ls[f"B{r}"] = 1
for r in range(7, 42):
    if r in rows: kw, dh, nh, fac, las, note = T[rows[r]]
    elif r in printers: kw, fac, las, note = printers[r]; dh, nh = 8, 0
    else: continue
    if r in (19, 25): note += " – qty assumed 1"
    put(ls, f"C{r}", kw, BLUE, "0.000"); put(ls, f"D{r}", dh, BLUE, "0"); put(ls, f"E{r}", nh, BLUE, "0"); put(ls, f"F{r}", fac, BLUE, "0.00")
    put(ls, f"G{r}", f"=B{r}*C{r}*D{r}*F{r}", fmt="0.00"); put(ls, f"H{r}", f"=B{r}*C{r}*E{r}*F{r}", fmt="0.00")
    put(ls, f"I{r}", f"=G{r}+H{r}", fmt="0.00"); put(ls, f"J{r}", f"=B{r}*C{r}", fmt="0.000")
    put(ls, f"K{r}", f'=IF(D{r}>0,B{r}*C{r}*F{r},0)', fmt="0.000"); put(ls, f"L{r}", las, BLUE, al=Alignment(horizontal="center"))
    put(ls, f"M{r}", note, F(size=9, color="FF5B6673"))
for r in (11, 18, 23, 27, 37): ls[f"C{r}"].number_format = "0.000"
# totals
R = 43
put(ls, f"A{R}", "TOTAL – all loads", F(b=True), fill=TOT)
for c in "GHIJK": put(ls, f"{c}{R}", f"=SUM({c}7:{c}41)", F(b=True), "0.00", TOT)
put(ls, f"A{R+1}", "of which laser printers", F(i=True))
for c in "GHIJK": put(ls, f"{c}{R+1}", f'=SUMIF($L$7:$L$41,"Yes",{c}7:{c}41)', F(i=True), "0.00")
put(ls, f"A{R+2}", "TOTAL on back-up circuit (per Inputs: laser on back-up?)", F(b=True), fill=TOT)
for c in "GHIJK": put(ls, f"{c}{R+2}", f'={c}{R}-IF({IN["LASER"]}="Yes",0,{c}{R+1})', F(b=True), "0.00", TOT)
put(ls, f"A{R+3}", "Largest single laser printer (kW)", F(i=True)); put(ls, f"J{R+3}", '=SUMPRODUCT(MAX((L7:L41="Yes")*J7:J41))', F(i=True), "0.000")
for k, w in {"A": 34, "B": 6, "C": 9, "D": 7, "E": 7, "F": 7, "G": 9, "H": 9, "I": 9, "J": 11, "K": 11, "L": 9, "M": 48}.items():
    ls.column_dimensions[k].width = w

# ================= Inverter & Battery =================
sz = wb.create_sheet("Inverter & Battery")
sz["A1"] = "3. Inverter and battery sizing – grid failure"; sz["A1"].font = F(b=True, size=14, color=NAVY)
L = "'Load List'!"
# --- inverter
sz["A3"] = "A. Inverter – 3.3 kW or 5 kW?"; sz["A3"].font = F(b=True, color=NAVY)
header(sz, 4, ["Load case", "Running load (kW)", "× margin (kW)", "3.3 kW inverter", "5 kW inverter", "Basis"])
cases = [
    ("1. Back-up loads, no laser printers", f"={L}$J$43-{L}$J$44", "All PCs, monitors, lights, sockets, DVR, inkjets on at once"),
    ("2. + one laser printer printing", f"={L}$J$43-{L}$J$44+{L}$J$46", "Realistic: one laser prints at a time"),
    ("3. + all laser printers printing together", f"={L}$J$43", "Worst case – all 3 lasers at the same moment"),
]
for i, (lab, f, basis) in enumerate(cases):
    r = 5 + i
    put(sz, f"A{r}", lab); put(sz, f"B{r}", f, fmt="0.00"); put(sz, f"C{r}", f"=B{r}*{IN['MARGIN']}", fmt="0.00")
    put(sz, f"D{r}", f'=IF(C{r}<={IN["INV1"]},"OK",IF(B{r}<={IN["INV1"]},"Tight","Too small"))', al=Alignment(horizontal="center"))
    put(sz, f"E{r}", f'=IF(C{r}<={IN["INV2"]},"OK",IF(B{r}<={IN["INV2"]},"Tight","Too small"))', al=Alignment(horizontal="center"))
    put(sz, f"F{r}", basis, F(size=9, color="FF5B6673"))
put(sz, "A8", "Laser fuser switch-on (cold lamp ≈ 2× running, < 1 s) – largest laser + case 1", F(size=9))
put(sz, "B8", f"=B5+2*{L}$J$46", fmt="0.00")
put(sz, "C8", "surge limit →", F(size=9)); put(sz, "D8", f'=IF(B8<={IN["INV1"]}*{IN["SURGE"]},"OK","Too small")', al=Alignment(horizontal="center"))
put(sz, "E8", f'=IF(B8<={IN["INV2"]}*{IN["SURGE"]},"OK","Too small")', al=Alignment(horizontal="center"))
put(sz, "F8", "Checked against inverter surge rating", F(size=9, color="FF5B6673"))

# --- battery
sz["A11"] = "B. Battery – energy needed during a grid failure (back-up circuit)"; sz["A11"].font = F(b=True, color=NAVY)
header(sz, 12, ["Design case", "Energy at AC (kWh)", "Battery energy needed (kWh)", "24 V: 2.56 kWh modules", "48 V: 5.12 kWh modules", "Basis"])
bcases = [
    ("A. Short outage in office hours", f"={L}$K$45*{IN['HA']}", "Office-hours average load × outage hours"),
    ("B. Full working day without grid", f"={L}$K$45*{IN['HB']}", "Office-hours average load × office hours"),
    ("C. 24 h without grid (day + night)", f"={L}$I$45", "Daily kWh of the back-up loads (incl. night lights, DVR, sockets)"),
]
for i, (lab, f, basis) in enumerate(bcases):
    r = 13 + i
    put(sz, f"A{r}", lab); put(sz, f"B{r}", f, fmt="0.00")
    put(sz, f"C{r}", f"=B{r}/{IN['EFF']}/{IN['DOD']}", fmt="0.00")
    put(sz, f"D{r}", f"=ROUNDUP(C{r}/{IN['B24']},0)", fmt='0" nos"', al=Alignment(horizontal="center"))
    put(sz, f"E{r}", f"=ROUNDUP(C{r}/{IN['B48']},0)", fmt='0" nos"', al=Alignment(horizontal="center"))
    put(sz, f"F{r}", basis, F(size=9, color="FF5B6673"))
put(sz, "A16", "Installed energy – case B module count (kWh)", F(size=9, i=True))
put(sz, "F16", "Battery energy needed = AC energy ÷ inverter efficiency ÷ DoD", F(size=9, color="FF5B6673"))

# --- battery current
sz["A18"] = "C. Battery current – the inverter must be able to draw its full power"; sz["A18"].font = F(b=True, color=NAVY)
header(sz, 19, ["Inverter / battery voltage", "Inverter kW", "Battery current at full power (A)", "Min. 100 A modules in parallel", "Note", ""])
for i, (lab, kw, vb, note) in enumerate([("3.3 kW / 24 V", IN["INV1"], 25.6, "24 V inverters draw high current – thick battery cables"),
                                         ("3.3 kW / 48 V", IN["INV1"], 51.2, "Lower current, any 48 V module count works"),
                                         ("5 kW / 48 V", IN["INV2"], 51.2, "5 kW inverters are normally 48 V")]):
    r = 20 + i
    put(sz, f"A{r}", lab); put(sz, f"B{r}", f"={kw}", fmt="0.0")
    put(sz, f"C{r}", f"=B{r}*1000/{vb}/{IN['EFF']}", fmt="0")
    put(sz, f"D{r}", f"=ROUNDUP(C{r}/{IN['IBAT']},0)", fmt='0" nos"', al=Alignment(horizontal="center"))
    put(sz, f"E{r}", note, F(size=9, color="FF5B6673"))

# --- recommendation (formula-driven text kept short)
sz["A24"] = "D. Result"; sz["A24"].font = F(b=True, color=NAVY)
put(sz, "A25", "Running load on back-up circuit (kW)"); put(sz, "B25", f'=IF({IN["LASER"]}="Yes",B6,B5)', fmt="0.00")
put(sz, "A26", "Suggested inverter"); put(sz, "B26", f'=IF(B25*{IN["MARGIN"]}<={IN["INV1"]},"3.3 kW is enough","5 kW needed")', F(b=True), fill=KEY)
put(sz, "A27", "Suggested battery (48 V) – case A / B / C"); put(sz, "B27", '=E13&" / "&E14&" / "&E15&" × 5.12 kWh"', F(b=True), fill=KEY)
put(sz, "A28", "Suggested battery (24 V) – case A / B / C"); put(sz, "B28", '=D13&" / "&D14&" / "&D15&" × 2.56 kWh"', F(b=True), fill=KEY)
for r in range(16, 17):
    put(sz, f"D{r}", f"=D14*{IN['B24']}", F(size=9, i=True), "0.0"); put(sz, f"E{r}", f"=E14*{IN['B48']}", F(size=9, i=True), "0.0")
green = PatternFill("solid", fgColor="FFD4EDDA"); amber = PatternFill("solid", fgColor="FFFFF3CD"); red = PatternFill("solid", fgColor="FFF8D7DA")
for rng in ("D5:E8",):
    sz.conditional_formatting.add(rng, FormulaRule(formula=['D5="OK"'], fill=green))
    sz.conditional_formatting.add(rng, FormulaRule(formula=['D5="Tight"'], fill=amber))
    sz.conditional_formatting.add(rng, FormulaRule(formula=['D5="Too small"'], fill=red))
for k, w in {"A": 46, "B": 16, "C": 18, "D": 18, "E": 18, "F": 52}.items(): sz.column_dimensions[k].width = w
wb.move_sheet("Inverter & Battery", offset=0)
wb.active = wb.sheetnames.index("Inverter & Battery")
wb.save(sys.argv[2]); print("saved", sys.argv[2])
