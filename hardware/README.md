# T1S plug-in interface — hardware design

## Power addon prototype files

The joined 23 × 71 mm board uses four copper layers. The 23 × 33 mm addon body is shorter than the 23 × 35 mm main PCB. The 3 mm neck has six 0.6 mm nonplated perforations with a clear center corridor for the T1S pair. The addon is 34.5 mm long measured from the snap line. Confirm the snap-off geometry with the board shop.

- [Editable KiCad project](T1S_W5500_Lite.kicad_pro) · [schematic](T1S_W5500_Lite.kicad_sch) · [visual schematic](kicad/T1S_W5500_Lite.svg)
- [Bare PCB Gerber and drill ZIP](T1S_W5500_Lite_bare_PCB.zip), [CAD bill of materials](bom.csv), and [placement data](assembly/positions.csv)
- [Electrical rule check](erc.json) and [PCB checks and schematic comparison](drc.json)

For a segment-end module, fit R5 on the bottom. The default BOM leaves it unpopulated. J15 selects the DC source at J6 and its bench header J13. Use one 2-pin shunt on 1–2 for the filtered bus rail or on 2–3 for the buck module fitted in J8. Change the shunt with power disconnected. The 250 mA target applies to the extraction branch. Check output voltage, temperature, and T1S communication on a first article. The LAN8651 bypass layout uses the shared capacitor banks described below. The archived [Prototype A](end_only/prototype/README.md) uses dedicated local bypass pairs and has no addon.

### Through-hole assembly

- Install J1 and J2 on the bottom with the long pins facing the ESP socket. Pin spacing, hole positions, and pin assignments match the preceding layout.
- Install J3–J6, J8, J15, and the optional 2.54 mm headers J10–J13 and J16 on the top. The SMD placement file lists the addon’s R6, C13, and C14 and the main board’s small bypass components on the bottom.
- J10 parallels J3, J11 parallels J4, J12 parallels J5, and J13 parallels J6. Both pins match their terminal's numbering and carry the same voltage.
- J16 exposes the host supply on the main board. Its labeled pins are 1 (`GND`) and 2 (`3V3`).
- J5 faces J3 across the breakaway so a cable can link the two terminals after separation. J4 aligns with J5 at the far end, and J6 faces left. The J8 socket runs along the left edge. Check the buck module’s installed body clearance separately from the socket footprint.

To regenerate the sidecar from the repository root, run `hardware/kicad_create_board.py`, then `hardware/end_only/create_schematic.py hardware` with KiCad's Python. The second command links the schematic and board references.

**Board:** W5500 Lite / USR-ES1 style, 2×6 pin-compatible module
**PHY/MAC:** Microchip LAN8651B, 32-VQFN
**Scope:** hardware only; firmware/ESPHome integration is deferred.

**CAD status (2026-11-26):** Both variants have editable KiCad files and prototype fabrication exports. The power addon variant has a clean ERC, DRC, and schematic comparison. First article validation remains pending.

## Mechanical interface

The replacement uses two 1×6 male headers to match the W5500 Lite host socket. The matching USR-ES1 drawing gives a 23 × 25 mm PCB outline, 2.54 mm pin pitch, and 20.32 mm row spacing. Prototype A preserves the header coordinates and adds a 10 mm extension at the T1S connector end. The 23 mm wide power addon joins the main module through a narrow breakaway neck with only the two T1S bus rails crossing it. Verify the fit and breakaway on a first article.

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
- VSS pins 2, 3, 5, and the exposed pad connect to GND. WAKE_IN pin 32 is also held at GND for no-sleep operation. Pins 6 and 15 are DNC and must remain unconnected.
- The current placement includes four exposed-pad ground vias and an inner-1 ground plane. Confirm the via tenting/paste strategy with the fabricator before assembly; these vias sit inside the exposed-pad solder area.

### Clock, bias, and power

