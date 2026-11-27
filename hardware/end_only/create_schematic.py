"""Build a native KiCad schematic from either module's PCB pad/net assignments.

The board is generated directly with pcbnew, so this keeps the schematic's
references, footprints, values, and pin-to-net connections synchronized with
that source. Device pin metadata for the LAN8651B follows the Microchip table.
"""

from __future__ import annotations

import os
import re
import sys
import uuid

import pcbnew
import schematic_layout as layout


ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
BOARD_PATH = os.path.join(ROOT, "T1S_W5500_Lite.kicad_pcb")
SCH_PATH = os.path.join(ROOT, "T1S_W5500_Lite.kicad_sch")
LIB_PATH = os.path.join(ROOT, "T1S_Local.kicad_sym")
TABLE_PATH = os.path.join(ROOT, "sym-lib-table")
PROJECT = "T1S_W5500_Lite"
ROOT_UUID = str(uuid.uuid4())
if os.path.exists(SCH_PATH):
    with open(SCH_PATH, encoding="utf-8") as previous:
        previous_uuid = re.search(r'\(uuid\s+"?([0-9a-f-]{36})', previous.read(4096))
    if previous_uuid:
        ROOT_UUID = previous_uuid[1]


def uid() -> str:
    return str(uuid.uuid4())


def q(value: str) -> str:
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def font(size: float = 1.27) -> str:
    return f"(effects (font (size {size} {size})))"


def property_block(name: str, value: str, x: float, y: float, hidden: bool = False,
                   angle: int = 0, alignment: str = "") -> str:
    hide = " (hide yes)" if hidden else ""
    justify = f" (justify {alignment})" if alignment else ""
    return f'''(property {q(name)} {q(value)}
  (at {x:.4f} {y:.4f} {angle})
  (effects (font (size 1.27 1.27)){justify}{hide})
)'''


def pin_block(number: str, name: str, x: float, y: float, angle: int,
              electrical: str = "passive", length: float = 2.54,
              hide_name: bool = False) -> str:
    hidden = " (hide yes)" if hide_name else ""
    return f'''(pin {electrical} line
  (at {x:.4f} {y:.4f} {angle})
  (length {length:.4f})
  (name {q(name)} (effects (font (size 1.0 1.0)){hidden}))
  (number {q(number)} (effects (font (size 1.0 1.0))))
)'''


def symbol_definition(lib_id: str, ref: str, value: str,
                      graphic: str, pins: list[str], keywords: str = "") -> str:
    short = lib_id.split(":", 1)[1]
    description = value
    keywords_line = f'\n(property "ki_keywords" {q(keywords)} (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))' if keywords else ""
    return f'''(symbol {q(lib_id)}
  (pin_names (offset 0.762))
  (exclude_from_sim no)
  (in_bom yes)
  (on_board yes)
  {property_block("Reference", ref, 0, 0, True)}
  {property_block("Value", value, 0, 0, True)}
  {property_block("Footprint", "", 0, 0, True)}
  {property_block("Datasheet", "~", 0, 0, True)}
  {property_block("Description", description, 0, 0, True)}{keywords_line}
  (symbol {q(short + "_1_1")}
    {graphic}
    {"".join(pins)}
  )
  (embedded_fonts no)
)'''


BOX = '''(rectangle (start -2.54 -2.54) (end 2.54 2.54)
  (stroke (width 0) (type default)) (fill (type background)))'''


def connector_symbol(lib_id: str, ref: str, value: str, count: int,
                     names: tuple[str, ...] = (), top_down: bool = False,
                     spacing: float = 2.54) -> str:
    ys = [(i - (count - 1) / 2) * spacing for i in range(count)]
    if top_down:
        ys.reverse()
    top, bottom = min(ys) - 1.27, max(ys) + 1.27
    right = 4.0 if names else 1.27
    graphic = f'''(rectangle (start -1.27 {top:.4f}) (end {right} {bottom:.4f})
      (stroke (width 0) (type default)) (fill (type background)))'''
    pins = [pin_block(str(i + 1), names[i] if names else str(i + 1), -3.81, y, 0)
            for i, y in enumerate(ys)]
    return symbol_definition(lib_id, ref, value, graphic, pins, "connector")


