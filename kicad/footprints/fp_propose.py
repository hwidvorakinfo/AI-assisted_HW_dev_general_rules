"""Vytvoří FOOTPRINTY_NAVRH.csv (footprinty nemění). Dávky: A chybné popisy, B Value/název/Reference, C chybějící popisy, D typ SMD/THT."""
import csv, re, collections
from fp_lib import *
# A: ruční opravy (popis, štítky); None = beze změny
FIX = {
 "DFN-12-1EP_3x3mm_AOZ1327": ("DFN, 12 Pin, 3x3mm, 0.5mm pitch, exposed pad, pins 2 and 11 omitted, variant for AOZ1327", None),
 "LGA-12_3x3mm_P0.8mm": ("LGA, 12 Pin, 3x3mm, pitch 0.5x1.0mm", None),
 "L_Toroid_Vertical_L30.0mm_W17.8mm_P15.70mm_Bourns": ("Toroid inductor, vertical, 30.0x17.8mm, pin spacing 15.5mm, Bourns", None),
 "90311-010LF": ("2x5 wire header, 2.00mm pitch, no numbered pads", None),
 "10073599-010LF": ("2x5 wire header, 2.00mm pitch, no numbered pads", None),
 "BF060-08A-B-0600-0280-0305": ("Through hole right angle pin header, 2x04, 2.00mm pitch, double rows", "Through hole pin header right angle THT 2x04 2.00mm double row"),
 "Buzzer_D9.0_H5.5_P5.0": ("Buzzer, diameter 9.0mm, height 5.5mm, pin pitch 5.0mm, THT", "Buzzer magnetic 9mm THT"),
 "C_0306_0816Metric": ("Capacitor SMD 0306 (0816 Metric), reverse geometry (long side terminals)", "capacitor reverse geometry"),
 "C_1812_uni_tester": ("Capacitor SMD, universal footprint for 1206, 1210 and 1812, for testing", "capacitor universal tester"),
 "C_Radial_D8.0mm_H11.5mm_P3.50mm_Horizontal": ("C, Radial series, horizontal mounting, pin pitch=3.50mm, diameter=8mm, height=11.5mm", "C Radial horizontal pin pitch 3.50mm diameter 8mm height 11.5mm"),
 "Crystal_SMD-4Pin_1.6x1.2mm": ("Crystal SMD, 4 pins, 1.6x1.2mm", "SMD SMT crystal"),
 "DFN-10-1EP_2x3mm_P0.5mm_EP0.7x2.4mm": ("DFN, 10 Pin, 2x3mm, 0.5mm pitch, exposed pad 0.7x2.4mm", None),
 "DFN-12-1EP_3x2.7mm_2730-12": ("DFN, 12 Pin, 3x2.7mm, 0.5mm pitch, exposed pad, package 2730-12", None),
 "DFN-8-1EP_6x5mm_P1.27mm_EP3.4x4mm": ("DFN, 8 Pin, 6x5mm, 1.27mm pitch, exposed pad 3.4x4mm", None),
 "D_SOD-128": ("Diode SMD, SOD-128", "SOD-128"), "D_SOD-323": ("Diode SMD, SOD-323", "SOD-323"),
 "FBGA-78_7.5x12mm_Layout2x3x13_P0.8mm": ("FBGA-78, 7.5x12mm, 2x3x13 layout, 0.8mm pitch", None),
 "F_0402_1005Metric": ("Feedthrough filter SMD 0402 (1005 Metric), 3 terminals", "filter feedthrough"),
 "HDMI_2138755-2": ("HDMI type E connector, horizontal, 19 pins, 2138755-2", "HDMI type E connector"),
 "HSOP-8_BP5198B": ("HSOP, 8 Pin, exposed pad, variant for BP5198B", None),
 "IND_Coilcraft_LPS4018": None,
 "JST_PH2P_SMD_HORIZ_2.00MM": ("JST PH series connector, 2 pins, SMD, horizontal, 2.00mm pitch", "connector JST PH horizontal"),
 "JST_SM02B-PASS-SMD_HORIZ_2.00MM": ("JST PA series connector, SM02B-PASS, 2 pins, SMD, horizontal, 2.00mm pitch", "connector JST PA horizontal"),
 "LED_12-23C": ("LED RGB 12-23C, 4 pads, SMD", "LED RGB 12-23C"), "LED_12-23C_KOLMO": ("LED RGB 12-23C, mounted perpendicular to the board, SMD", "LED RGB 12-23C"),
 "LED_Inolux_PLCC4_3.6x3.1mm": ("LED PLCC-4, 3.6x3.1mm, Inolux", "LED PLCC-4"),
 "LED_Kingbright_APTB1612_1.6x1.25mm": ("Dual LED SMD, 1.6x1.25mm, Kingbright APTB1612", "LED Kingbright APTB1612"),
 "LED_PLCC_2835RGB-0.2W": ("LED RGB PLCC 2835, 0.2W, 6 pads", "LED RGB 2835"),
 "LED_QC-LED_dual_2835_0.5mm_clearance_Dual_FlexPCB": ("LED PLCC 2835 dual colour, QC-LED, 4 pads, 0.5mm clearance, Dual_FlexPCB variant", "LED dual colour 2835"),
 "LED_RGB_0805": ("LED RGB SMD 0805, 4 pads", "LED RGB 0805"), "LED_RGB_1204": ("LED RGB SMD 1204, right angle, 4 pads", "LED RGB 1204 right angle"),
 "LED_WP934CB": ("LED 3mm THT in right angle holder, 2 pins, Kingbright WP934CB", "LED 3mm holder WP934CB"),
 "LVG12D2_3x3mm_P0.5x1.0mm": ("LGA, 12 Pin, 3x3mm, pitch 0.5x1.0mm, LVG12D2", "LGA NoLead"),
 "L_11.2x10_H4.0": ("Choke, SMD, 11.2x10mm, 4.0mm height", None),
 
 "L_CM_WE-CMB-XL": ("Common mode choke, Wuerth WE-CMB, size XL, THT", "Common mode choke Wuerth WE-CMB"),
 "MMCX_Vertical": ("MMCX coaxial jack, vertical, THT", "MMCX coaxial connector jack vertical"), "MMCX_Vertical_plug": ("MMCX coaxial plug, vertical, THT", "MMCX coaxial connector plug vertical"),
 "Molex_Mini-Fit_Jr_5569-1x03_P4.20mm_Horizontal": ("Molex Mini-Fit Jr. power connector, 5569, 1x03, 4.20mm pitch, horizontal", "connector Molex Mini-Fit_Jr horizontal"),
 "NetTie-2_SMD_Pad0.3mm": ("Net tie, 2 pin, 0.3mm square SMD pads", None), "NetTie-2_SMD_Pad0.4mm": ("Net tie, 2 pin, 0.4mm square SMD pads", None), "NetTie-2_SMD_Pad0.6mm": ("Net tie, 2 pin, 0.6mm square SMD pads", None),
 "PDFN-8-1EP_6x5mm": ("PDFN, 8 leads, 6x5mm, exposed drain pad, 1.27mm pitch, power MOSFET", "PDFN power MOSFET"),
 "PDFN-8-EP_4x3.6mm_P1.27mm": None,
 "PIN_VEMD4210FX02": ("PIN photodiode SMD, 0805 size, Vishay VEMD4210FX02", "photodiode PIN VEMD4210FX02"),
 "PROP_ROZSPOJ_0603": ("Jumper, normally open, 0603 size", "jumper open 0603"), "PROP_SPOJ_0603": ("Jumper, normally closed, 0603 size", "jumper closed 0603"),
 "PinHeader_1x01_Castellated": ("Castellated pin, 1x01", "castellated pin 1x01"),
 "PinHeader_2x03_P2.54mm_Vertical_Shrouded": ("Through hole straight pin header, 2x03, 2.54mm pitch, double rows, shrouded", "Through hole pin header THT 2x03 2.54mm double row shrouded"),
 "R_1207_3218Metric_FlexPCB": ("SMD 1207 (3218 Metric), 2 terminals, FlexPCB variant", "1207"),
 "R_Axial_Power_L25.0mm_W9.0mm_P32.5mm": ("Resistor, Axial_Power series, Box, pin pitch=32.5mm, length*width*height=25*9*9mm^3", "Resistor Axial_Power series Box pin pitch 32.5mm"),
 "R_shunt_1206_3216Metric": ("SMD 1206 (3216 Metric), 2 terminals, for shunt resistors and PTC fuses", "resistor shunt PTC 1206"),
 "RJ45_RJ45S08P-A004": ("RJ45 8P8C jack, vertical, plastic, THT, RJ45S08P-A004", "RJ45 ethernet 8p8c vertical"),
 "RV_Disc_D16.5mm_W6.7mm_P10mm": ("Varistor, diameter 16.5mm, width 6.7mm, pitch 10mm", None), "RV_Disc_D16.5mm_W6.7mm_P7.5mm": ("Varistor, diameter 16.5mm, width 6.7mm, pitch 7.5mm", None),
 "Raspberry-Pi-4-Compute-Module_dummy": ("Raspberry Pi 4 Compute Module, module outline with pads (dummy)", None),
 "Raspberry-Pi-5-Compute-Module_carrier_part": ("Raspberry Pi 5 Compute Module, carrier board connectors", "Raspberry Pi 5 Compute Module"),
 "Relay_2P2T_10x6mm_TE_IMxxTS": ("Signal Relay, 10x6mm, 2 Form C, THT, TE IM series IMxxTS", "TE IM-Series Relay DPDT Form C THT"),
 "Relay_SPDT_TE-RT1-FormC_RM3.5mm": ("Relay SPDT TE RT1, RM3.5mm, Form C, THT", "Relay SPDT TE RT1 RM3.5mm Form C"),
 "SMB_Plug_Vertical": ("SMB coaxial plug, vertical, THT", "SMB plug vertical"),
 "SMDIP-10_W5.8mm": ("10-lead SMD DIP package, row spacing 5.8mm, 1.27mm pitch", "SMD DIP DIL SMDIP 1.27mm"), "SMDIP-8_W5.8mm": ("8-lead SMD DIP package, row spacing 5.8mm, 1.27mm pitch", "SMD DIP DIL SMDIP 1.27mm"),
 "DIP-8_W8.89mm": ("8-lead through-hole DIP package, row spacing 8.89mm (350 mils)", "THT DIP DIL PDIP 2.54mm 8.89mm 350mil"),
 "SON-8_2.0x1.2mm": ("SON, 8 Pin, 2.0x1.2mm, RTC module", "SON RTC"), "SON763_1.6x1.6mm_P0.5mm": ("SON, 6 Pin, 1.6x1.6mm, 0.5mm pitch", "SON NoLead"),
 "SOP-4_KP3501_3.8x4.1mm_P2.54mm": ("SOP, 4 Pin, 3.8x4.1mm, 2.54mm pitch, KP3501", None),
 "SOP-7_3.9x4.9mm_P1.27mm": ("SOP, 7 Pin, 3.9x4.9mm, 1.27mm pitch", "SOP SO"),
 "SOP-7EP_3.9x4.9mm_EP2.2x3.2mm_P1.27mm": ("SOP, 7 Pin, 3.9x4.9mm, 1.27mm pitch, exposed pad 2.2x3.2mm", "SOP SO"),
 "SOP-7EP_3.9x4.9mm_narrow_EP2.2x3.2mm_P1.27mm": ("SOP, 7 Pin, 3.9x4.9mm, 1.27mm pitch, exposed pad 2.2x3.2mm, narrow variant", "SOP SO"),
 "SSOP-8_2.95x2.8mm_P0.65mm": ("SSOP, 8 Pin, 2.95x2.8mm, 0.65mm pitch", None),
 "SW_SPST_PTS645_THT": ("C&K Components SPST THT PTS645 Series 6mm Tact Switch", None),
 "TCO_L11.9mm_D4.5mm_P15.24mm_Horizontal": ("Thermal cutoff, axial, horizontal, pin pitch=15.24mm, length*diameter=11.9*4.5mm^2", "Thermal cutoff fuse axial"),
 "TCO_L11.9mm_D4.5mm_P20.32mm_Horizontal": ("Thermal cutoff, axial, horizontal, pin pitch=20.32mm, length*diameter=11.9*4.5mm^2", "Thermal cutoff fuse axial"),
 "TO-5-MARK10": ("TO-5, 10 pins, MARK10", "TO-5 10 pins"), "TO-5-S4349": ("TO-5, 10 pins, photodiode S4349", "TO-5 photodiode S4349"),
 "TP_koralek_0.8mm": ("Test point bead, hole diameter 0.8mm", "test point bead"), "TP_koralek_1.6mm": ("Test point bead, hole diameter 1.6mm", "test point bead"),
 "TS53YL_Vertical": None, "USB_Mini-B_Shouhan_MINI5PTP_Horizontal": ("USB Mini-B 5-pin connector, horizontal, Shouhan MINI5PTP", None),
 "Texas_RGY_R-PVQFN-N16_EP2.05x2.55mm": ("Texas RGY R-PVQFN-N16, 16 Pin, exposed pad 2.05x2.55mm", None),
 "Texas_DSBGA-9_1.498x1.361mm_Layout3x3_P0.4mm": ("Texas Instruments, DSBGA, 1.498x1.361mm, 9 bump 3x3 array, 0.4mm pitch", None),
 "U.FL_Hirose_U.FL-R-SMT-1_Antenna_inline": ("Hirose U.FL coaxial connector, inline with antenna trace https://www.hirose.com/product/en/products/U.FL/U.FL-R-SMT-1%2810%29/", None),
 "OSHW-Logo2_7.3x6mm_MaskBottom": None, "QFN-32-CC2640": ("QFN, 32 Pin, 0.5mm pitch, exposed pad, thermal vias, variant for CC2640", None),
 "QFN-16-1EP_3x3mm_P0.5mm_2xEP": ("QFN, 16 Pin, 3x3mm, 0.5mm pitch, split exposed pad", None), "QFN-24-1EP_4x4mm_P0.5mm_2xEP": ("QFN, 24 Pin, 4x4mm, 0.5mm pitch, two exposed pads", None),
 "Header_2x10_P1.27mm_20021121-00020T4LF": ("Surface-mounted pin header, 2x10, 1.27mm pitch, double rows, 20021121-00020T4LF", None),
}
ASK = {}   # footprint: důvod, proč popis nejde určit
SUF = [("_Dual_FlexPCB", "Dual_FlexPCB variant"), ("_FlexPCB_round", "FlexPCB variant with rounded pads"), ("_FlexPCB", "FlexPCB variant"), ("_R2RPCB", "R2RPCB variant"), ("_Sharp_corners", "sharp pad corners"),
 ("_No_Window_pane", "paste without window pane"), ("_No_window_pane", "paste without window pane"), ("_big_thermal_vias", "large thermal vias"), ("_bigvias", "large thermal vias"), ("_ThermalVias", "thermal vias"), ("_Thermal_vias", "thermal vias"), ("_ThermalVia", "thermal via"), ("_Vias", "thermal vias"), ("_Shrouded", "shrouded"), ("_bigger_pads", "enlarged pads")]
