"""Drawing coordinates and connections for the joined module schematic."""

GRID = 1.27


def g(x, y):
    return round(x * GRID, 4), round(y * GRID, 4)


# Symbol coordinates use positive Y toward the bottom of the sheet.
PHY_PINS = {
    str(pin): g(-26, dy)
    for pin, dy in [(13, -20), (12, -17), (11, -14), (10, -11),
                    (8, -8), (9, -5), (4, 0), (7, 3), (17, 6),
                    (25, 10), (29, 13), (1, 18), (24, 20), (6, 22), (15, 24)]
}
PHY_PINS.update({str(pin): g(26, dy) for pin, dy in [
    (30, -18), (31, -6), (27, 3), (28, 7), (26, 13), (21, 17)]})
PHY_GROUND = (2, 3, 5, 14, 16, 18, 19, 20, 22, 23, 32, 33)
PHY_PINS.update({str(pin): g(-22 + 4 * i, 30) for i, pin in enumerate(PHY_GROUND)})
VERTICAL = {"C13", "C14", "D4", "D5"}
CONNECTOR_FUNCTIONS = {
    "J1": "ESP32 host", "J2": "ESP32 host",
    "J3": "T1S bus", "J4": "T1S in", "J5": "T1S through", "J6": "DC out",
    "J8": "Buck module socket", "J10": "J3 link / test", "J11": "J4 test",
    "J12": "J5 link / test", "J13": "J6 test", "J15": "DC output select",
    "J16": "Host 3.3 V access",
}
PART_NUMBERS = {"FB1": "742792641", **{ref: "1984617" for ref in ("J3", "J4", "J5", "J6")}}

ANCHORS = {ref: g(x, y) for ref, (x, y) in {
    "J1": (49, 49), "J2": (49, 72), "J16": (49, 92),
    "R1": (53, 113), "R2": (53, 124), "R3": (53, 135),
    "U1": (110, 63), "C10": (153, 45), "C11": (153, 57),
    "L1": (181, 51), "J3": (232, 51), "J10": (231, 102),
    "D1": (211, 71), "D2": (211, 82),
    "C12": (169, 105), "R5": (193, 105),
    "Y1": (102, 139), "C1": (80, 150), "C2": (124, 135),
    "R4": (169, 139), "C3": (210, 139),
    "C4": (85, 181), "FB1": (132, 181), "C7": (172, 181),
    "C5": (45, 218), "C6": (45, 230), "C15": (96, 218), "C16": (96, 230),
    "C8": (147, 218), "C9": (147, 230), "C17": (198, 218), "C18": (198, 230),
    "J4": (293, 44), "J5": (348, 44), "J11": (293, 65), "J12": (348, 65),
    "L2": (300, 89), "L3": (300, 99), "D3": (323, 94),
    "D4": (361, 112), "C13": (343, 112), "U2": (390, 94),
    "D5": (421, 112), "C14": (440, 112),
    "R7": (309, 153), "R8": (335, 153), "R9": (361, 153),
    "R10": (399, 153), "C19": (427, 164),
    "J8": (306, 205), "J15": (370, 205), "J6": (432, 201), "J13": (432, 225),
}.items()}

SECTIONS = [
    ("HOST INTERFACE", 18, 33, 68, 147),
    ("LAN8651B MAC-PHY", 76, 33, 139, 117),
    ("10BASE-T1S LINE INTERFACE", 143, 33, 246, 117),
    ("25 MHz REFERENCE, RBIAS AND CCOMP", 76, 123, 246, 159),
    ("3.3 V SUPPLY AND LOCAL BYPASS", 18, 165, 246, 243),
    ("BUS TRUNK AND BENCH HEADERS", 263, 33, 447, 77),
    ("POWER EXTRACTION AND PROTECTION", 263, 82, 453, 136),
    ("EFUSE THRESHOLDS AND TIMING", 263, 141, 447, 172),
    ("DC OUTPUT SELECTION", 263, 180, 447, 243),
]

NOTES = [
    ("W5500 Lite socket", 22, 38),
    ("R5 fitted at a segment end only", 148, 114),
    ("J10 parallels J3", 211, 112),
    ("VDDP pin 7", 33, 211), ("VDDP pin 17", 82, 211),
    ("VDDAU pin 25", 131, 211), ("VDDA pin 29", 185, 211),
    ("Removable twisted pair: J12.1 to J10.1, J12.2 to J10.2", 268, 73),
    ("J15 shunt 1-2: protected raw DC. 2-3: buck output.", 268, 236),
    ("PWR_OUT_N is the floating addon return.", 268, 240),
]


