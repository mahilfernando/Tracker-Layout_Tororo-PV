"""Rev C of the feasibility report: 299 x 550 W (164.45 kWp), site measurements (Dec 2026), user's cost edits
(AC system lump sum with 4 x 1C 120 mm2 Cu XLPE/LSHF cable from Tororo spares). Annexes 1-5 (no quotation / PVsyst annex).
Keeps the user's own Rev B edits (BOQ "Other"/"Sub Total" rows, sensitivity labels).
Usage: python3 update_feasibility_report_550W.py <in.docx> <out.docx> <image_dir>
image_dir (report/feas_images) holds image6_new.png (1P section), image7_new.png (2P section), image8_new.png (block diagram)."""
import sys, os, io, json, copy
import docx
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
F = json.load(open(os.path.join(HERE, "proposal_fin_v9.json")))
KWP = F["kwp"]; WP = KWP * 1000
capex, B = F["capex"], {int(k): v for k, v in F["boq"].items()}
g1, gen, cf, cum = F["gen"][0], F["gen"], F["cf"], F["cum"]
pb, irr, npv, lcoe, sav25 = F["pb"], F["irr"], F["npv"], F["lcoe"], F["sav25"]
T = F["tou_rows"]; tar = F["tar"]; share = g1 / F["bill"]["annual"]
y1 = cf[1]
r0 = lambda x: int(x + 0.5)                      # half-up rounding, as quoted
usd = lambda x: f"USD {r0(x):,}"
d = docx.Document(sys.argv[1]); IMG = sys.argv[3]

def set_cell(cell, text):
    ps = cell.paragraphs
    if ps[0].runs:
        ps[0].runs[0].text = text
        for r in ps[0].runs[1:]: r.text = ""
    else: ps[0].add_run(text)
    for p in ps[1:]: p._p.getparent().remove(p._p)
def set_par(p, text):
    p.runs[0].text = text
    for r in p.runs[1:]: r.text = ""
def all_pars():
    for p in d.paragraphs: yield p
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                for p in c.paragraphs: yield p
def rep(old, new):
    n = 0
    for p in all_pars():
        if old not in p.text: continue
        done = False
        for r in p.runs:
            if old in r.text: r.text = r.text.replace(old, new); done = True
        if not done: set_par(p, p.text.replace(old, new))
        n += 1
    if not n: print("NOT FOUND", old)
def table_with(first):
    for t in d.tables:
        if t.rows[0].cells[0].text.strip().startswith(first): return t
    print("NOT FOUND table", first)
def par_starting(s):
    for p in d.paragraphs:
        if p.text.strip().startswith(s): return p
    print("NOT FOUND par", s)

# ---- document control ----
for row in table_with("Document No.").rows:
    k = row.cells[0].text.strip()
    if k == "Revision": set_cell(row.cells[1], "Revision B")
    if k == "Date": set_cell(row.cells[1], "18 December 2026")
    if k == "System capacity": set_cell(row.cells[1], f"{KWP:.2f} kWp DC / 160 kW AC, grid-tied")
t = table_with("Rev")
for rev, date, desc in (("B", "9/11/2026", "Updated cables Costing and financials"),):   # client's wording (Dec 2026)
    new = copy.deepcopy(t.rows[-1]._tr); t._tbl.append(new)
    cells = t.rows[-1].cells
    set_cell(cells[0], rev); set_cell(cells[1], date); set_cell(cells[2], desc)

rep("2026.11.04", "2026.12.18")
# ---- executive summary ----
rep("Phase 1: Proceed with the 185.4 kWp", f"Phase 1: Proceed with the {KWP:.2f} kWp")
t = d.tables[3]
for c, v in zip(t.rows[0].cells, [f"{KWP:.2f} kWp", f"{g1/1000:.0f} MWh", f"USD {capex/1000:.0f}k", f"{pb:.1f} yrs"]): set_cell(c, v)
rep("(299 × 620 Wp)", "(299 × 550 Wp)")
for p in all_pars():
    if "USD/Wp)" in p.text and "(0." in p.text:
        for r in p.runs:
            if "USD/Wp" in r.text: r.text = r.text.split("(")[0] + f"({capex/WP:.2f} USD/Wp)"
