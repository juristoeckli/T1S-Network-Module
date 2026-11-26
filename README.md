# T1S Network Module

A KiCad hardware prototype that replaces a W5500 Lite style plug-in module on an ESP32 host with a LAN8651B 10BASE-T1S MAC-PHY. The host supplies 3.3 V and communicates with the LAN8651 over SPI. Firmware support requires a LAN865x-capable driver.

## Board variants

| Variant | Size | Files |
| --- | --- | --- |
| Breakaway power addon | 23 × 80.5 mm | [KiCad project](hardware/T1S_W5500_Lite.kicad_pro) · [Schematic](hardware/T1S_W5500_Lite.kicad_sch) · [Gerber and drill ZIP](hardware/T1S_W5500_Lite_bare_PCB.zip) · [BOM](hardware/bom.csv) |
| Prototype A without power extraction | 23 × 35 mm | [KiCad and fabrication files](hardware/end_only/prototype/README.md) |

| Original W5500 Lite module | T1S Network Module with breakaway addon |
| --- | --- |
| <a href="https://www.berrybase.de/en/w5500-spi-ethernet-module"><img src="https://www.berrybase.de/media/5e/97/aa/1729589030/W5500SPIEthernetModul-144081.webp?ts=1750361868" alt="BerryBase MO-W5500 SPI Ethernet module" width="260"></a> | <img src="hardware/kicad/board_layout_render.png" alt="Top view of the T1S PCB with matching red solder mask on the main board and addon" width="170"> |
| [Product photo from BerryBase](https://www.berrybase.de/en/w5500-spi-ethernet-module) | KiCad render |

### 3D view

![Angled KiCad render of the populated red PCB with terminals, headers, and power components](hardware/kicad/board_3d_populated.png)

Populated view with representative component models. The optional buck module socket is empty. Install the two ESP host headers from the underside, with their long pins toward the ESP socket. The screw terminals, bench headers, buck socket, and inductors mount on top.

| Top view | Bottom view |
| --- | --- |
| <img src="hardware/kicad/board_3d_top.png" alt="Top view with the outward-facing screw terminals and five bench headers" width="190"> | <img src="hardware/kicad/board_3d_bottom.png" alt="Bottom view showing the two downward-facing ESP host headers" width="190"> |

<details>
<summary>Bare PCB view</summary>

![Angled KiCad render of the bare red PCB, showing the main board, perforated neck, and power addon](hardware/kicad/board_3d_render.png)

</details>

## Power addon

| Screw terminal | Wire entry | 2.54 mm bench header | Pins 1 / 2 |
| --- | --- | --- | --- |
| J3 · Main board T1S bus | Main board end | J10 | T1S_P / T1S_N |
| J4 · T1S IN | Addon far end | J11 | T1S_P / T1S_N |
| J5 · T1S THROUGH | Addon right edge, near the neck | J12 | T1S_P / T1S_N |
| J6 · Filtered DC out | Addon left edge | J13 | Filtered DC positive / return |
| J7 · Regulated DC out | Addon right edge | J14 | Buck VOUT / return |

J3, J4, and J5 share the same T1S pair. Use J3 as the end connector when the addon is removed. Only the two T1S traces cross the breakaway neck. The bench headers are wired in parallel with their terminals and carry any DC present on those pins.

J8 is the 2.54 mm buck module socket. Pin 1 is VIN, pin 2 is GND, and pin 3 is VOUT. The extraction branch has a **250 mA shared design target** across the J6 load and J8 input. J6 voltage varies with source voltage and load.

## Prototype status and next steps

The addon CAD reports zero ERC or DRC violations, zero unconnected items, and zero schematic-to-PCB mismatches. Hardware validation is pending. [ERC](hardware/erc.json) · [DRC](hardware/drc.json)

1. Check the board against the host socket, enclosure, terminal blocks, and selected buck module. Confirm the breakaway perforations with the PCB shop.
2. Select a buck module with the documented pinout, input range, output voltage, and load rating. Confirm assembly parts against the [hardware notes](hardware/README.md) and [BOM](hardware/bom.csv).
3. Bring up the LAN8651 on an unpowered T1S pair. Check SPI, termination, and link traffic. Then qualify the powered bus for loaded voltage, heating, and link stability.

See the [hardware notes](hardware/README.md) for connector details, design assumptions, and CAD regeneration. See [third-party notices](THIRD_PARTY_NOTICES.md) for the adapted KiCad footprints.