def two_pin_symbol(lib_id: str, ref: str, value: str, style: str) -> str:
    if style == "resistor":
        graphic = '''(rectangle (start -1.27 -0.762) (end 1.27 0.762)
          (stroke (width 0) (type default)) (fill (type background)))'''
    elif style == "ferrite":
        graphic = '''(polyline (pts (xy -2.16 -1.68) (xy -0.31 -2.77)
          (xy 2.26 1.70) (xy 0.41 2.77) (xy -2.16 -1.68))
          (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy -1.27 0) (xy -1.19 0))
          (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy 1.27 0) (xy 1.29 0))
          (stroke (width 0.254) (type default)) (fill (type none)))'''
    elif style == "capacitor":
        graphic = '''(polyline (pts (xy -0.635 -1.27) (xy -0.635 1.27))
          (stroke (width 0.508) (type default)) (fill (type none)))
        (polyline (pts (xy 0.635 -1.27) (xy 0.635 1.27))
          (stroke (width 0.508) (type default)) (fill (type none)))'''
    elif style == "esd_symmetric":
        graphic = '''(polyline (pts (xy -1.27 1.27) (xy -1.27 -1.27)
          (xy 1.27 1.27) (xy 1.27 -1.27) (xy -1.27 1.27))
          (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy 0 1.27) (xy 0 -1.27))
          (stroke (width 0.254) (type default)) (fill (type none)))'''
    elif style == "inductor":
        graphic = '\n'.join(
            f"(arc (start {x} 0) (mid {x + 0.635} 0.635) (end {x + 1.27} 0) "
            "(stroke (width 0) (type default)) (fill (type none)))"
            for x in (-2.54, -1.27, 0, 1.27)
        )
    elif style == "tvs":
        graphic = '''(polyline (pts (xy 0.9 -1.27) (xy 0.9 1.27) (xy -0.9 0) (xy 0.9 -1.27))
          (stroke (width 0) (type default)) (fill (type background)))
        (polyline (pts (xy -1.55 1.27) (xy -0.9 1.27) (xy -0.9 -1.27) (xy -0.25 -1.27))
          (stroke (width 0.3) (type default)) (fill (type none)))'''
    else:
        graphic = BOX
    names = {"tvs": ("K", "A"), "inductor": ("~", "~"), "ferrite": ("~", "~")}.get(
        style, ("1", "2"))
    pins = [pin_block("1", names[0], -3.81, 0, 0), pin_block("2", names[1], 3.81, 0, 180)]
    return symbol_definition(lib_id, ref, value, graphic, pins, style)


def crystal_symbol(lib_id: str, ground_case: bool, functional: bool = False) -> str:
    if functional:
        graphic = """(rectangle (start -1.016 -1.905) (end 1.016 1.905)
          (stroke (width 0.254) (type default)) (fill (type none)))"""
        for x in (-1.905, 1.905):
            graphic += f"""(polyline (pts (xy {x} -2.16) (xy {x} 2.16))
              (stroke (width 0.254) (type default)) (fill (type none)))"""
        graphic += """(polyline (pts (xy -2.54 -2.79) (xy 2.54 -2.79))
          (stroke (width 0.254) (type default)) (fill (type none)))"""
        pins = [pin_block(number, "~", x, y, angle, length=length)
                for number, (x, y, angle, length) in layout.CRYSTAL_PINS.items()]
        return symbol_definition(lib_id, "Y", "Crystal", graphic, pins, "crystal")
    graphic = '''(rectangle (start -1.524 -3.81) (end 1.524 3.81)
      (stroke (width 0) (type default)) (fill (type background)))'''
    pins = [
        pin_block("1", "XTI", -5.08, -2.54, 0),
        pin_block("2", "GND" if ground_case else "NC", -5.08, 2.54, 0),
        pin_block("3", "XTO", 5.08, 2.54, 180),
        pin_block("4", "GND" if ground_case else "NC", 5.08, -2.54, 180),
    ]
    return symbol_definition(lib_id, "Y", "Crystal", graphic, pins, "crystal")


def cmc_symbol(lib_id: str, pins: dict[str, tuple[float, float]]) -> str:
    height = max(abs(y) for _, y in pins.values()) + 1.27
    graphic = f'''(rectangle (start -2.54 {-height:.4f}) (end 2.54 {height:.4f})
      (stroke (width 0) (type default)) (fill (type background)))'''
    for y in sorted({y for _, y in pins.values()}):
        graphic += "".join(
            f"(arc (start {x} {y}) (mid {x + 0.635} {y + 0.635}) (end {x + 1.27} {y}) "
            "(stroke (width 0) (type default)) (fill (type none)))"
            for x in (-2.54, -1.27, 0, 1.27)
        )
    terminals = [pin_block(number, "~", x, y, 0 if x < 0 else 180, hide_name=True)
                 for number, (x, y) in pins.items()]
    return symbol_definition(lib_id, "L", "Common-mode choke", graphic, terminals, "choke")


def lan8651_symbol(lib_id: str, check_ground: bool, functional: bool = False) -> str:
    pin_names = {
        1: "INH", 2: "VSS", 3: "VSS", 4: "TEST", 5: "VSS", 6: "DNC",
        7: "VDDP", 8: "RESET_N", 9: "IRQ_N", 10: "SDO", 11: "CS_N",
        12: "SCLK", 13: "SDI", 14: "DIOB1", 15: "DNC", 16: "DIOB0",
        17: "VDDP", 18: "DIOA0", 19: "DIOA1", 20: "DIOA2", 21: "CCOMP",
        22: "DIOA3", 23: "DIOA4", 24: "WAKE_OUT", 25: "VDDAU",
        26: "RBIAS", 27: "XTI", 28: "XTO", 29: "VDDA", 30: "TRXP",
        31: "TRXN", 32: "WAKE_IN", 33: "VSS_EP",
    }
    passive = {2, 3, 5, 14, 16, 18, 19, 20, 22, 23, 33}
    power_in = {4, 7, 17, 25, 29}
    if check_ground:
        power_in.update((2, 3, 5, 33))
    outputs = {1, 9, 10, 24}
    inputs = {8, 11, 12, 13, 27, 30, 31, 32, 26, 21}
    if functional:
        graphic = '''(rectangle (start -30.48 -35.56) (end 30.48 35.56)
          (stroke (width 0) (type default)) (fill (type background)))'''
        pins = []
        for number, (x, y) in layout.PHY_PINS.items():
            num = int(number)
            ptype = ("power_in" if num in power_in else "output" if num in outputs
                     else "input" if num in inputs else "passive")
            angle = 90 if num in layout.PHY_GROUND else 0 if x < 0 else 180
            pins.append(pin_block(number, pin_names[num], x, -y, angle, ptype))
        return symbol_definition(lib_id, "U", "LAN8651B1-E/LMX", graphic, pins,
                                 "10BASE-T1S MAC-PHY SPI")
    graphic = '''(rectangle (start -15.24 -20.32) (end 15.24 20.32)
      (stroke (width 0) (type default)) (fill (type background)))'''
    pins = []
    left_nums = list(range(1, 17))
    right_nums = list(range(17, 33))
    for i, num in enumerate(left_nums):
        y = (i - 7.5) * 2.54
        ptype = "power_in" if num in power_in else "output" if num in outputs else "input" if num in inputs else "passive"
        pins.append(pin_block(str(num), pin_names[num], -17.78, y, 0, ptype, hide_name=False))
    for i, num in enumerate(right_nums):
        y = (i - 7.5) * 2.54
        ptype = "power_in" if num in power_in else "output" if num in outputs else "input" if num in inputs else "passive"
        pins.append(pin_block(str(num), pin_names[num], 17.78, y, 180, ptype, hide_name=False))
    pins.append(pin_block("33", pin_names[33], 0, 22.86, 270,
                          "power_in" if check_ground else "passive"))
    return symbol_definition(lib_id, "U", "LAN8651B1-E/LMX", graphic, pins, "10BASE-T1S MAC-PHY SPI")