for row in table_with("Item").rows:
    k = row.cells[0].text.strip()
    v = {"Plant capacity": f"{KWP:.2f} kWp", "Modules": "299 × LONGi 550 Wp (13 rows of 23 solar modules)",
         "Year-1 generation": f"{g1/1000:.0f} MWh ({share*100:.1f}% of annual consumption) – PVsyst P50",
         "Year-1 savings": usd(y1), "Total project cost": usd(capex), "Simple payback": f"{pb:.1f} years",
         "Project IRR": f"{irr*100:.1f}%", "NPV (25 years at 10%)": usd(npv), "Cost of solar energy (LCOE)": f"{lcoe:.3f} USD/kWh",
         "Road to 500 kWp": f"{500-KWP:.0f} kWp, needs other roofs or car-park canopies"}.get(k)
    if v: set_cell(row.cells[1], v)

# ---- generation ----
set_par(par_starting("Year-1 generation"), f"Year-1 generation\t{g1:,.0f} kWh, on average {g1/12:,.0f} kWh/month and {g1/365:,.0f} kWh/day")
set_par(par_starting("25-year generation"), f"25-year generation\t{F['gen25']/1000:,.0f} MWh*")
set_par(par_starting("share of hotel uses"), f"share of hotel uses          100 %, {share*100:.1f} % of annual consumption")
set_par(par_starting("Source: PVsyst"), f"Source: PVsyst V8.1.8 simulation (P50, Meteonorm 9.0 weather, performance ratio 85.4 %, specific yield {g1/KWP:,.0f} kWh/kWp), run for 185.38 kWp and scaled to {KWP:.2f} kWp (299 × 550 W) – Annex 6. Output is highest from January to March and lowest in June.")
months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
mm = F["pvsyst_monthly"]
def chart(fmt, w_in, h_in, dpi):
    fig, ax = plt.subplots(figsize=(w_in, h_in), dpi=dpi)
    v = [x / 1000 for x in mm]; bars = ax.bar(months, v, color="#17375e", width=0.65)
    for b_, x in zip(bars, v): ax.text(b_.get_x() + b_.get_width() / 2, x + 0.6, f"{x:.1f}", ha="center", fontsize=9)
    ax.set_ylim(0, 30); ax.set_yticks(range(0, 31, 5)); ax.set_yticklabels([f"{t:.1f}" for t in range(0, 31, 5)], fontsize=9)
    ax.set_ylabel("MWh per month", fontsize=9, fontweight="bold"); ax.tick_params(axis="x", labelsize=9)
    ax.set_title(f"Monthly PV Generation – Year 1, PVsyst P50 ({KWP:.2f} kWp)", fontsize=13, fontweight="bold")
    ax.grid(axis="y", color="#b0b0b0", lw=0.6); ax.set_axisbelow(True)
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    fig.tight_layout(); b = io.BytesIO(); fig.savefig(b, format=fmt, dpi=dpi); plt.close(fig); return b.getvalue()
imgs = {"image3.png": lambda: chart("png", 1444 / 192, 682 / 192, 192), "image4.svg": lambda: chart("svg", 722 / 96, 341 / 96, 96),
        "image6.png": lambda: open(os.path.join(IMG, "image6_new.png"), "rb").read(),
        "image7.png": lambda: open(os.path.join(IMG, "image7_new.png"), "rb").read(),
        "image8.png": lambda: open(os.path.join(IMG, "image8_new.png"), "rb").read()}
for rel in d.part.rels.values():
    if rel.reltype.endswith("/image"):
        name = rel.target_ref.split("/")[-1]
        if name in imgs: rel.target_part._blob = imgs[name](); print("image", name)

# ---- TOU table ----
for row in table_with("Period").rows[1:]:
    k = row.cells[0].text.strip()
    if k not in ("Shoulder", "Total"): continue
    r = T[k]
    set_cell(row.cells[2], f"{r[2]:.1f}"); set_cell(row.cells[4], f"{r[4]:,.0f}"); set_cell(row.cells[5], f"{r[5]*100:.2f}%")
    set_cell(row.cells[7], f"{r[7]:,.0f}"); set_cell(row.cells[8], f"{r[8]:,.0f}")