- 25 MHz crystal at XTI/XTO. The end-only prototype uses Abracon ABM8G-25.000MHZ-D4Y-T (10 pF CL, 60 Ω ESR, -40 to +85°C) with 15 pF C0G load capacitors as a first-build candidate. Microchip gives `CL = Cx/2 + Cstray`, with Cstray usually 2–5 pF; at 15 pF this estimates CL = 9.5–12.5 pF. Confirm oscillator startup margin and loaded frequency on assembled boards before freezing the clock BOM.
- 12.4 kΩ, 1% RBIAS resistor to ground.
- CCOMP: 4.7 µF to ground, LAN8651 only.
- VDDP pins 7 and 17 each need local 0.1 µF and 0.01 µF capacitors; prioritize the 0.01 µF closest to its pin and give each capacitor dedicated power and ground vias. The current placement does not yet provide two local pairs. Add 10 µF bulk on the 3V3 rail. With sleep/wake unused, tie VDDAU (pin 25) to the same VDDA rail (pin 29); decouple each power pin as directed by Microchip. If a ferrite bead is fitted for VDDA, put its 10 µF bulk capacitor on the device side. CCOMP is 4.7 µF to GND.
- The host supplies the LAN8651 interface from 3V3/GND. The T1S pair also carries nominal 24 V DC, and optional J4 passes that same pair to a separate terminal; it does not power the interface. C10/C11 block bus DC from the PHY. C12 blocks DC through the selectable termination resistor. No shunt decoupling capacitors are placed across the bus or from either bus conductor to local GND.
- J5 (`T1S THROUGH`, toward J3) and J4 (`T1S IN`, far end) parallel main-board connector J3. Pin 1 is `T1S_P` and pin 2 is `T1S_N` on all three bus terminals. Two 100 µH inductors feed a CDBHM160L-HF Schottky bridge. R6 (4.7 Ω, 1 W) and C13/C14 (1 µF and 10 µF, 50 V) filter the unregulated rail. At the 250 mA target, R6 dissipates about 0.29 W and the filtered rail is estimated at roughly 21–22 V before wiring losses. Provide current limiting at the source and verify loaded output on the prototype.
- J8 accepts a pin-compatible buck converter with pin 1 VIN, pin 2 GND, and pin 3 VOUT. Its VIN is always wired to the filtered rail. J15 connects pin 2 (`DC_OUT`) to either pin 1 (filtered DC) or pin 3 (buck VOUT). J6 and J13 put selected positive on pin 1 and common return on pin 2. Confirm the selected buck accepts the actual input range and is stable with its required local capacitance.

### 10BASE-T1S bus interface

At U1's `TRXP` and `TRXN` pins, C10 and C11 are 100 nF, 100 V series coupling capacitors. The main pair stays on the front copper through the coupling capacitors, choke, in-line ESD pads and J10 to J3. The copper pours have a cutout under the bus section. The addon trunk runs on the bottom through the breakaway, with short inner-layer branches to preserve J5’s facing pin order. The `T1S MDI` net class identifies these pairs in KiCad. Have the fabricator review the actual stackup against the 100 Ω differential target. The current geometry has no measured impedance result. [Microchip AN6174](https://www.microchip.com/en-us/application-notes/an6174)

The CAD copper-length difference is 0.09 mm from U1 to J3 and under 0.01 mm on the J3-to-J4 trunk. Both crystal traces stay on the front and run directly from U1 to Y1 in about 4.4 and 5.1 mm.

### Drop length budget