def pin_pos(anchor: tuple[float, float], local: tuple[float, float]) -> tuple[float, float]:
    return (anchor[0] + local[0], anchor[1] - local[1])


def label(name: str, x: float, y: float, angle: int) -> str:
    justify = "right" if angle == 180 else "left"
    if name.startswith("/"):
        return f'''(label {q(name[1:])} (at {x:.4f} {y:.4f} {180 - angle})
          (effects (font (size 1.0 1.0)) (justify {justify} bottom)) (uuid {q(uid())}))'''
    return f'''(global_label {q(name)} (shape passive) (at {x:.4f} {y:.4f} {180 - angle})
  (effects (font (size 1.0 1.0)) (justify {justify}))
  (uuid {q(uid())})
)'''


def nc(x: float, y: float) -> str:
    return f'''(no_connect (at {x:.4f} {y:.4f}) (uuid {q(uid())}))'''


def wire(start: tuple[float, float], end: tuple[float, float]) -> str:
    x1, y1 = start
    x2, y2 = end
    return f'''(wire (pts (xy {x1:.4f} {y1:.4f}) (xy {x2:.4f} {y2:.4f}))
      (stroke (width 0) (type default)) (uuid {q(uid())}))'''


def junction(x: float, y: float) -> str:
    return f'''(junction (at {x:.4f} {y:.4f}) (diameter 0) (color 0 0 0 0) (uuid {q(uid())}))'''


def symbol_uuid(ref: str) -> str:
    return str(uuid.uuid5(uuid.UUID(ROOT_UUID), ref))


def instance(lib_id: str, ref: str, value: str, footprint: str,
             anchor: tuple[float, float], pin_numbers: list[str],
             field_side: str = "above", dnp: bool = False,
             body_height: float | None = None, angle: int = 0,
             power_value_y: float | None = None, function: str = "", mpn: str = "") -> str:
    x, y = anchor
    body = {"U1": 20.32, "U2": 7.62, "L1": 8.89, "Y1": 3.81, "D3": 3.81,
            "L2": 2.54, "L3": 2.54, "FB1": 2.54}.get(ref, 0)
    if ref.startswith("J"):
        body = 1.27 * len(pin_numbers)
    if body_height is not None:
        body = body_height
    ref_y = y - body - 5.08 if field_side == "above" else y + body + 3.81
    val_y = y - body - 2.54 if field_side == "above" else y + body + 6.35
    if power_value_y is not None:
        val_y = y + power_value_y
    prop_x = x + (-4.45 if field_side == "left" else 4.45) if angle else x
    alignment = ("right" if field_side == "left" else "left") if angle else ""
    props = [
        property_block("Reference", ref, prop_x, y - 1.27 if angle else ref_y,
                       ref.startswith("#"), 90 if angle else 0, alignment),
        property_block("Value", value, prop_x, y + 1.27 if angle else val_y,
                       ref.startswith("#") and power_value_y is None,
                       90 if angle else 0, alignment),
        property_block("Footprint", footprint, x, y, True),
        property_block("Datasheet", "~", x, y, True),
        property_block("Description", "", x, y, True),
    ]
    if function:
        props.append(property_block("Function", function, x, y + body + 3.81))
    if mpn:
        props.append(property_block("MPN", mpn, x, y, True))
    pin_refs = "".join(f'(pin {q(n)} (uuid {q(uid())}))' for n in pin_numbers)
    return f'''(symbol
  (lib_id {q(lib_id)})
  (at {x:.4f} {y:.4f} {angle})
  (unit 1)
  (exclude_from_sim no)
  (in_bom yes)
  (on_board yes)
  (dnp {"yes" if dnp else "no"})
  (uuid {q(symbol_uuid(ref))})
  {"".join(props)}
  {pin_refs}
  (instances (project {q(PROJECT)} (path {q("/" + ROOT_UUID)} (reference {q(ref)}) (unit 1))))
)'''