# ---- layout + electrical ----
for row in table_with("Zone").rows[1:]:
    k = row.cells[0].text.strip(); n = int(row.cells[3].text.replace(",", ""))
    set_cell(row.cells[4], f"{n*0.55:g}")
t = [t for t in d.tables if t.rows[0].cells[0].text.strip() == "Item" and "Inverter INV-01" in t.rows[0].cells[1].text][0]
for row in t.rows:
    k = row.cells[0].text.strip()
    if k == "DC capacity":
        for c, v in zip(row.cells[1:], ["83.6 kWp", "80.85 kWp", f"{KWP:.2f} kWp"]): set_cell(c, v)
    if k == "DC/AC ratio":
        for c, v in zip(row.cells[1:], [f"{83.6/80:.2f}", f"{80.85/80:.2f}", f"{KWP/160:.2f}"]): set_cell(c, v)
rep("299 × 620 W = 185.4 kWp", f"299 × 550 W = {KWP:.2f} kWp")
rep("291,000 kWh/yr", f"{round(g1, -3):,.0f} kWh/yr"); rep("(24,250 kWh/month)", f"({round(g1/12, -1):,.0f} kWh/month)")
set_par(par_starting("AC combiner panel →"), "AC combiner panel → 4 × 1C × 120 mm² Cu XLPE/LSHF 0.6/1 kV single-core cables laid in trefoil (≈ 300 m, from available spares at Tororo PV) → existing Masterpact NW10 H1 (1000 A) solar incomer on the main LV switchboard. The single-core cables have no armour, so a separate 1C × 70 mm² Cu protective earth conductor runs with the circuit; gland plates for the single cores are non-magnetic.")

# ---- BOQ ----
t = table_with("No.")
rows = {"Supply of PV modules": ("Supply of LONGi PV modules, 550 Wp (299 Nos Modules)", f"{KWP:.2f} kWp", f"{B[4]/WP:.3f}", B[4]),
        "Supply of Mounting structure": ("Supply of Mounting structure (Enerack, 7 tables)", "Lot", "Lump sum", B[6]),
        "Supply of String inverters": (None, None, f"{B[5]/2:,.0f}", B[5]),
        "Supply of DC system": (None, None, f"USD {B[7]/WP:.3f}/Wp", B[7]),
        "Supply of AC system": (None, None, "Lump sum", B[8]), "Earthing": (None, None, "Lump sum", B[9]),
        "Installation, testing": (None, None, "Lump sum", B[10]), "Transport, logistics": (None, None, "Lump sum", B[11])}
for row in t.rows:
    k = row.cells[1].text.strip()
    for key, (desc, qty, rate, amt) in rows.items():
        if k.startswith(key):
            if desc: set_cell(row.cells[1], desc)
            if qty: set_cell(row.cells[2], qty)
            set_cell(row.cells[3], rate); set_cell(row.cells[4], f"{r0(amt):,}")
    if k == "Other": set_cell(row.cells[4], f"{B[13]:,.0f}")
    if k in ("Sub Total", "Sub-total") or k.startswith("Total Project Value"): set_cell(row.cells[4], f"{capex:,.0f}")
    if k == "Specific cost": set_cell(row.cells[4], f"{capex/WP:.3f} USD/Wp")

# ---- financial ----
set_par(par_starting("The solar system needs"), f"The solar system needs a total investment of {usd(capex)} (total project value, excluding taxes). At the avoided shoulder tariff of USD 0.0871/kWh (UGX 357/kWh as billed, excl. VAT, at UGX 4,100/USD), rising 2% a year, it saves about USD {y1/1000:,.1f}k in its first year (PVsyst P50 generation).")
set_par(par_starting("The investment pays back"), f"The investment pays back in about {pb:.1f} years. Over 25 years the project gives an IRR of {irr*100:.1f}% and an NPV of {usd(npv)} at a 10% discount rate, with total savings of about USD {sav25/1000:,.0f},000.")
set_par(par_starting("Solar energy costs about"), f"Solar energy costs about USD {lcoe:.3f}/kWh, below the grid tariff, so every unit generated reduces the hotel’s electricity cost. No O&M or inverter-replacement cost is included in the cash flow.")
for row in table_with("Total investment").rows:
    k = row.cells[0].text.strip()
    v = {"Total investment (excluding taxes)": usd(capex), "Year-1 savings": usd(y1), "Simple payback": f"{pb:.1f} years",
         "Project IRR (25 years, unlevered)": f"{irr*100:.1f} %", "NPV at 10 % discount rate": usd(npv),
         "Levelized cost of energy (LCOE)": f"USD {lcoe:.3f}/kWh", "25-year cumulative savings": usd(sav25)}.get(k)
    if v: set_cell(row.cells[1], v)