Use **100 mm maximum from the physical T-junction to the LAN8651 pins** as the project installation budget. Count the external cable, any jumper leads, connectors and PCB path. Microchip AN1718 gives the 10 cm limit from the mixing segment to the MDI connector. The project’s budget also includes the PCB path to the PHY, where AN6174 defines the layout stub. [AN1718](https://www.microchip.com/en-us/application-notes/an1718) · [AN6174 layout recommendations](https://onlinedocs.microchip.com/oxy/GUID-2DCA3E6A-13AB-4E10-B0FD-03E552AD0268-en-US-2/GUID-8CD90805-8F20-43A4-A6DF-B93459F8B2A1.html)

| Drop connection | Longest PCB copper path to U1 | External drop cable target |
| --- | ---: | ---: |
| External T-junction to J3, main board only | 14.7 mm | ≤80 mm |
| External T-junction to J4, addon attached | 53.8 mm | ≤40 mm |
| J4/J5 used as the main-bus in/out connection | 35.0 mm from the J12 PCB branch | Keep the trunk connections inline |

The cable targets leave a few millimetres for connector and component paths. Check the actual installed path if the addon is separated and reconnected with a jumper. The PCB figures are CAD copper lengths.

R5 provides **100 Ω differential end termination** in series with C12, a 100 nF, 100 V DC-blocking capacitor. Populate R5 only for a physical segment end. The single-resistor implementation is a simplified differential termination. AN1718 describes split termination and common-mode options for systems that require them. [Microchip AN1718](https://www.microchip.com/en-us/application-notes/an1718)

The connector ESD suppressors D1/D2 are rated for 50 V DC, above the stated 24 V bus voltage. Keep the maximum steady bus voltage, including supply tolerance, below that rating. The bus and output terminals are not surge-protected power inputs; validate the injector, cable, transients, and ESD protection for the actual installation. The interface itself remains powered from the host header. The discrete inductor extraction branch is application-specific and needs bench validation for data integrity, heating, and output voltage before use.

Reserve footprints for the remaining Microchip AN1718 bus interface network:

- Low-capacitance ESD protection adjacent to the connector.
- Optional common-mode choke footprint, with 0 Ω bypass footprints so it can be omitted during EMC tuning.
- Optional 10 kΩ common-mode damping resistors.
- **Bus-end termination.** C12 (100 nF, 100 V) and R5 (100 Ω, 1%) are in series across the pair. Use the R5 population option at the two physical ends of a segment.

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
| C1, C2 | Murata GRM1555C1H150JA01, 15 pF C0G, 50 V, 0402 | 0402 | Fit; prototype candidate, confirm loaded frequency |
| C_PWR | Reference-schematic 10 µF/0.1 µF/0.01 µF network | 0402–0805 | Fit as shown in LAN8651 reference |
| FB1 | Ferrite bead, optional | 0603 | DNP initially unless needed by reference/layout |
| C10, C11 | TDK C1608X7S2A104M080AE, 100 nF, 100 V, X7S | 0603 | PHY AC coupling |
| C12 | Murata GRM188R72A104MA35D, 100 nF, 100 V, X7R | 0603 | Fit; series DC block for R_TERM |
| D1, D2 | Panasonic EZAEG3W11AV, 50 V rated ESD suppressor | 0603 | Fit; verify bus transients stay within rating |
| L_CMC | Common-mode choke | 4-pad SMD | Optional / tune |
| R_CM1, R_CM2 | 10 kΩ | 1206 | Optional / tune |
| R5 / R_TERM | Yageo RC1206FR-07100RL, 100 Ω, 1%, 0.25 W | 1206 | End nodes only; AC-coupled through C12 |
| J3 | Phoenix Contact 1984617, PT 1,5/2-3,5-H, 2-position 3.5 mm pitch | Through-hole | Fit; confirm enclosure |
| J4 | 2-pin pluggable terminal block | 3.5 mm pitch, low profile | Optional T1S IN on snap-off tab |
| J5 | 2-pin pluggable terminal block | 3.5 mm pitch, low profile | Optional T1S THROUGH on snap-off tab |
| J6 | 2-pin pluggable terminal block | 3.5 mm pitch, low profile | Selects filtered or regulated DC through J15 |
| J8 | 3-pin female socket for buck module | 2.54 mm lead pitch, through-hole | 1=VIN, 2=GND, 3=VOUT; confirm module pinout and voltage range |
| J10–J13 | 2-pin male bench headers | 2.54 mm pitch, through-hole | J3–J6 equivalents, respectively |
| J15 | 3-pin male header and one 2-pin shunt | 2.54 mm pitch, through-hole | 1–2 filtered DC, 2–3 buck output |
| J16 | 2-pin male bench header | 2.54 mm pitch, through-hole | 1 GND, 2 host 3.3 V |
| L2, L3 | TDK CLF6045NIT-101M-D, 100 µH | 6.3 × 6.0 mm shielded SMD | Optional power extraction; confirm sourcing and thermal behavior |
| D3 | Comchip CDBHM160L-HF Schottky bridge | MBS, 60 V, 1 A | Optional power extraction |
| R6 | 4.7 Ω, 1 W | 2010 / 5025 metric | Series output resistor; dissipates about 0.29 W at 250 mA |
| C13, C14 | 1 µF + 10 µF, 50 V | 1206 + 1210 | Output filter capacitors |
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
- TDK CLF6045NI 100 µH inductor datasheet: https://www.tdk-electronics.tdk.com/inf/30/ds/CLF6045NI-D.pdf
- Comchip CDBHM Schottky bridge datasheet: https://www.comchiptech.com/admin/files/product/CDBHM120L-HF%20Thru.%20CDBHM1100L-HF%20RevD.pdf
- Murata 100 nF 100 V X7R capacitor references: https://search.murata.co.jp/Ceramy/image/img/A01X/G101/ENG/GRM188R72A104MA35-01A.pdf and https://www.murata.com/-/media/webrenewal/tool/library/common-pdf/dynamic-model/component-list-d-mlcc-2506.ashx?cvid=20250805040419000000&la=en-us
- Panasonic EZA-EG3W11AV ESD suppressor, 50 V rating: https://na.industrial.panasonic.com/products/circuit-protection/non-linear-resistors/lineup/esd-suppressor/series/70466
- Microchip LAN8650/1 data sheet, Section 8.7 reference schematics: https://ww1.microchip.com/downloads/aemDocuments/documents/AIS/ProductDocuments/DataSheets/LAN8650-1-Data-Sheet-60001734.pdf
- Microchip LAN8650/1 hardware design checklist: https://ww1.microchip.com/downloads/aemDocuments/documents/AIS/ProductDocuments/UserGuides/LAN8650-1-Hardware-Design-Checklist-UG-60001746.pdf
- USR-ES1/W5500 Lite dimensions: https://www.pusr.com/download/datasheet/USR-ES1_datasheet.pdf
- Abracon ABM8G-25.000MHZ-D4Y-T crystal specifications: https://abracon.com/parametric/crystals/ABM8G-25.000MHZ-D4Y-T
- Murata 15 pF C0G capacitor part list: https://www.murata.com/-/media/webrenewal/tool/library/common-pdf/static-model/component-list-s-mlcc-2608.ashx?cvid=20261106010000000000&la=en-us
- W5500 Lite reference photo: [BerryBase MO-W5500 product listing](https://www.berrybase.de/en/w5500-spi-ethernet-module)