def connect(pins, path, link, label, junction):
    def pin_stub(ref, pin, x):
        key = ref, pin
        endpoint = (g(x, 0)[0], pins[key][1][1])
        path(key, endpoint)
        label(pins[key][0], *endpoint, 180)

    def rail(members, x, side):
        rows = sorted((pins[pin][1][1], pin) for pin in members)
        rail_x = g(x, 0)[0]
        for index, (y, pin) in enumerate(rows):
            path(pin, (rail_x, y))
            if 0 < index < len(rows) - 1:
                junction(rail_x, y)
        path(*[(rail_x, y) for y, _ in rows])
        label(pins[members[0]][0], rail_x, rows[0][0], side)

    rail([(ref, "1") for ref in ("R1", "R2", "R3")], 36, 180)
    rail([("J1", "1"), ("J1", "2")], 31, 180)
    rail([("J2", "2"), ("J2", "3")], 35, 180)
    pin_stub("J2", "1", 25)
    pin_stub("J16", "1", 33)
    pin_stub("J16", "2", 42)
    pin_stub("C4", "1", 73)
    pin_stub("FB1", "1", 119)
    rail([("U1", str(pin)) for pin in (4, 7, 17)], 77, 180)
    rail([("U1", str(pin)) for pin in (25, 29)], 77, 180)
    ground = [("U1", str(number)) for number in PHY_GROUND]
    dots = [(pins[pin][1][0], g(0, 103)[1]) for pin in ground]
    path(*dots)
    for index, (pin, dot) in enumerate(zip(ground, dots)):
        path(pin, dot)
        if 0 < index < len(dots) - 1:
            junction(*dot)
    path(dots[0], g(83, 103))
    junction(*dots[0])
    label("GND", *g(83, 103), 180)

    for u, cap, choke in [("30", "C10", "4"), ("31", "C11", "3")]:
        link(("U1", u), (cap, "1"), name=False)
        link((cap, "2"), ("L1", choke), name=False)
        # Retain the PCB's local net names on the explicit connections.
        label(pins["U1", u][0], *g(143, 45 if u == "30" else 57), 0)
        label(pins[cap, "2"][0], *g(165, 45 if u == "30" else 57), 0)

    for port, y, dx, diode in [("1", 45, 199, "D1"), ("2", 57, 194, "D2")]:
        dot = g(dx, y)
        target_y = pins["J3", port][1][1]
        x = g(221 if port == "1" else 224, 0)[0]
        path(("L1", port), dot, (x, dot[1]), (x, target_y), ("J3", port))
        diode_y = pins[diode, "1"][1][1]
        path(dot, (dot[0], diode_y), (diode, "1"))
        junction(*dot)
        label(pins["J3", port][0], *dot, 0)
    link(("C12", "2"), ("R5", "1"), name=False)
    label(pins["R5", "1"][0], *g(181, 105), 0)
    link(("Y1", "1"), ("C1", "1"), g(69, 0)[0], name=False)
    label("XTI", *g(69, 150), 180)
    link(("Y1", "3"), ("C2", "1"), g(113, 0)[0], name=False)
    label("XTO", *g(113, 135), 0)

    for refs, x in [(("C5", "C6"), 45), (("C15", "C16"), 96),
                    (("C8", "C9"), 147), (("C17", "C18"), 198)]:
        rail([(ref, "1") for ref in refs], x - 14, 180)
        rail([(ref, "2") for ref in refs], x + 15, 0)
    vdda_tap = g(152, 181)
    path(("FB1", "2"), vdda_tap, ("C7", "1"))
    path(vdda_tap, g(152, 177))
    junction(*vdda_tap)
    label("VDDA", *g(152, 177), 0)

    for terminal, header, x in [("J4", "J11", 270), ("J5", "J12", 326)]:
        rail([(terminal, "1"), (header, "1")], x, 180)
        rail([(terminal, "2"), (header, "2")], x + 11, 180)

    for ref, pin, y in [("L2", "B", 89), ("L3", "A", 99)]:
        link((ref, "2"), ("D3", pin), name=False)
        label(pins[ref, "2"][0], *g(311, y), 0)
    def shunt(ref, x):
        dot = g(x, 89)
        path(dot, (ref, "1"))
        end = g(x, 121)
        path((ref, "2"), end)
        label("PWR_OUT_N", *end, 0)

    path(("D3", "P"), g(343, 89), g(361, 89), ("U2", "1"))
    for ref, x in [("C13", 343), ("D4", 361)]:
        shunt(ref, x)
        junction(*g(x, 89))
    label("/RECT_P", *g(349, 89), 0)
    path(("U2", "10"), g(421, 89), g(440, 89), g(449, 89))
    for ref, x in [("D5", 421), ("C14", 440)]:
        shunt(ref, x)
        junction(*g(x, 89))
    label("PWR_OUT_P", *g(449, 89), 0)
    rail([("U2", "5"), ("U2", "6")], 373, 180)
    for a, b, x in [("R7", "R8", 322), ("R8", "R9", 348)]:
        link((a, "2"), (b, "1"), name=False)
        label(pins[a, "2"][0], *g(x, 153), 0)

    # Keep the output terminal and its bench header visibly in parallel.
    for ref, rail_positions in [("J8", (291, 297, 278)), ("J15", (354, 340, 326))]:
        for index, x in enumerate(rail_positions, 1):
            pin_stub(ref, str(index), x)
    rail([("J6", "1"), ("J13", "1")], 409, 180)
    rail([("J6", "2"), ("J13", "2")], 420, 180)