S = {round(s[0], 4): s for s in F["sens"]}
slope = (S[0.1][4] - S[0.0871][4]) / (0.1 - tar) * 0.01
be = F["breakeven"]
set_par(par_starting("The base case uses the shoulder"), f"The base case uses the shoulder tariff from the October 2026 bill, UGX 357/kWh (USD 0.0871/kWh at UGX 4,100/USD). If the 40 % energy rebate shown on the bill is applied to the saved energy, the avoided cost falls to USD 0.0522/kWh; if VAT on electricity cannot be recovered it rises to USD 0.1027/kWh. Each USD 0.01/kWh change in the avoided tariff moves the NPV by about USD {slope/1000:.1f}k. The break-even tariff (NPV = 0 at 10 %) is about USD {be:.4f}/kWh, roughly {round((1-be/tar)*100)} % below the current shoulder tariff.")
for row in table_with("Avoided tariff").rows[1:]:
    lab = row.cells[0].text.strip().split()[0]
    s = S.get(round(float(lab), 4))
    if s: set_cell(row.cells[1], f"{s[2]:.1f}"); set_cell(row.cells[2], f"{s[3]*100:.1f}%"); set_cell(row.cells[3], f"{s[4]:,.0f}")
    else: print("no sens row", lab)
set_par(par_starting("For an investment of"), f"For an investment of {usd(capex)}, the system saves about USD {y1/1000:,.1f}k in its first year, rising with the tariff*. The investment is recovered in about {pb:.1f} years, and over 25 years the hotel's cumulative net cash flow reaches {usd(cum[25])}.")
fmt = lambda x: f"({-x:,.0f})" if x < 0 else f"{x:,.0f}"
for row in table_with("Year").rows[1:]:
    y = int(row.cells[0].text.strip())
    if y == 0: set_cell(row.cells[4], fmt(cf[0])); set_cell(row.cells[5], fmt(cum[0])); continue
    set_cell(row.cells[1], f"{gen[y-1]:,.0f}"); set_cell(row.cells[2], f"{tar*1.02**(y-1):.3f}")
    set_cell(row.cells[3], f"{cf[y]:,.0f}"); set_cell(row.cells[4], f"{cf[y]:,.0f}"); set_cell(row.cells[5], fmt(cum[y]))

# ---- expansion ----
for row in table_with("Option").rows:
    a = row.cells[0].text
    if a.startswith("Phase 1"): set_cell(row.cells[1], f"{KWP:.2f} kWp"); set_cell(row.cells[2], f"{g1/1000:.0f} MWh"); set_cell(row.cells[3], f"{capex:,.0f}")
    if a.startswith("Indicative total"):
        set_cell(row.cells[1], f"{KWP+250:.0f} kWp"); set_cell(row.cells[2], f"{g1/1000+370:.0f} MWh")
        set_cell(row.cells[4], f"{(g1+370000)/F['bill']['annual']*100:.1f} % of hotel consumption")

# ---- assumptions ----
rep("(291,051 kWh/yr)", f"({g1:,.0f} kWh/yr, scaled from the 185.38 kWp PVsyst run)")

# ---- annexes 1-5 (client, 18-Dec-2026): drop 6 (quotation); PVsyst becomes Annex 6 ----
for p in list(d.paragraphs):
    if p.text.strip().startswith("6.Quotation"): p._p.getparent().remove(p._p)
rep("7.PVsyst Simulation Report", "6.PVsyst Simulation Report (185.38 kWp run; yield scaled to 164.45 kWp)")
rep("4.Data Sheet of Solar Module", "4.Data Sheet of Solar Module (LONGi Hi-MO 5 LR5-72HBD 550 W)")
d.save(sys.argv[2]); print("saved", sys.argv[2])