def suffix(f):
    o = [m.group(1) + "mm clearance" for m in [re.search(r'_([\d.]+)mm_clearance', f)] if m]
    m = re.search(r'_H([\d.]+)mm', f) if f.startswith(("PinSocket", "L_1210")) else None
    if m: o.append("height %smm" % m[1])
    m = re.search(r'_POST([\d.]+)mm', f)
    if m: o.append("post %smm" % m[1])
    m = re.search(r'_(\d+\.\d+)mm$', f) if f.startswith("PinSocket") else None
    if m: o.append("height %smm" % m[1])
    rest = f
    for s, t in SUF:
        if s in rest: o.append(t); rest = rest.replace(s, "")
    return o
KIND = [(r'logo|LOGO|QR_|Medaile|Scissors|kruu_logo|hullo_border', "Graphic"), (r'mouse-bite', "Mouse bite panel tab"), (r'HOLE|Mounting|Dual_RF_hole', "Hole"), (r'TestPoint|TP_', "Test point"), (r'Antenna|ANTENNA|ANT_|NFC', "Antenna"),
 (r'SVORK|ROZP', "Terminal block"), (r'SO_DIMM', "Connector"), (r'MIKROSPINAC|TL_', "Push button switch"), (r'SW_', "Switch"), (r'jumper|Jumper|SolderJumper', "Jumper"), (r'LED', "LED"), (r'HS_|.*heatsink', "Heatsink"), (r'CELYT|CP_|C_|SUPERCAP', "Capacitor"), (r'L_|IND_|SDR|DJNR|DE1205', "Inductor"),
 (r'TR_|TRANS', "Transformer"), (r'RELE|Relay', "Relay"), (r'R_|R0207|NTC|PTC|SHUNT', "Resistor"), (r'D_', "Diode"), (r'Bridge|BRIDGE|GBI', "Bridge rectifier"), (r'FUSE|fuse|TCO', "Fuse"), (r'BAT|Battery|2x18650|9V|CH25', "Battery holder"), (r'Microphone', "Microphone"), (r'PCB_', "PCB drawing element"), (r'TOUCH|Touch', "Touch electrode"),
 (r'(?:TI_|Texas_|PG-|STM_)?(?:HSOG|DFN|DSBGA|BGA|LGA|WSON|SON|QFN|UQFN|VQFN|WQFN|UFQFPN|VFQFPN|TDFN|VSON|VFDFPN|VDFN|X2SON|TSSOP|SOT|SOIC|SO|ESSOP|SOP|SSOP|MSOP|TO|DHVQFN|XQFN|WLCSP|TQFP|LQFP|QFP|TDSON|D2PAK|PowerPAK|TPBGA|SOD)[-_\d]', "Package")]
