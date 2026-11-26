# T1S Network Module

A KiCad hardware prototype that replaces a W5500 Lite style plug-in module on an ESP32 host with a LAN8651B 10BASE-T1S MAC-PHY. The host supplies 3.3 V and communicates with the LAN8651 over SPI. Firmware support requires a LAN865x-capable driver.

## Board variants

| Variant | Size | Files |
| --- | --- | --- |
| Breakaway power addon | 23 × 93 mm | [KiCad project](hardware/T1S_W5500_Lite.kicad_pro) · [Schematic](hardware/T1S_W5500_Lite.kicad_sch) · [Gerber and drill ZIP](hardware/T1S_W5500_Lite_bare_PCB.zip) · [BOM](hardware/bom.csv) |
| Prototype A without power extraction | 23 × 35 mm | [KiCad and fabrication files](hardware/end_only/prototype/README.md) |

<img src="hardware/kicad/board_layout_render.png" alt="Top copper and silkscreen of the board with the breakaway addon" width="190">

## Power addon

| Connector | Function |
| --- | --- |
| J3 | Main board T1S bus |
| J4 / J5 | T1S IN at the far end and T1S THROUGH near the main board |
| J6 | Filtered, unregulated DC from the nominal 24 V bus |
| J7 | Regulated DC from the module installed in J8 |
| J8 | 2.54 mm buck module socket. Pin 1 VIN, pin 2 GND, pin 3 VOUT. |

J3, J4, and J5 share the same T1S pair and line up pin for pin. Only the two T1S traces cross the breakaway neck. The extraction branch has a **250 mA shared design target** across the J6 load and J8 input. J6 voltage varies with source voltage and load.

## Prototype status and next steps

The addon CAD reports zero ERC or DRC violations, zero unconnected items, and zero schematic-to-PCB mismatches. Hardware validation is pending. [ERC](hardware/erc.json) · [DRC](hardware/drc.json)

1. Check the board against the host socket, enclosure, terminal blocks, and selected buck module. Confirm the breakaway perforations with the PCB shop.
2. Select a buck module with the documented pinout, input range, output voltage, and load rating. Confirm assembly parts against the [hardware notes](hardware/README.md) and [BOM](hardware/bom.csv).
3. Bring up the LAN8651 on an unpowered T1S pair. Check SPI, termination, and link traffic. Then qualify the powered bus for loaded voltage, heating, and link stability.

See the [hardware notes](hardware/README.md) for connector details, design assumptions, and CAD regeneration. See [third-party notices](THIRD_PARTY_NOTICES.md) for the adapted KiCad footprints.
