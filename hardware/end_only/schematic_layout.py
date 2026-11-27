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
VERTICAL = {
    "C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9",
    "C13", "C14", "C15", "C16", "C17", "C18", "C19",
    "D1", "D2", "D4", "D5", "R4", "R7", "R8", "R9", "R10",
}
CRYSTAL_PINS = {
    "1": (-5.08, 0, 0, 3.175), "3": (5.08, 0, 180, 3.175),
    "2": (-2.54, -6.35, 90, 3.56), "4": (2.54, -6.35, 90, 3.56),
}
CONNECTOR_FUNCTIONS = {
    "J1": "ESP32 host", "J2": "ESP32 host",
    "J3": "T1S bus", "J4": "T1S in", "J5": "T1S through", "J6": "DC out",
    "J8": "Buck module socket", "J10": "J3 link / test", "J11": "J4 test",
    "J12": "J5 link / test", "J13": "J6 test", "J15": "DC output select",
    "J16": "Host 3.3 V access",
}
# The procurement identifiers below come from the joined board's hardware notes.
PART_NUMBERS = {
    "C10": "C1608X7S2A104M080AE", "C11": "C1608X7S2A104M080AE",
    "C12": "GRM188R72A104MA35D",
    "D1": "EZAEG3W11AV", "D2": "EZAEG3W11AV", "D3": "CDBHM160L-HF",
    "D4": "SMAJ28A", "D5": "SMAJ28A", "FB1": "742792641",
    **dict.fromkeys(("J3", "J4", "J5", "J6"), "1984617"),
    "L1": "ACT1210D-131-2P-TL00",
    "L2": "LPS4018-473MRC", "L3": "LPS4018-473MRC",
    **dict.fromkeys(("R1", "R2", "R3"), "RC0603FR-0710KL"),
    "R4": "RC0603FR-0712K4L", "R5": "RC1206FR-07100RL",
    "U1": "LAN8651B1-E/LMX", "U2": "TPS26624DRCR", "Y1": "ABM8G-25.000MHZ-D4Y-T",
}

ANCHORS = {ref: g(x, y) for ref, (x, y) in {
    "J1": (49, 49), "J2": (49, 72), "J16": (49, 92),
    "R1": (53, 113), "R2": (53, 124), "R3": (53, 135),
    "U1": (110, 63), "C10": (153, 45), "C11": (153, 57),
    "L1": (181, 51), "J3": (232, 51), "J10": (231, 102),
    "D1": (211, 69), "D2": (193, 82),
    "C12": (169, 105), "R5": (193, 105),
    "Y1": (146, 173), "C1": (121, 182), "C2": (182, 182),
    "R4": (175, 85), "C3": (151, 90),
    "C4": (85, 223), "FB1": (132, 213), "C7": (172, 223),
    "C5": (77, 141), "C6": (97, 141), "C15": (119, 141), "C16": (139, 141),
    "C8": (161, 141), "C9": (181, 141), "C17": (203, 141), "C18": (223, 141),
    "J4": (293, 44), "J5": (348, 44), "J11": (293, 65), "J12": (348, 65),
    "L2": (300, 89), "L3": (300, 99), "D3": (323, 94),
    "D4": (354, 112), "C13": (338, 112), "U2": (390, 94),
    "D5": (421, 112), "C14": (440, 112),
    "R7": (369, 96), "R8": (369, 109), "R9": (369, 123),
    "R10": (403, 115), "C19": (415, 128),
    "J8": (306, 205), "J15": (370, 205), "J6": (432, 201), "J13": (432, 225),
}.items()}

SECTIONS = [
    ("HOST INTERFACE", 18, 33, 68, 147),
    ("LAN8651B MAC-PHY", 76, 33, 139, 117),
    ("10BASE-T1S LINE INTERFACE", 143, 33, 246, 117),
    ("LAN8651B LOCAL BYPASS", 76, 122, 246, 159),
    ("25 MHz CRYSTAL AND LOAD CAPACITORS", 18, 164, 246, 196),
    ("3.3 V SUPPLY FILTER", 18, 201, 246, 243),
    ("BUS TRUNK AND BENCH HEADERS", 263, 33, 447, 77),
    ("POWER EXTRACTION AND PROTECTION", 263, 82, 453, 136),
    ("DC OUTPUT SELECTION", 263, 180, 447, 243),
]

NOTES = [
    ("W5500 Lite socket", 22, 38),
    ("R5 fitted at a segment end only", 148, 114),
    ("J10 parallels J3", 211, 112),
    ("VDDP pin 7", 77, 131), ("VDDP pin 17", 119, 131),
    ("VDDAU pin 25", 161, 131), ("VDDA pin 29", 203, 131),
    ("Removable twisted pair: J12.1 to J10.1, J12.2 to J10.2", 268, 73),
    ("J15 shunt 1-2: protected raw DC. 2-3: buck output.", 268, 236),
    ("PWR_OUT_N is the floating addon return.", 268, 240),
]


