# T1S plug-in interface — hardware design

## Power addon prototype files

The joined 23 × 71 mm board uses four copper layers. The 23 × 33 mm addon body is shorter than the 23 × 35 mm main PCB. The 3 mm neck has eight 0.6 mm nonplated perforations on 1.2 mm centers, with no copper across the snap line. The addon is 34.5 mm long measured from the snap line including the neck remnant. Confirm the snap-off geometry with the board shop.

- [Editable KiCad project](T1S_W5500_Lite.kicad_pro) · [schematic](T1S_W5500_Lite.kicad_sch) · [visual schematic](kicad/T1S_W5500_Lite.svg)
- [Bare PCB Gerber and drill ZIP](T1S_W5500_Lite_bare_PCB.zip), [CAD bill of materials](bom.csv), and [placement data](assembly/positions.csv)

Connector functions are shown in the schematic's `Function` field. The BOM groups parts by `Value`, `Footprint`, `MPN`, and DNP status. J10–J13 and J16 share one 1×2 header entry. J3–J6 share one Phoenix Contact terminal block entry.

C10/C11 and C12 have separate BOM entries. C10/C11 are soft termination X7S parts in the PHY coupling path. C12 is the X7R part in the termination branch. TDK lists the specified C10/C11 part as not recommended for new designs. Confirm availability and qualify any substitute as a matched pair. A blank MPN elsewhere indicates that the design specifies the value and footprint and leaves vendor selection open. [TDK part status and specifications](https://product.tdk.com/en/search/capacitor/ceramic/mlcc/info?part_no=C1608X7S2A104M080AE)
- [Electrical rule check](erc.json) and [PCB checks and schematic comparison](drc.json)

Fit R5 on all boards. On J17, use a 2-pin shunt on 1–2 to enable termination at a physical segment end. Park it on 2–3 or remove it at an intermediate node. J15 selects the DC source at J6 and J13. Use a separate 2-pin shunt on 1–2 for the protected raw rail or on 2–3 for the buck module fitted in J8. Change shunts with power disconnected. The 250 mA target applies to the extraction branch. Check output voltage, temperature, and T1S communication on a first article.

### Through-hole assembly

- Install J1 and J2 on the bottom with the long pins facing the ESP socket. Pin spacing, hole positions, and pin assignments match the preceding layout.
- Install J3–J6, J8, J15, J17, and the optional 2.54 mm headers J10–J13 and J16 on the top. The SMD placement file lists the addon’s D4, D5, C13 and C14 and the main board’s small bypass components and R5 on the bottom.
- J10 parallels J3, J11 parallels J4, J12 parallels J5, and J13 parallels J6. Both pins match their terminal's numbering and carry the same voltage.
- J16 exposes the host supply on the main board. Its labeled pins are 1 (`GND`) and 2 (`3V3`).
- J5 faces J3 across the breakaway. J12 and J10 provide the removable T1S connection before or after separation. Use a short twisted-pair harness wired 1→1 (P) and 2→2 (N). Remove it with power disconnected before snapping the boards apart. J4 aligns with J5 at the far end, and J6 faces left. The J8 socket runs along the left edge. Check the buck module’s installed body clearance separately from the socket footprint.

To regenerate the sidecar from the repository root, run `hardware/kicad_create_board.py`, then `hardware/end_only/create_schematic.py hardware` with KiCad's Python. The second command links the schematic and board references.

**Board:** W5500 Lite / USR-ES1 style, 2×6 pin-compatible module
**PHY/MAC:** Microchip LAN8651B, 32-VQFN
**Scope:** hardware only; firmware/ESPHome integration is deferred.

**CAD status (2026-11-27):** Both variants have editable KiCad files and prototype fabrication exports. The power addon variant has a clean ERC, DRC, and schematic comparison. First article validation remains pending.

## Mechanical interface

The replacement uses two 1×6 male headers to match the W5500 Lite host socket. The matching USR-ES1 drawing gives a 23 × 25 mm PCB outline, 2.54 mm pin pitch, and 20.32 mm row spacing. Prototype A preserves the header coordinates and adds a 10 mm extension at the T1S connector end. The 23 mm wide power addon joins the main module through a narrow breakaway neck with the two T1S conductors carried by an external harness between J12 and J10. Verify the fit and breakaway on a first article.

View from the component side, with the T1S connector at the bottom:

- **Left header J1, top to bottom:** GND, GND, MOSI, SCLK, CS, INT.
- **Right header J2, top to bottom:** GND, 3V3, 3V3, NC, RESET, MISO.

| Host pad | LAN8651B net | Direction from ESP32 | Notes |
|---|---|---|---|
| J1.1, J1.2, J2.1 | GND | — | All connected to ground plane |
| J1.3 | SDI | ESP32 → module | MOSI |
| J1.4 | SCLK | ESP32 → module | SPI clock |
| J1.5 | CS_N | ESP32 → module | Active low; 10 kΩ pull-up |
| J1.6 | IRQ_N | Module → ESP32 | Active low; pull-up optional |
| J2.2, J2.3 | +3V3 | ESP32 → module | Both pads connected to 3.3 V |
| J2.4 | NC | — | No connect |
| J2.5 | RESET_N | ESP32 → module | Active low; 10 kΩ pull-up |
| J2.6 | SDO | Module → ESP32 | MISO |

## Electrical design

### U1: LAN8651B MAC-PHY

Use the Microchip **LAN8651B** no-sleep reference schematic as the MAC-PHY baseline. LAN8651 is selected over LAN8650 because it integrates the regulator, so the module needs no external 1.8 V rail. It still uses the existing 3.3 V host supply. Pin mapping follows the LAN8651B data sheet: pin 4 TEST is tied to 3V3, pins 6 and 15 are DNC and remain floating, pin 16 DIOB0 is tied to GND because it is unused, and pin 21 is CCOMP with 4.7 µF to GND.

Host and support nets:

- `SDI`, `SDO`, `SCLK`, `CS_N`, `IRQ_N`, `RESET_N` map directly to the corresponding header pads above.
- `TEST` strap, `WAKE_IN`, `INH`, `WAKE_OUT`, and unused `DIO*` pins follow Microchip's LAN8651 no-sleep guidance. TEST is tied to VDDP/3V3, WAKE_IN is held low, INH and WAKE_OUT are left unconnected, unused DIO pins 14, 16, 18, 19, 20, 22, and 23 are tied directly to GND, and DNC pins 6 and 15 remain floating.
- VSS pins 2, 3, 5, and the exposed pad connect to GND. KiCad treats them as power inputs and checks them against the GND power flag.
- The current placement includes four exposed-pad ground vias and an inner-1 ground plane. Confirm the via tenting/paste strategy with the fabricator before assembly; these vias sit inside the exposed-pad solder area.

### Clock, bias, and power

- Y1 is an Abracon ABM8G-25.000MHZ-D4Y-T, rated at 25 MHz and 10 pF load. Case pins 2 and 4 connect to GND. C1 and C2 are 12 pF C0G, which gives a nominal 10 pF effective load with 4 pF of stray capacitance. Check oscillator startup and loaded frequency on the first assembled board. [Abracon part and package specifications](https://abracon.com/parametric/crystals/ABM8G-25.000MHZ-D4Y-T)
- 12.4 kΩ, 1% RBIAS resistor to ground.
- CCOMP: 4.7 µF to ground, LAN8651 only.
- VDDP pin 7 uses C5/C6, pin 17 uses C15/C16, VDDAU pin 25 uses C8/C9, and VDDA pin 29 uses C17/C18. Each pair has 100 nF and 10 nF on the underside and a supply via at the pin breakout. The capacitors have separate ground vias, including two of the existing exposed-pad vias for C17 and C18. C4 is the 3.3 V bulk capacitor. C7 is the analog bulk capacitor on the device side of FB1. [Microchip LAN8650/1 reference schematics](https://onlinedocs.microchip.com/oxy/GUID-7A87AF7C-8456-416F-A89B-41F172C54117-en-US-10/GUID-5C89BCB7-35EE-4948-AF4E-D0FB9DE12E39.html)
- The host supplies the LAN8651 interface from 3V3/GND. The T1S pair can also carry nominal 24 V DC for the addon. The interface still uses the host supply. C10/C11 block bus DC from the PHY. C12 blocks DC through the selectable termination resistor. No shunt decoupling capacitors are placed across the bus or from either bus conductor to local GND.
### Addon power and protection

- J4 and J5 form the inline trunk (`ADDON_P` and `ADDON_N`). At J12 it branches to the removable main-board link and to L2/L3, a pair of adjacent identical 47 µH inductors. They feed the CDBHM160L-HF Schottky bridge. Use inductors from the same lot for first articles and check their match, loaded inductance and link performance. [Coilcraft part data](https://www.coilcraft.com/en-us/products/power/shielded-inductors/ferrite-drum/lps/lps4018/lps4018-473/) · [Microchip AN1848](https://www.microchip.com/en-us/application-notes/an1848)
- U2 (TPS26624) has a nominal 300 mA current-limit setting for the 250 mA extraction target. R7–R9 set a rectified-input window of roughly 18 V rising undervoltage and 30 V overvoltage. C19 sets a controlled startup ramp. An overload or thermal fault can latch U2 off. Remove bus power to reset it. C13 (1 µF, 100 V X7R) sits at its input and C14 (10 µF, 50 V) at its output. [TI TPS2662x datasheet](https://www.ti.com/lit/ds/symlink/tps2662.pdf)
- D4 and D5 are SMAJ28A TVS diodes on the bridge output and protected rail respectively. Their 28 V working standoff supports the prototype assumption of 24 V nominal and 26.4 V maximum continuous bus voltage. Use a floating injector with a source current limit to protect the trunk, bridge and D4 upstream of U2. Keep the addon’s output return separate from the main board’s host GND, including any paths through earthed USB or instruments. [SMAJ datasheet](https://www.littelfuse.com/assetdocs/tvs-diodes-smaj-datasheet?assetguid=13c2a823-03b8-4d1f-9ddc-9b44670aed9d)
- J8 uses pin 1 VIN, pin 2 return, and pin 3 VOUT. The buck input is tied to the protected rail. Use a module that operates across the measured protected input range and tolerates at least 50 V transient input, including wiring overshoot above the TVS data-sheet clamp voltage. Check its required local capacitance. J15 connects pin 2 (`DC_OUT`) to pin 1 (protected raw DC) or pin 3 (buck VOUT). J6 and J13 put selected positive on pin 1 and return on pin 2. The raw rail varies with the bus voltage and wiring and bridge losses. Verify startup, load voltage, temperature and current limiting on the first article.

### 10BASE-T1S bus interface

At U1's `TRXP` and `TRXN` pins, C10 and C11 are 100 nF, 100 V series coupling capacitors. The main pair stays on the front copper through the coupling capacitors, choke, in-line ESD pads and J10 to J3. The copper pours have a cutout under the bus section. The addon trunk uses an adjacent pair on the bottom through the center of the addon and changes layers at the facing J5 connector to preserve P/N pin order. The `T1S MDI` net class identifies these pairs in KiCad. Have the fabricator review the actual stackup against the 100 Ω differential target. The current geometry has no measured impedance result. [Microchip AN6174](https://www.microchip.com/en-us/application-notes/an6174)

The front-layer pair runs parallel through the J10 annular rings and fans out to accommodate the pad spacing at the PHY, choke, ESD suppressors and screw terminal. Both crystal traces stay on the front and run directly from U1 to Y1 in about 4.4 and 5.1 mm.

### Drop length budget

Use **100 mm maximum from the physical T-junction to the LAN8651 pins** as the project installation budget. Count the external cable, any jumper leads, connectors and PCB path. Microchip AN1718 gives the 10 cm limit from the mixing segment to the MDI connector. The project’s budget also includes the PCB path to the PHY, where AN6174 defines the layout stub. [AN1718](https://www.microchip.com/en-us/application-notes/an1718) · [AN6174 layout recommendations](https://onlinedocs.microchip.com/oxy/GUID-2DCA3E6A-13AB-4E10-B0FD-03E552AD0268-en-US-2/GUID-8CD90805-8F20-43A4-A6DF-B93459F8B2A1.html)

| Drop connection | Longest PCB copper path to U1 | External drop cable target |
| --- | ---: | ---: |
| External T-junction to J3, main board only | Approximately 15 mm | ≤80 mm |
| J4/J5 used as main-bus in/out, with J12 as the local branch | J12/J10 harness plus main-board path | Keep J4/J5 inline and size the harness to keep the installed branch within 100 mm |

If the addon also sits on a drop cable from an external T-junction, include that cable, the addon traces, and the J12-to-J10 harness in the same 100 mm budget.

R5 provides **100 Ω differential end termination** in series with C12, a 100 nF, 100 V DC-blocking capacitor. J17 closes this branch when pins 1–2 are shunted. Pin 3 is electrically open and provides a parking position. AN1718 describes split termination and common-mode options for systems that require them. [Microchip AN1718](https://www.microchip.com/en-us/application-notes/an1718)

The connector ESD suppressors D1/D2 are rated for 50 V DC, above the stated 24 V bus voltage. Keep the maximum steady bus voltage, including supply tolerance, below that rating. The bus and output terminals are not surge-protected power inputs; validate the injector, cable, transients, and ESD protection for the actual installation. The interface itself remains powered from the host header. The discrete inductor extraction branch is application-specific and needs bench validation for data integrity, heating, and output voltage before use.

Reserve footprints for the remaining Microchip AN1718 bus interface network:

- Low-capacitance ESD protection adjacent to the connector.
- Optional common-mode choke footprint, with 0 Ω bypass footprints so it can be omitted during EMC tuning.
- Optional 10 kΩ common-mode damping resistors.
- **Bus-end termination.** C12 (100 nF, 100 V) and R5 (100 Ω, 1%) are in series across the pair. Set J17 to 1–2 at each physical end of the segment.

Per Microchip's layout guide, place the ESD parts at the connector, keep the PHY-to-connector pair short and matched, and minimize ground copper under the common-mode choke. Termination and protection parts should be selected against the cable, surge, ESD, and EMC requirements of the final installation.

## Initial placement concept

- Put the two header rows at the existing W5500 Lite locations.
- Place U1 near the lower center of the board, near the T1S connector.
- Keep the crystal, RBIAS, and supply bypass components next to their U1 pins.
- Arrange the coupling caps, optional CMC/bypass, ESD, and termination between U1 and the T1S connector in the order shown by the Microchip BIN reference.
- Put SPI pull-ups and test pads in the remaining space. Keep host SPI traces away from the bus pair where possible.

A top-view zone drawing is in `W5500_Lite_T1S_layout.svg`. It is a placement concept, not routed CAD.

## Parts list for schematic capture

| Ref | Part/value | Footprint intent | Population |
|---|---|---|---|
| U1 | LAN8651B, 32-VQFN | 32-VQFN, exposed pad | Fit |
| Y1 | Abracon ABM8G-25.000MHZ-D4Y-T, 25 MHz, 10 pF CL | 3225 4-SMD | Fit; prototype candidate |
| R4 / R_BIAS | Yageo RC0603FR-0712K4L, 12.4 kΩ, 1% | 0603 | Fit |
| R1, R2, R3 | Yageo RC0603FR-0710KL, 10 kΩ, 1% | 0603 | CS_N, RESET_N, IRQ_N pull-ups |
| R_IRQ | 10 kΩ | 0603 | Optional |
| C_COMP | 4.7 µF | 0805, per datasheet voltage and derating | Fit |
| C1, C2 | 12 pF, 50 V, C0G | 0402 | Fit for prototype clock testing |
| C3 | 4.7 µF, 16 V, X7R, low ESR | 0805 | CCOMP |
| C4, C7 | 10 µF, 16 V, X7R | 0805 | 3.3 V and filtered analog bulk |
| C5, C8, C15, C17 | 100 nF, 16 V, X7R | 0402 | Local bypass |
| C6, C9, C16, C18 | 10 nF, 16 V, X7R | 0402 | Local bypass |
| FB1 | Würth 742792641, 300 Ω at 100 MHz | 0603 | Fit in series with the VDDA rail |
| C10, C11 | TDK C1608X7S2A104M080AE, 100 nF, 100 V, X7S | 0603 | PHY AC coupling |
| C12 | Murata GRM188R72A104MA35D, 100 nF, 100 V, X7R | 0603 | Fit; series DC block for R_TERM |
| D1, D2 | Panasonic EZAEG3W11AV, 50 V rated ESD suppressor | 0603 | Fit; verify bus transients stay within rating |
| L_CMC | Common-mode choke | 4-pad SMD | Optional / tune |
| R_CM1, R_CM2 | 10 kΩ | 1206 | Optional / tune |
| R5 / R_TERM | Yageo RC1206FR-07100RL, 100 Ω, 1%, 0.25 W | 1206 | Fit on all boards. AC-coupled through C12, switched by J17 |
| J3–J6 | Phoenix Contact 1984617, PT 1,5/2-3,5-H, 2-position 3.5 mm pitch | Through-hole screw terminal | T1S bus, T1S in, T1S through and DC out respectively |
| J8 | 3-pin female socket for buck module | 2.54 mm lead pitch, through-hole | 1=VIN, 2=GND, 3=VOUT; confirm module pinout and voltage range |
| J10–J13 | 2-pin male bench headers | 2.54 mm pitch, through-hole | J3–J6 equivalents, respectively |
| J15 | 3-pin male header and one 2-pin shunt | 2.54 mm pitch, through-hole | 1–2 filtered DC, 2–3 buck output |
| J17 | 3-pin male header and one 2-pin shunt | 2.54 mm pitch, through-hole | 1–2 termination on, 2–3 parked/off |
| J16 | 2-pin male bench header | 2.54 mm pitch, through-hole | 1 GND, 2 host 3.3 V |
| L2, L3 | Coilcraft LPS4018-473MRC, 47 µH | 4 × 4 mm shielded SMD | Use an identical pair and check match and heating under load |
| D3 | Comchip CDBHM160L-HF Schottky bridge | MBS, 60 V, 1 A | Optional power extraction |
| U2 | TPS26624DRCR | VSON-10, exposed pad | eFuse with controlled ramp, overvoltage cutoff and latch-off |
| D4, D5 | SMAJ28A | SMA | Input and output TVS clamps |
| R7–R10 | 715 kΩ, 20 kΩ, 30.1 kΩ, 22.1 kΩ, all 1% | 0402 | Input voltage window and current limit |
| C13, C14, C19 | 1 µF 100 V X7R, 10 µF 50 V, 10 nF 50 V X7R | 1206, 1210, 0402 | Input and output filtering and eFuse ramp |
| J1, J2 | 1×6 male headers | 2.54 mm pitch | Fit, host-compatible |
| TP* | Signal test pads | Small round pads | Fit |

## Open hardware checks before fabrication

1. Confirm the preserved 20.32 mm row spacing, 2.54 mm pitch, pad-1 orientation, and insertion depth against the controller socket. Check the terminal, bench header, and buck module fit in the enclosure. If the extra ports are not needed, snap off the perforated tab along its neck.
2. Choose the T1S terminal part from the available panel opening and wire gauge; verify it does not interfere with the ESP32 board or enclosure.
3. Decide which modules will be the physical ends of each T1S segment; only those receive edge termination.
4. This prototype is intended to tolerate a nominal 24 V differential bus and is not powered from it. Microchip notes there is no standardized PoDL solution for 10BASE-T1S multidrop mixing segments; treat the bus power scheme as application-specific. Verify the source's maximum DC voltage, current limit, cable, node count, segment length, and ESD/surge environment before freezing protection parts. Current stack intent is signal/top pour, inner-1 GND, inner-2 3V3, bottom signals; review impedance and return paths before release.
5. The schematic and PCB pass KiCad's electrical, layout, connectivity, and schematic parity checks. Review connector and regulator module clearance in the actual enclosure. Validate data integrity, temperature, and loaded output on the first assembly.

## References

- Microchip LAN8650/1 datasheet and reference schematics: https://ww1.microchip.com/downloads/aemDocuments/documents/AIS/ProductDocuments/DataSheets/LAN8650-1-Data-Sheet-60001734.pdf
- Microchip AN1718, LAN86xx BIN reference design: https://www.microchip.com/en-us/application-notes/an1718
- Microchip AN1848, PoDL in 10BASE-T1S systems: https://onlinedocs.microchip.com/oxy/GUID-EE625E6A-B59C-4CC5-A378-0E964C859B33-en-US-7/GUID-048C1919-D515-4927-8F56-3522793B0CE3.html
- Comchip CDBHM Schottky bridge datasheet: https://www.comchiptech.com/admin/files/product/CDBHM120L-HF%20Thru.%20CDBHM1100L-HF%20RevD.pdf
- Murata 100 nF 100 V X7R capacitor references: https://search.murata.co.jp/Ceramy/image/img/A01X/G101/ENG/GRM188R72A104MA35-01A.pdf and https://www.murata.com/-/media/webrenewal/tool/library/common-pdf/dynamic-model/component-list-d-mlcc-2506.ashx?cvid=20250805040419000000&la=en-us
- D1 and D2 use the non-polar Panasonic EZAEG3W11AV suppressor (50 V rated). Pad 1 connects to the respective bus line and pad 2 to host GND. The pad numbers do not indicate polarity. [Panasonic datasheet](https://industrial.panasonic.com/cdbs/www-data/pdf/AWD0000/AWD0000C26.pdf)
- Microchip LAN8650/1 data sheet, Section 8.7 reference schematics: https://ww1.microchip.com/downloads/aemDocuments/documents/AIS/ProductDocuments/DataSheets/LAN8650-1-Data-Sheet-60001734.pdf
- Microchip LAN8650/1 hardware design checklist: https://ww1.microchip.com/downloads/aemDocuments/documents/AIS/ProductDocuments/UserGuides/LAN8650-1-Hardware-Design-Checklist-UG-60001746.pdf
- USR-ES1/W5500 Lite dimensions: https://www.pusr.com/download/datasheet/USR-ES1_datasheet.pdf
- Abracon ABM8G-25.000MHZ-D4Y-T crystal specifications: https://abracon.com/parametric/crystals/ABM8G-25.000MHZ-D4Y-T
- [Würth 742792641 datasheet](https://www.we-online.com/components/products/datasheet/742792641.pdf)
- W5500 Lite reference photo: [BerryBase MO-W5500 product listing](https://www.berrybase.de/en/w5500-spi-ethernet-module)
