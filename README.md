# T1S Network Module

A KiCad hardware prototype that replaces a W5500 Lite style plug-in module on an ESP32 host with a LAN8651B 10BASE-T1S MAC-PHY. The host supplies 3.3 V and communicates with the LAN8651 over SPI. Firmware support requires a LAN865x-capable driver.

The main-board revision grounds the crystal case, uses 12 pF C0G load capacitors, and provides a local bypass pair at each LAN8651 supply pin. The hardware notes list the parts, pin assignments, and first-article clock checks. [Main-board hardware notes](hardware/README.md#clock-bias-and-power)

## Board variants

| Variant | Size | Files |
| --- | --- | --- |
| Breakaway power addon | 23 × 71 mm joined | [KiCad project](hardware/T1S_W5500_Lite.kicad_pro) · [Schematic](hardware/T1S_W5500_Lite.kicad_sch) · [Gerber and drill ZIP](hardware/T1S_W5500_Lite_bare_PCB.zip) · [BOM](hardware/bom.csv) |
| Archived Prototype A without power extraction | 23 × 35 mm | [Original KiCad and fabrication files](hardware/end_only/prototype/README.md) |

| Original W5500 Lite module | T1S Network Module with breakaway addon |
| --- | --- |
| <a href="https://www.berrybase.de/en/w5500-spi-ethernet-module"><img src="https://www.berrybase.de/media/5e/97/aa/1729589030/W5500SPIEthernetModul-144081.webp?ts=1750361868" alt="BerryBase MO-W5500 SPI Ethernet module" width="260"></a> | <img src="hardware/kicad/board_layout_render.png" alt="Top view of the T1S PCB with matching red solder mask on the main board and addon" width="170"> |
| [Product photo from BerryBase](https://www.berrybase.de/en/w5500-spi-ethernet-module) | KiCad render |

### 3D view

![Angled KiCad render of the populated red PCB with terminals, headers, and power components](hardware/kicad/board_3d_populated.png)

Populated view with representative component models. The optional buck module socket is empty. Install the two ESP host headers from the underside, with their long pins toward the ESP socket. The screw terminals, bench headers, buck socket, and inductors mount on top. The addon’s filter capacitors and TVS diodes mount underneath.

| Top view | Bottom view |
| --- | --- |
| <img src="hardware/kicad/board_3d_top.png" alt="Top view showing J16 GND and 3V3, the labeled screw terminals, and the DC selector" width="190"> | <img src="hardware/kicad/board_3d_bottom.png" alt="Bottom view showing pin labels for the ESP host headers and power addon connectors" width="190"> |

<details>
<summary>Bare PCB view</summary>

![Angled KiCad render of the bare red PCB, showing the main board, perforated neck, and power addon](hardware/kicad/board_3d_render.png)

</details>

## Main board power header

J16 is a 2.54 mm header that exposes the main board’s host supply for bench access. Pin 1 is marked `GND` and pin 2 is marked `3V3`.

## Bus wiring and termination

Keep each drop from the main twisted-pair bus to its node within **10 cm**. For this project, budget the distance from the physical T-junction to the LAN8651 pins, including the cable, connectors and PCB traces. Use a short twisted-pair drop. [Microchip AN6174](https://www.microchip.com/en-us/application-notes/an6174)

For a physical T1S segment end, fit **R5 (100 Ω, 1%, 1206)** on the underside. Leave R5 unpopulated for a drop node. C12 blocks steady bus DC from the termination branch.

## Power addon

The **23 × 33 mm** addon extends in line with the T1S connector on the **23 × 35 mm** main board. The perforated neck adds 3 mm to the joined outline.

| Screw terminal | Wire entry | 2.54 mm bench header | Pins 1 / 2 |
| --- | --- | --- | --- |
| J3 · Main board T1S bus | Main board end | J10 | T1S_P / T1S_N |
| J4 · T1S IN | Addon far end | J11 | ADDON_P / ADDON_N |
| J5 · T1S THROUGH | Main-facing edge, opposite J3 | J12 | ADDON_P / ADDON_N |
| J6 · DC OUT | Addon left edge | J13 | Selected DC positive / return |

J4 and J5 form the addon’s inline T1S trunk. To connect the main board, fit a short removable 2.54 mm twisted-pair harness from **J12 to J10**, with pin 1 to pin 1 and pin 2 to pin 2. The harness is required even when the boards are joined. The perforated snap line is copper-free on all layers. Disconnect power and remove the harness before snapping the boards apart. Use J3 when the main board runs standalone. Each bench header parallels its terminal and carries any bus DC on those pins.

Connector names and pin assignments are printed on top, and the underside also identifies the pins. The legends use `P` and `N` for the T1S pair, and `+` and `0V` for the DC output and return. The adjacent 47 µH inductors tap both conductors at J12 and feed a Schottky bridge. A TPS26624 eFuse controls inrush, limits output current, and disconnects the load outside its input-voltage window. Two TVS diodes clamp transient pulses.

J8 is the 2.54 mm buck module socket along the left edge. Pin 1 is VIN, pin 2 is GND, and pin 3 is VOUT. Check the installed module’s body clearance against the nearby connectors and enclosure. J15 selects the source for J6 and J13. Move the single shunt with power disconnected.

| J15 shunt | J6 and J13 output |
| --- | --- |
| 1–2 | Protected raw DC. The output follows the nominal 24 V bus minus wiring and extraction losses. |
| 2–3 | Buck-regulated output. Fit a compatible module in J8. |
| Removed | DC positive disconnected. The return remains connected. |

The extraction circuit targets **250 mA steady-state** from the bus. Use a floating, current-limited injector rated for the load, with a nominal 24 V bus and a prototype steady-state maximum of 26.4 V. Keep the addon return floating relative to the host and check for earth paths through USB, test equipment and the load. The regulated output current depends on the buck module and its output voltage. [Voltage and protection details](hardware/README.md#addon-power-and-protection)

## Visual schematics

[Print-ready A2 schematic (PDF)](hardware/kicad/T1S_W5500_Lite.pdf)

```mermaid
flowchart LR
    J4["J4 T1S IN"] --- TRUNK["J12 trunk tap"] --- J5["J5 T1S THROUGH"]
    TRUNK -. Removable twisted pair .- J10["J10 / J3 Main PCB"]
    TRUNK --> BRIDGE["L2/L3 + D3 rectifier"]
    BRIDGE --> PROTECT["U2 eFuse<br/>D4/D5 TVS + C13/C14 filters"]
    PROTECT -->|Protected raw DC| J15["J15 shunt selector"]
    PROTECT -->|VIN| BUCK["J8 buck socket"]
    BUCK -->|VOUT| J15
    J15 -->|Selected DC| J6["J6 terminal + J13 bench header"]
```

<details>
<summary>Full KiCad schematic</summary>

[![Full circuit schematic for the T1S module and power addon](hardware/kicad/T1S_W5500_Lite.svg)](hardware/kicad/T1S_W5500_Lite.svg)

</details>

## Prototype status and next steps

The joined KiCad project reports zero ERC or DRC violations, zero unconnected items, and zero schematic-to-PCB mismatches. Hardware validation is pending. [ERC](hardware/erc.json) · [DRC](hardware/drc.json)

1. Check the board against the host socket, enclosure, terminal blocks, and selected buck module. Confirm the breakaway perforations with the PCB shop.
2. Select a buck module with the documented pinout, input range, output voltage, and load rating. Confirm assembly parts against the [hardware notes](hardware/README.md) and [BOM](hardware/bom.csv).
3. Bring up the LAN8651 on an unpowered T1S pair. Check SPI, termination, and link traffic. Then qualify the powered bus for startup, loaded voltage, heating, current limiting, and link stability at up to 250 mA.

See the [hardware notes](hardware/README.md) for connector details, design assumptions, and CAD regeneration. See [third-party notices](THIRD_PARTY_NOTICES.md) for the adapted KiCad footprints.