def text_item(text: str, x: float, y: float, size: float = 1.5) -> str:
    return f'''(text {q(text)} (exclude_from_sim no)
  (at {x:.4f} {y:.4f} 0)
  (effects (font (size {size:.2f} {size:.2f})) (justify left bottom))
  (uuid {q(uid())})
)'''


def divider(start: tuple[float, float], end: tuple[float, float]) -> str:
    x1, y1 = start
    x2, y2 = end
    return f'''(polyline (pts (xy {x1} {y1}) (xy {x2} {y2}))
      (stroke (width 0.20) (type default)) (fill (type none)) (uuid {q(uid())}))'''


def power_flag_symbol(lib_id: str) -> str:
    graphic = '(polyline (pts (xy 0 1.27) (xy 0 2.54) (xy -1.27 3.18) (xy 0 3.81) (xy 1.27 3.18) (xy 0 2.54)) (stroke (width 0) (type default)) (fill (type none)))'
    return symbol_definition(lib_id, "#FLG", "PWR_FLAG", graphic,
                             [pin_block("1", "~", 0, 0, 90, "power_out", 1.27, True)])


POWER_RAILS = {"3V3", "VDDA", "PWR_OUT_P", "PWR_OUT_N", "GND", "DC_OUT", "REG_OUT"}
RETURNS = {"GND", "PWR_OUT_N"}


def rail_symbol(net: str) -> str:
    graphic = (
        '(polyline (pts (xy 0 0) (xy 0 -1.27) (xy 1.27 -1.27) '
        '(xy 0 -2.54) (xy -1.27 -1.27) (xy 0 -1.27)) '
        '(stroke (width 0) (type default)) (fill (type none)))'
        if net in RETURNS else
        '(polyline (pts (xy 0 0) (xy 0 2.54) (xy -0.89 1.52) (xy 0 2.54) '
        '(xy 0.89 1.52)) (stroke (width 0) (type default)) (fill (type none)))'
    )
    definition = symbol_definition(f"T1S_Local:Rail_{net}", "#PWR", net, graphic,
                                   [pin_block("1", "~", 0, 0, 90, "power_in", 0)])
    return definition.replace("(pin_names", "(power) (pin_numbers (hide yes)) (pin_names", 1).replace(
        "(in_bom yes)", "(in_bom no)").replace("(on_board yes)", "(on_board no)")