def connect(pins, path, link, label, junction):
    def label_branch(net, tap, end):
        path(tap, (tap[0], end[1]), end)
        junction(*tap)
        label(net, *end, 180 if end[0] < tap[0] else 0)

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

    for port, y, dx, diode in [("1", 45, 211, "D1"), ("2", 57, 193, "D2")]:
        dot = g(dx, y)
        target_y = pins["J3", port][1][1]
        x = g(221 if port == "1" else 224, 0)[0]
        path(("L1", port), dot, (x, dot[1]), (x, target_y), ("J3", port))
        path(dot, (diode, "1"))
        end = g(dx, 76 if port == "1" else 91)
        path((diode, "2"), end)
        label("GND", *end, 0)
        label_branch(pins["J3", port][0], dot, g(dx + 4, y - 5))
    link(("C12", "2"), ("R5", "1"), name=False)
    label(pins["R5", "1"][0], *g(181, 105), 0)
    for pin, ref, x, y, net in [("26", "R4", 175, 76, "RBIAS"),
                               ("21", "C3", 151, 80, "CCOMP")]:
        tap = g(141, y)
        path(("U1", pin), tap, g(x, y), (ref, "1"))
        label_branch(net, tap, g(145, y - 3 if ref == "R4" else y + 4))
        end = g(x, 94 if ref == "R4" else 101)
        path((ref, "2"), end)
        label("GND", *end, 0)

    for pin, ref, x, far_x in [("1", "C1", 121, 108), ("3", "C2", 182, 193)]:
        tap = g(x, 173)
        end = g(far_x, 173)
        path(("Y1", pin), tap, end)
        path(tap, (ref, "1"))
        junction(*tap)
        net = pins["Y1", pin][0]
        label(net, *end, 180 if pin == "1" else 0)
        path((ref, "2"), g(x, 191))
        label("GND", *g(x, 191), 0)
    path(("Y1", "2"), g(144, 188), g(148, 188), ("Y1", "4"))
    label("GND", *g(144, 188), 0)

    for ref, pin, x, symbol_x in [("C4", "1", 85, 75), ("C7", "2", 172, 185)]:
        dot, end = g(x, 213), g(symbol_x, 213)
        path((ref, "1"), dot, ("FB1", pin))
        path(end, dot)
        junction(*dot)
        label(pins[ref, "1"][0], *end, 0)
        end = g(x, 233)
        path((ref, "2"), end)
        label("GND", *end, 0)

    for (left, right), center in [(("C5", "C6"), 87), (("C15", "C16"), 129),
                                 (("C8", "C9"), 171), (("C17", "C18"), 213)]:
        for pin, row, symbol_row in [("1", 136, 134), ("2", 147, 150)]:
            dot = g(center, row)
            path((left, pin), g(center - 10, row), dot, g(center + 10, row), (right, pin))
            end = g(center, symbol_row)
            path(dot, end)
            junction(*dot)
            label(pins[left, pin][0], *end, 0)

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

    path(("D3", "P"), g(338, 89), g(354, 89), g(369, 89), ("U2", "1"))
    for ref, x in [("C13", 338), ("D4", 354)]:
        shunt(ref, x)
        junction(*g(x, 89))
    label("/RECT_P", *g(342, 89), 0)
    path(g(369, 89), ("R7", "1"))
    junction(*g(369, 89))
    for upper, lower, pin, tap_row, bend_x, label_x in [
        ("R7", "R8", "2", 102, 377, 373),
        ("R8", "R9", "3", 116, 380, 380),
    ]:
        tap = g(369, tap_row)
        chip_pin = "U2", pin
        path((upper, "2"), tap, (lower, "1"))
        bend = g(bend_x, tap_row)
        label_tap = g(label_x, tap_row)
        path(tap, label_tap, bend, (bend[0], pins[chip_pin][1][1]), chip_pin)
        junction(*tap)
        label_branch(pins[chip_pin][0], label_tap, g(label_x + 2, tap_row + 2))
    path(("R9", "2"), g(369, 131))
    label("PWR_OUT_N", *g(369, 131), 0)
    path(("U2", "10"), g(421, 89), g(440, 89), g(449, 89))
    for ref, x in [("D5", 421), ("C14", 440)]:
        shunt(ref, x)
        junction(*g(x, 89))
    label("PWR_OUT_P", *g(449, 89), 0)
    for pin, x in [("5", 386), ("6", 390), ("11", 394)]:
        path(("U2", pin), g(x, 108))
    path(g(386, 108), g(390, 108), g(394, 108))
    path(g(390, 108), g(390, 111))
    junction(*g(390, 108))
    label("PWR_OUT_N", *g(390, 111), 0)
    for pin, ref, x, end_y in [("7", "R10", 403, 123), ("8", "C19", 415, 136)]:
        key = "U2", pin
        corner = g(x, 0)[0], pins[key][1][1]
        tap = g(x, 107 if pin == "7" else 102)
        path(key, corner, tap, (ref, "1"))
        end_label = g(407, 107) if pin == "7" else g(413, 102)
        label_branch(pins[key][0], tap, end_label)
        end = g(x, end_y)
        path((ref, "2"), end)
        label("PWR_OUT_N", *end, 0)

    # Keep the output terminal and its bench header visibly in parallel.
    for ref, rail_positions in [("J8", (291, 297, 278)), ("J15", (354, 340, 326))]:
        for index, x in enumerate(rail_positions, 1):
            pin_stub(ref, str(index), x)
    rail([("J6", "1"), ("J13", "1")], 409, 180)
    rail([("J6", "2"), ("J13", "2")], 420, 180)
