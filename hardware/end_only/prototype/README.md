# 10BASE-T1S interface, Prototype A

Use this revision for the first small test batch. The hardware replaces the W5500 Lite module on the existing ESP32 socket and uses the host 3.3 V supply. The 23 × 35 mm outline extends 10 mm at the T1S connector end. Both host header rows retain the original drawing coordinates and net assignments.

## Ordering files

- [Bare PCB Gerber and drill ZIP](T1S_W5500_Lite_bare_PCB.zip)
- [Editable KiCad project](T1S_W5500_Lite.kicad_pro)
- [Bill of materials](bom.csv) and [assembly position CSV](assembly/positions.csv). The assembly directory also contains paste Gerbers for both sides.
- [KiCad DRC and schematic comparison](drc.json) and [schematic ERC](erc.json)

Order **four copper layers, 1.6 mm FR-4, 23 × 35 mm**. Use the fabricator's standard four-layer stack for this first functional prototype and confirm that its process supports **0.15 mm trace width and spacing and 0.20 mm plated via drills**. The layer order is front, inner 1 (primarily GND), inner 2 (primarily 3.3 V), and back. All drill coordinates are absolute and metric. The file for non-plated drills is empty because this design has no non-plated holes.

For assembly, the position CSV covers both sides and all 31 SMD components. Fit J1, J2, J3 and JTERM as through-hole parts. Supply a two-pin 2.54 mm shunt. U1 uses the LAN8651B1 LMX 5 × 5 mm VQFN with a 3.4 mm exposed pad and four thermal vias. Agree on the via fill or solder retention process with the assembler before reflow. The design uses split paste apertures at the exposed pad. [Microchip datasheet and LMX package drawing](https://ww1.microchip.com/downloads/aemDocuments/documents/AIS/ProductDocuments/DataSheets/LAN8650-1-Data-Sheet-60001734.pdf)

## Installation and first bring-up

- Check the real host socket orientation, insertion depth, enclosure opening and underside clearance before fitting the module. The CAD uses 2.54 mm pin pitch and 20.32 mm between the rows. Confirm the host can supply the required 3.3 V.
- J3 pin 1 is T1S_P and pin 2 is T1S_N. Park JTERM on **2–3 (OFF)** for initial bring-up. Use **1–2 (ON)** only when this board terminates a physical end of a segment. The jumper switches in the 100 Ω resistor through C12.
- Start with a current-limited 3.3 V host supply and an unpowered data pair. Check supply current, oscillator startup, and SPI register access. Then verify packets on a correctly terminated 10BASE-T1S segment with a known working peer.
- Characterize the prototype's clock startup, T1S signal quality and link behavior on the intended cabling before a larger order. No measured impedance or EMC qualification is available. Confirm system-level compatibility against the separately designed powered bus before applying bus DC.
- ESPHome integration is deferred. Bring-up requires a LAN865x-capable host driver.

## CAD verification

KiCad 9.0.1 reported zero ERC findings, zero DRC findings, zero unconnected items and zero PCB/schematic net mismatches. The exported outline and all 12 host pad positions were checked against the CAD. The BOM covers all 35 board footprints. The hardware design includes local 10 nF and 100 nF bypasses at each of the four LAN8651 supply pins and a copper pour clearance beneath the common mode choke. [Microchip hardware checklist](https://ww1.microchip.com/downloads/aemDocuments/documents/AIS/ProductDocuments/UserGuides/LAN8650-1-Hardware-Design-Checklist-UG-60001746.pdf) · [Microchip AN1718](https://www.microchip.com/en-us/application-notes/an1718)