LK = {"!konektory": "Connector", "!konektory_JLCPCB": "Connector", "!krystaly": "Crystal", "!krystaly_JLCPCB": "Crystal", "!kondenzatory": "Capacitor", "!kondenzatory_THT": "Capacitor", "!kondenzatory_JLCPCB": "Capacitor", "!tlumivky": "Inductive component", "!pojistky": "Fuse", "!potenciometry": "Potentiometer", "!diody": "Diode", "!tranzistory": "Transistor"}
WORDS = [(r'^Prepinac_', "switch "), (r'_?LEZATY', " horizontal"), (r'_?LEZATE', " horizontal"), (r'KOLMO', "perpendicular"), (r'MIKROSPINAC_?', ""), (r'^SVORK_?', ""), (r'^ROZP_?', ""), (r'^RELE_?', ""), (r'^CELYT_?', "electrolytic "), (r'kulaty', "round"), (r'hranaty', "square"), (r'ploska', "pad"), (r'VNIZKA', "low profile"), (r'velky', "large"), (r'MODUL\b', "module"), (r'Medaile', "Medal"), (r'_stare_', " old "), (r'^logo_|^L_|^C_|^R_|^D_|^IND_|^HS_|^LED_', "")]
def fmt(x): return ("%.3f" % x).rstrip("0").rstrip(".")
def make_descr(r, U):
    g = geom(r); s = U.get(r["f"], []); f = r["f"]
    kind = next((k for p, k in KIND if re.match(p, f)), None) or next((LK[l] for l, _, _ in s if l in LK), None)
    name = f
    for a, b in WORDS: name = re.sub(a, b, name)
    name = re.sub(r"_+", " ", name).strip(); ask = ""
    same = {"Connector": r"conn\b", "Hole": r"hole|mounting|dual rf hole", "Test point": r"testpoint", "Battery holder": r"battery|bat\b", "Bridge rectifier": r"bridge", "Resistor": r"ntc|ptc|r\d", "Push button switch": r"tl\b"}
    if kind and re.match(same.get(kind, "") or re.escape(kind), name, re.I): kind = None
    parts = [(kind + " " if kind else "") + name]
    # popis symbolu jen u jednoúčelových dílů a jen když je jediný
    if len(s) == 1 and s[0][0].split("_")[0] in ("!konektory", "!ostatni", "!mounting", "!krabicky") and len(s[0][2]) > 5 and '"' not in s[0][2] and kind != "Graphic":
        d = re.sub(r'^(OBSOLETE|NRND)[,: ]*', "", s[0][2]).replace("USB USB.20", "USB 2.0").strip(" ,.")
        parts.append(d)
        m = re.search(r'(\d+) ?POS', d)
        if m and g["n"] and not 0 <= g["n"] - int(m[1]) <= 12: ask = "počet pinů v popisu symbolu nesedí s ploškami"
        for v in re.findall(r'(\d+[.,]\d+|\d+) ?mm', d.lower()):
            v = float(v.replace(",", "."))
            if g["pitch"] and 0 < abs(v - g["pitch"]) <= .06 * g["pitch"] and abs(v - g["pitch"]) > .021: ask = "rozteč v popisu symbolu %s, skutečná %s" % (fmt(v), fmt(g["pitch"]))
    t = []
    if g["n"]:
        t.append(("%d pad%s" % (g["n"], "s" if g["n"] > 1 else "") if g["phys"] == g["n"] else "%d pins" % g["n"] if g["n"] > 1 else "1 pin") + (", SMD" if g["smd"] and not g["tht"] else ", THT" if g["tht"] and not g["smd"] else ", SMD and THT"))
        if g["n"] > 2 and g["pitch"]: t.append("pitch %smm" % fmt(g["pitch"]))
        elif g["n"] == 2 and g["pitch"] and g["tht"] and not g["smd"]: t.append("pin spacing %smm" % fmt(g["pitch"]))
    elif g["drill"]: t.append("hole %smm" % fmt(g["drill"]))
    elif not r["pads"]: t.append("no pads")
    return ", ".join(parts + t).replace("\\", ""), ask