def main() -> None:
    board = pcbnew.LoadBoard(BOARD_PATH)
    footprints = {fp.GetReference(): fp for fp in board.GetFootprints()
                  if not fp.GetAttributes() & pcbnew.FP_BOARD_ONLY}
    sidecar = "J8" in footprints
    protected_addon = "U2" in footprints
    cmc_pins = {"1": (5.08, -7.62), "2": (5.08, 7.62),
                "3": (-5.08, 7.62), "4": (-5.08, -7.62)} if sidecar else {
                "1": (-5.08, -2.54), "2": (-5.08, 2.54),
                "3": (5.08, 2.54), "4": (5.08, -2.54)}
    if protected_addon:
        cmc_pins = {number: (x, -y) for number, (x, y) in cmc_pins.items()}
    defs: list[str] = []
    ids = {
        "LAN8651": "T1S_Local:LAN8651B",
        "R": "T1S_Local:Resistor",
        "C": "T1S_Local:Capacitor",
        "FB": "T1S_Local:Ferrite",
        "D": "T1S_Local:ESD_Suppressor",
        "Y": "T1S_Local:Crystal_4Pin",
        "CMC": "T1S_Local:CommonModeChoke_4Pin",
        "J6": "T1S_Local:Connector_01x06",
        "J3": "T1S_Local:Connector_01x03",
        "J2": "T1S_Local:Connector_01x02",
    }
    defs.extend([
        lan8651_symbol(ids["LAN8651"], check_ground=sidecar, functional=protected_addon),
        two_pin_symbol(ids["R"], "R", "Resistor", "resistor"),
        two_pin_symbol(ids["C"], "C", "Capacitor", "capacitor"),
        two_pin_symbol(ids["FB"], "FB", "Ferrite bead", "ferrite"),
        two_pin_symbol(ids["D"], "D", "Bidirectional ESD suppressor", "esd_symmetric"),
        crystal_symbol(ids["Y"], ground_case=sidecar, functional=protected_addon),
        cmc_symbol(ids["CMC"], cmc_pins),
        connector_symbol(ids["J6"], "J", "1x06 connector", 6, top_down=protected_addon),
        connector_symbol(ids["J3"], "J", "1x03 connector", 3, top_down=protected_addon),
        connector_symbol(ids["J2"], "J", "1x02 connector", 2, top_down=protected_addon),
        power_flag_symbol("T1S_Local:Power_Flag"),
    ])
    if protected_addon:
        defs.extend(rail_symbol(net) for net in sorted(POWER_RAILS))
    bridge_pins = {
        "B": (-5.08, 2.54), "A": (-5.08, -2.54),
        "P": (5.08, 2.54), "N": (5.08, -2.54),
    }
    if protected_addon:
        bridge_pins = {pin: (x, y * 2.5) for pin, (x, y) in bridge_pins.items()}
    efuse_pins = {
        "1": (-10.16, 6.35), "2": (-10.16, 3.81), "3": (-10.16, 1.27),
        "4": (-10.16, -1.27), "5": (-10.16, -3.81), "6": (-10.16, -6.35),
        "7": (10.16, -3.81), "8": (10.16, -1.27), "9": (10.16, 1.27),
        "10": (10.16, 6.35), "11": (0, -10.16),
    }
    if protected_addon:
        efuse_pins.update({"5": (-5.08, -10.16), "6": (0, -10.16), "11": (5.08, -10.16)})
    efuse_names = ("IN", "UVLO", "OVP", "SHDN", "RTN", "GND", "ILIM", "dVdT", "FLT", "OUT", "EP")
    if sidecar:
        ids.update({"L": "T1S_Local:Power_Inductor", "BR": "T1S_Local:Schottky_Bridge",
                    "BUCK": "T1S_Local:Buck_Socket"})
        defs.extend([
            two_pin_symbol(ids["L"], "L", "Power inductor", "inductor"),
            symbol_definition(ids["BR"], "D", "Schottky bridge",
                f'(rectangle (start -2.54 {-7.62 if protected_addon else -3.81}) '
                f'(end 2.54 {7.62 if protected_addon else 3.81}) '
                '(stroke (width 0) (type default)) (fill (type background)))',
                [pin_block(pin, {"A": "~", "B": "~", "P": "+", "N": "-"}[pin],
                           x, y, 0 if x < 0 else 180)
                 for pin, (x, y) in bridge_pins.items()]),
            connector_symbol(ids["BUCK"], "J", "Buck socket", 3, ("VIN", "GND", "VOUT"),
                             top_down=protected_addon, spacing=7.62 if protected_addon else 2.54),
        ])
    if protected_addon:
        ids.update({"EF": "T1S_Local:TPS26624", "TVS": "T1S_Local:TVS_Unidirectional"})
        defs.extend([
            symbol_definition(ids["EF"], "U", "TPS26624",
                '(rectangle (start -7.62 -7.62) (end 7.62 7.62) (stroke (width 0) (type default)) (fill (type background)))',
                [pin_block(pin, efuse_names[int(pin) - 1], x, y,
                           90 if y == -10.16 else 0 if x < 0 else 180,
                           "power_in" if pin in ("1", "5", "6", "11") else "power_out" if pin == "10" else "passive")
                 for pin, (x, y) in efuse_pins.items()]),
            two_pin_symbol(ids["TVS"], "D", "TVS", "tvs"),
        ])

    placed: list[str] = []
    labels: list[str] = []
    ncs: list[str] = []
    wires: list[str] = []
    pin_points = {}
    # Page coordinates and symbol kinds. All pins are placed as passive
    # schematic terminals; U1 retains its electrical pin types for ERC.
    anchors = {
        "J1": (28.0, 58.0), "J2": (28.0, 104.0), "JTERM": (215.0, 173.0), "J3": (290.0, 57.0),
        "U1": (150.0, 108.0), "Y1": (194.0, 42.0), "L1": (248.0, 132.0),
        "R1": (78.0, 34.0), "R2": (103.0, 34.0), "R3": (128.0, 34.0), "R4": (77.0, 211.0), "R5": (265.0, 178.0),
        "C1": (78.0, 77.0), "C2": (105.0, 77.0), "C3": (135.0, 177.0), "C4": (120.0, 224.0), "C5": (148.0, 224.0),
        "C6": (176.0, 224.0), "C7": (204.0, 224.0), "C8": (232.0, 224.0), "C9": (260.0, 224.0),
        "C10": (215.0, 77.0), "C11": (215.0, 99.0), "C12": (239.0, 178.0), "FB1": (237.0, 211.0),
        "D1": (288.0, 99.0), "D2": (288.0, 122.0),
        **{f"C{i}": (77.0 + 31 * (i - 13), 248.0) for i in range(13, 21)},
    }
    if sidecar:
        anchors.update({
            "R1": (97.79, 33.02), "R2": (97.79, 46.99), "R3": (97.79, 60.96),
            "Y1": (213.36, 55.88), "C1": (195.58, 69.85), "C2": (237.49, 53.34),
            "C10": (205.74, 106.68), "C11": (205.74, 86.36), "L1": (245.11, 96.52),
            "D1": (274.32, 120.65), "D2": (274.32, 74.93), "J3": (299.72, 96.52),
            "C12": (220.98, 138.43), "R5": (251.46, 138.43), "J10": (289.56, 145.0),
            "C4": (148.59, 186.69), "C7": (246.38, 186.69),
            "C5": (105.41, 224.79), "C6": (105.41, 238.76),
            "C15": (157.48, 224.79), "C16": (157.48, 238.76),
            "C8": (209.55, 224.79), "C9": (209.55, 238.76),
            "C17": (261.62, 224.79), "C18": (261.62, 238.76),
            "FB1": (198.12, 186.69),
            "J4": (345, 48), "J5": (389, 48),
            "L2": (331.47, 77.47), "L3": (331.47, 90.17), "D3": (359.41, 80.01),
            "R6": (384.81, 77.47), "C13": (378.46, 120.65), "C14": (378.46, 135.89),
            "J6": (387, 163), "J8": (348, 232), "J15": (390, 229),
            "J11": (345, 253), "J12": (389, 253), "J13": (387, 185), "J16": (29, 143),
        })
    if protected_addon:
        anchors = layout.ANCHORS

    anchors = {ref: tuple(round(v / 1.27) * 1.27 for v in point)
               for ref, point in anchors.items()}
    for ref, fp in sorted(footprints.items()):
        value = fp.GetValue()
        pin_map: dict[str, str] = {}
        for pad in fp.Pads():
            pin_map[pad.GetNumber()] = pad.GetNetname() or ""
        if ref == "U1": kind, lib_id, pin_numbers = "LAN8651", ids["LAN8651"], [str(i) for i in range(1, 34)]
        elif ref == "U2": kind, lib_id, pin_numbers = "EF", ids["EF"], list(efuse_pins)
        elif ref in ("J1", "J2"): kind, lib_id, pin_numbers = "J6", ids["J6"], [str(i) for i in range(1, 7)]
        elif ref in ("JTERM", "J9", "J15", "J17"): kind, lib_id, pin_numbers = "J3", ids["J3"], ["1", "2", "3"]
        elif ref in ("J3", "J4", "J5", "J6", "J10", "J11", "J12", "J13", "J16"):
            kind, lib_id, pin_numbers = "J2", ids["J2"], ["1", "2"]
        elif ref == "J8": kind, lib_id, pin_numbers = "J3", ids["BUCK"], ["1", "2", "3"]
        elif ref == "Y1": kind, lib_id, pin_numbers = "Y", ids["Y"], ["1", "2", "3", "4"]
        elif ref == "L1": kind, lib_id, pin_numbers = "CMC", ids["CMC"], ["1", "2", "3", "4"]
        elif ref in ("L2", "L3"): kind, lib_id, pin_numbers = "L", ids["L"], ["1", "2"]
        elif ref == "D3": kind, lib_id, pin_numbers = "BR", ids["BR"], list(bridge_pins)
        elif ref in ("D4", "D5"): kind, lib_id, pin_numbers = "TVS", ids["TVS"], ["1", "2"]
        elif ref.startswith("R"): kind, lib_id, pin_numbers = "R", ids["R"], ["1", "2"]
        elif ref.startswith("C"): kind, lib_id, pin_numbers = "C", ids["C"], ["1", "2"]
        elif ref.startswith("D"): kind, lib_id, pin_numbers = "D", ids["D"], ["1", "2"]
        elif ref == "FB1": kind, lib_id, pin_numbers = "FB", ids["FB"], ["1", "2"]
        else: raise ValueError(f"No schematic symbol mapping for {ref}")
        footprint_id = fp.GetFPIDAsString()
        field_side = "below" if ref in ("U1", "L1") and sidecar and not protected_addon else "above"
        if protected_addon and ref == "R7":
            field_side = "left"
        body_height = 7.62 if protected_addon and ref == "D3" else None
        if protected_addon and ref == "J8":
            body_height = 8.89
        placed.append(instance(lib_id, ref, value, footprint_id, anchors[ref], pin_numbers,
                               field_side=field_side, dnp=fp.IsDNP(),
                               body_height=body_height,
                               angle=270 if protected_addon and ref in layout.VERTICAL else 0,
                               function=layout.CONNECTOR_FUNCTIONS.get(ref, "") if protected_addon else "",
                               mpn=layout.PART_NUMBERS.get(ref, "") if protected_addon else ""))

        # Schematic placement is independent of the board orientation.
        if kind == "LAN8651" and protected_addon:
            pin_locals = {number: (x, -y) for number, (x, y) in layout.PHY_PINS.items()}
            left_nums = {number for number, (x, _) in pin_locals.items() if x < 0}
        elif kind == "LAN8651":
            pin_locals = {str(n): (-17.78, (n - 1 - 7.5) * 2.54) for n in range(1, 17)}
            pin_locals.update({str(n): (17.78, (n - 17 - 7.5) * 2.54) for n in range(17, 33)})
            pin_locals["33"] = (0, 22.86)
            left_nums = set(str(n) for n in range(1, 17))
        elif kind in ("J6", "J3", "J2"):
            count = int(kind[1:]) if kind != "J6" else 6
            spacing = 7.62 if protected_addon and ref == "J8" else 2.54
            pin_locals = {str(n): (-3.81, (n - 1 - (count - 1) / 2) * spacing)
                          for n in range(1, count + 1)}
            if protected_addon:
                pin_locals = {number: (x, -y) for number, (x, y) in pin_locals.items()}
            left_nums = set(pin_locals)
        elif kind == "Y" and protected_addon:
            pin_locals = {pin: (x, y) for pin, (x, y, _, _) in layout.CRYSTAL_PINS.items()}
            left_nums = {"1"}
        elif kind == "Y":
            pin_locals = {"1": (-5.08, -2.54), "2": (-5.08, 2.54), "3": (5.08, 2.54), "4": (5.08, -2.54)}
            left_nums = {"1", "2"}
        elif kind == "CMC":
            pin_locals = cmc_pins
            left_nums = {number for number, (x, _) in cmc_pins.items() if x < 0}
        elif kind == "BR":
            pin_locals = bridge_pins
            left_nums = {"A", "B"}
        elif kind == "EF":
            pin_locals = efuse_pins
            left_nums = {pin for pin, (x, _) in pin_locals.items() if x < 0}
        else:
            pin_locals = {"1": (-3.81, 0), "2": (3.81, 0)}
            left_nums = {"1"}
        if protected_addon and ref in layout.VERTICAL:
            pin_locals = {"1": (0, 3.81), "2": (0, -3.81)}

        for number in pin_numbers:
            net = pin_map.get(number, "")
            x, y = pin_pos(anchors[ref], pin_locals[number])
            if net and not net.startswith("unconnected-("):
                pin_points[ref, number] = (net, (round(x, 4), round(y, 4)), number in left_nums)
            else:
                ncs.append(nc(x, y))

    used_pins = set()
    power_count = 0

    def annotate(net, x, y, side):
        nonlocal power_count
        if not protected_addon or net not in POWER_RAILS:
            labels.append(label(net, x, y, side))
            return
        power_count += 1
        symbol = instance(f"T1S_Local:Rail_{net}", f"#PWR{power_count:03}", net, "",
                          (x, y), ["1"], power_value_y=3.81 if net in RETURNS else -3.81)
        placed.append(symbol.replace("(in_bom yes)", "(in_bom no)").replace("(on_board yes)", "(on_board no)"))

    def path(*points):
        locations = []
        pin_nets = set()
        for point in points:
            if isinstance(point[0], str):
                net, location, _ = pin_points[point]
                pin_nets.add(net)
                used_pins.add(point)
                locations.append(location)
            else:
                locations.append(point)
        if len(pin_nets) > 1:
            raise ValueError(f"Schematic path connects different nets: {points}")
        for start, end in zip(locations, locations[1:]):
            if start != end:
                if start[0] != end[0] and start[1] != end[1]:
                    raise ValueError(f"Schematic wire must be orthogonal: {start} to {end}")
                wires.append(wire(start, end))

    def link(first, last, bend=None, *, name=True):
        net, (x1, y1), left = pin_points[first]
        _, (x2, y2), _ = pin_points[last]
        if y1 == y2:
            path(first, last)
        else:
            x = bend if bend is not None else x1
            path(first, (x, y1), (x, y2), last)
        if name:
            labels.append(label(net, x1, y1, 180 if left else 0))

    if protected_addon:
        layout.connect(pin_points, path, link, annotate,
                       lambda *args: wires.append(junction(*args)))
    elif sidecar:
        pullups = ("R1", "R2", "R3")
        pullup_rows = [pin_points[ref, "1"][1][1] for ref in pullups]
        rail_x = 81.28
        for ref, row in zip(pullups, pullup_rows):
            path((ref, "1"), (rail_x, row))
        path(*[(rail_x, row) for row in pullup_rows])
        wires.append(junction(rail_x, pullup_rows[1]))
        labels.append(label("3V3", rail_x, pullup_rows[0], 180))

        for phy, cap, choke, bend in (("30", "C10", "4", 182.88), ("31", "C11", "3", 177.80)):
            link(("U1", phy), (cap, "1"), bend)
            link((cap, "2"), ("L1", choke), 223.52)
        for pin, suppressor, terminal_bend in (("1", "D1", 287.02), ("2", "D2", 283.21)):
            net, (_, y), _ = pin_points["L1", pin]
            x, _ = pin_points[suppressor, "1"][1]
            _, terminal_y = pin_points["J3", pin][1]
            dot = (x, y)
            path(("L1", pin), dot, (terminal_bend, y),
                 (terminal_bend, terminal_y), ("J3", pin))
            path(dot, (suppressor, "1"))
            wires.append(junction(*dot))
            labels.append(label(net, *dot, 0))
        link(("C12", "2"), ("R5", "1"))
        link(("Y1", "1"), ("C1", "1"), 187.96)
        link(("Y1", "3"), ("C2", "1"))

        link(("FB1", "2"), ("C7", "1"))
        for refs, left, right in ((["C5", "C6"], 92.71, 118.11),
                                  (["C15", "C16"], 144.78, 170.18),
                                  (["C8", "C9"], 196.85, 222.25),
                                  (["C17", "C18"], 248.92, 274.32)):
            for pin, rail in (("1", left), ("2", right)):
                rows = [pin_points[ref, pin][1][1] for ref in refs]
                net = pin_points[refs[0], pin][0]
                for ref, row in zip(refs, rows):
                    path((ref, pin), (rail, row))
                path(*[(rail, row) for row in rows])
                labels.append(label(net, rail, rows[0], 180 if pin == "1" else 0))

        link(("L2", "2"), ("D3", "B"))
        link(("L3", "2"), ("D3", "A"), 346.71)
        link(("D3", "P"), ("R6", "1"))
        path(("R6", "2"), (401.32, 77.47), (401.32, 109.22), (360.68, 109.22),
             (360.68, 120.65), (360.68, 135.89), ("C14", "1"))
        path(("C13", "1"), (360.68, 120.65))
        wires.append(junction(360.68, 120.65))
        labels.append(label("PWR_OUT_P", 360.68, 109.22, 180))
        path(("C13", "2"), (394.97, 120.65), (394.97, 135.89), ("C14", "2"))
        labels.append(label("PWR_OUT_N", 394.97, 135.89, 0))

        link(("J6", "1"), ("J13", "1"), 361.95)
        link(("J6", "2"), ("J13", "2"), 358.14)

    for pin, (net, (x, y), left) in pin_points.items():
        if pin in used_pins:
            continue
        end = (round(x + (-5.08 if left else 5.08), 4), y) if sidecar else (x, y)
        if sidecar:
            path(pin, end)
        annotate(net, *end, 180 if left else 0)

    flags = [("3V3", 76.2, 191.77), ("VDDA", 101.6, 191.77)]
    if sidecar:
        flags.append(("GND", 63.5, 191.77))
    if protected_addon:
        flags = [(net, *layout.g(x, y)) for net, x, y in [
            ("3V3", 58, 219), ("VDDA", 205, 219), ("GND", 227, 233),
            ("/RECT_P", 280, 166), ("PWR_OUT_N", 384, 166),
            ("REG_OUT", 301, 225), ("DC_OUT", 373, 225),
        ]]
    for i, (net, x, y) in enumerate(flags, 1):
        flag = instance("T1S_Local:Power_Flag", f"#FLG0{i}", "PWR_FLAG", "", (x, y), ["1"])
        placed.append(flag.replace("(in_bom yes)", "(in_bom no)").replace("(on_board yes)", "(on_board no)"))
        if protected_addon:
            end = (x - 7.62, y)
            path((x, y), end)
            annotate(net, *end, 180)
        else:
            labels.append(label(net, x, y, 0))

    sheet_note = "Breakaway power extraction with optional buck socket" if sidecar else "No 24 V bus power injection circuit on this module"
    sidecar_heading = (
        text_item("Breakaway power addon", 321, 28, 1.7)
        + text_item("J15: 1-2 = protected raw DC\n2-3 = buck output", 365, 246, 1.1)
        + (text_item("Removable twisted pair: J10.1 to J12.1, J10.2 to J12.2", 311.15, 36.83, 1.05) if protected_addon else "")
        if sidecar else ""
    )
    headings = "".join(text_item(name, *layout.g(x + 3, y - 1), 2.0)
                       + divider(layout.g(x, y), layout.g(right, y))
                       for name, x, y, right, _ in layout.SECTIONS)
    if protected_addon:
        headings += divider(layout.g(254, 26), layout.g(254, 243))
        headings += "".join(text_item(name, *layout.g(x, y), 1.2) for name, x, y in layout.NOTES)
        headings += text_item("W5500 Lite  /  10BASE-T1S", *layout.g(18, 22), 4.0)
        headings += text_item("MAIN MODULE", *layout.g(18, 28), 2.0)
        headings += text_item("BREAKAWAY POWER ADDON", *layout.g(263, 28), 2.0)
    root = f'''(kicad_sch
  (version 20250114)
  (generator "eeschema")
  (generator_version "9.0")
  (uuid {q(ROOT_UUID)})
  (paper "{'A2' if protected_addon else 'A3'}")
  (title_block (title "W5500-Lite compatible 10BASE-T1S interface")
    (date "2026-11-26") (rev "prototype")
    (comment 1 "Pin-compatible 2x6 host interface; LAN8651B MAC-PHY")
    (comment 2 {q(sheet_note)}))
  (lib_symbols {"".join(defs)})
  {headings if protected_addon else text_item("Host interface", 20, 28, 1.6)}
  {"" if protected_addon else (
     text_item("Host pull-ups", 75, 21, 1.6)
     + (text_item("25 MHz crystal", 186, 38, 1.6) if sidecar else "")
     + text_item("LAN8651B no-sleep MAC-PHY", 138, 61, 1.8)
     + text_item("T1S coupling, protection, and end termination", 205, 27, 1.6)
     + text_item("Supply bypass and bias network", 90, 196, 1.6)
     + sidecar_heading)}
  {"".join(placed)}
  {"".join(wires)}
  {"".join(labels)}
  {"".join(ncs)}
  (sheet_instances (path "/" (page "1")))
)'''

    with open(SCH_PATH, "w", encoding="utf-8") as handle:
        handle.write(root)
    with open(LIB_PATH, "w", encoding="utf-8") as handle:
        handle.write('(kicad_symbol_lib (version 20231120) (generator "kicad_symbol_editor") ' +
                     "".join(defs).replace('(symbol "T1S_Local:', '(symbol "') + ")")
    with open(TABLE_PATH, "w", encoding="utf-8") as handle:
        handle.write('''(sym_lib_table (version 7)
  (lib (name "T1S_Local") (type "KiCad")
    (uri "${KIPRJMOD}/T1S_Local.kicad_sym") (options "") (descr "Local MAC-PHY interface symbols"))
)\n''')
    if sidecar and "--keep-pcb" not in sys.argv:
        nc_names = {
            ("U1", "1"): "INH", ("U1", "6"): "DNC", ("U1", "15"): "DNC",
            ("U1", "24"): "WAKE_OUT", ("Y1", "2"): "NC", ("Y1", "4"): "NC",
            ("U2", "4"): "SHDN", ("U2", "9"): "FLT",
        }
        for ref, fp in footprints.items():
            path = pcbnew.KIID_PATH()
            path.push_back(pcbnew.KIID(ROOT_UUID))
            path.push_back(pcbnew.KIID(symbol_uuid(ref)))
            fp.SetPath(path)
            for pad in fp.Pads():
                pin = pad.GetNumber()
                if pin and not pad.GetNetname():
                    name = nc_names.get((ref, pin), "")
                    stem = f"{ref}-{name}-" if name else f"{ref}-"
                    net = pcbnew.NETINFO_ITEM(board, f"unconnected-({stem}Pad{pin})")
                    board.Add(net)
                    pad.SetNet(net)
        pcbnew.SaveBoard(BOARD_PATH, board)
    print(f"Wrote {SCH_PATH} with {len(placed)} symbol instances, {len(labels)} net labels, {len(ncs)} no-connects")


if __name__ == "__main__":
    main()