# D: díly, kde typ nerozhodne geometrie
# Tag_Connect a TestPoint_D1.6 jsou bez typu záměrně (Petr, 27. 12. 2026)
SKIP_D = re.compile(r'Tag_Connect|TestPoint_D1\.6|NFC|ANTENNA|Antenna|TOUCH|Touch|Fiducial|PCB_|S1G|QI_|HOLE|Mounting|Uni_|LLC_|PFC_|Rect_heat|NetTie|SolderWire|Bananek|Pin_1x01|BLUES')
ASK_D = re.compile(r'TestPoint|PROP_|Tag_Connect|SOLDER_CABLE|JLCPCB_SMTSO|SPACER|THR|SMTSO|CRM5|R0207|KEYSTONE_7772|PG-HSOG|hexapath|mikroBUS|JACK_|ILI9341|LED_0805_BACK')
def rows():
    L = load(); U = symbols(); S = stock(); by = collections.defaultdict(set); out = []
    for n, (d, _) in S.items(): by[d].add(n)
    cnt = collections.Counter(r["descr"] for r in L if r["descr"])
    def add(b, r, p, new, why, ok="jisté"):
        old = {"descr": r["descr"], "tags": r["tags"], "name": r["n"], "value": r["val"], "reference": r["ref"], "attr": r["attr"]}[p]
        if new is None or new == (old or ""): return
        out.append([b, ok, r["f"], p, old or "", new, why])
    for r in L:
        f = r["f"]; g = geom(r)
        if f in ASK: out.append(["A", "OVĚŘIT", f, "descr", r["descr"] or "", "", ASK[f]])
        elif FIX.get(f):
            add("A", r, "descr", FIX[f][0], "popis převzatý nebo chybný"); add("A", r, "tags", FIX[f][1], "štítky převzaté nebo chybné")
        elif f.startswith("MountingHole_") and r["descr"]:
            m = re.match(r'MountingHole_([\d.]+)mm(?:_(M[\d.]+))?', f); assert abs(float(m[1]) - g["drill"]) < .001, f
            d = "Mounting Hole %smm" % m[1] + ("" if g["n"] else ", no annular") + (", " + m[2] if m[2] else "")
            if m[1] + "mm" not in r["descr"]: add("A", r, "descr", d, "průměr podle skutečného otvoru"); add("A", r, "tags", d.replace(",", "").lower(), "průměr podle skutečného otvoru")
        elif r["descr"] and f not in S and (r["descr"] in by or cnt[r["descr"]] > 1):
            o = [x for x in suffix(f) if x.lower() not in r["descr"].lower()]
            if o: add("A", r, "descr", r["descr"].rstrip(" ,") + ", " + ", ".join(o), "doplněno, čím se varianta liší")
        if not r["descr"]:
            d, ask = make_descr(r, U); add("C", r, "descr", d, ask or "chybí popis", "OVĚŘIT" if ask else "jisté")
        if r["n"] != f: add("B", r, "name", f, "název uvnitř podle souboru")
        if r["val"] != f: add("B", r, "value", f, "Value podle souboru")
        if r["ref"] not in ("REF**", "G***") and not f.startswith("mouse-bite"): add("B", r, "reference", "REF**", "standardní reference")
        a = (r["attr"] or "").split(); typ = "smd" if g["smd"] and not g["tht"] else "through_hole" if g["tht"] and not g["smd"] else ""
        if typ and typ not in a and not {"virtual", "exclude_from_pos_files", "exclude_from_bom", "board_only"} & set(a) and not SKIP_D.search(f):
            new = " ".join([typ] + [x for x in a if x not in ("smd", "through_hole")])
            add("D", r, "attr", new, "SMD %d, THT %d plošek" % (g["smd"], g["tht"]), "OVĚŘIT" if ASK_D.search(f) else "jisté")
    out.sort(key=lambda x: (x[0], x[1] != "OVĚŘIT", x[6].startswith("SMD"), x[2].lower())); return out
if __name__ == "__main__":
    o = rows()
    with open(os.path.join(HERE, "FOOTPRINTY_NAVRH.csv"), "w", encoding="utf-8-sig", newline="") as h:
        csv.writer(h, delimiter=";").writerows([["davka", "jistota", "footprint", "pole", "dnes", "navrh", "duvod"]] + o)
    print("řádků", len(o), dict(sorted(collections.Counter((x[0], x[1]) for x in o).items())), "footprintů", len({x[2] for x in o}))
