# Pin-compatible 10BASE-T1S interface for ESPHome

**Prototype A release** — see [the first batch files and ordering notes](hardware/end_only/prototype/README.md). The design history below describes the initial design.

**Status:** The 23 mm wide breakaway power addon variant has a routed PCB, linked schematic, and prototype fabrication exports in [hardware/](hardware/README.md). KiCad reports zero ERC and DRC violations, zero unconnected items, and zero differences between schematic and PCB connectivity. Only the two T1S rails cross the breakaway neck. The 23 × 35 mm connector-end-only variant is separately available as [Prototype A](hardware/end_only/prototype/README.md). ESPHome integration is deferred.
**Target:** W5500 Lite module shown in the user's photos (BerryBase MO-W5500 family).
**Proposed controller:** Microchip LAN8651 (10BASE-T1S MAC-PHY with integrated LDO).

## Design intent

Create a small plug-in module that occupies the W5500 module socket on existing ESP32 controller boards and reuses the existing SPI, reset, interrupt, 3.3 V, and ground connections. Replace the RJ45 connector with a two-wire 10BASE-T1S bus connector. Preserve the host-facing signal names and pad positions so existing board wiring does not need to change.

This is electrical pin compatibility, not protocol compatibility: ESPHome's `ethernet: type: W5500` driver cannot communicate with LAN8651. The ESPHome firmware must use a LAN865x MAC-PHY driver.

## Host connector mapping (provisional)

The user's photos show a W5500 Lite board with two 1x6 headers and silkscreened signal labels. The BerryBase datasheet still does not publish a dimensioned connector drawing, so the signal order is now confirmed from the module photos, but the mechanical footprint remains provisional.

| Header pin | W5500 Lite silkscreen | T1S module function | Notes |
|---|---|---|---|
| J1.1 | G | GND | Common ground |
| J1.2 | G | GND | Common ground |
| J1.3 | MO | SDI | Host SPI output |
| J1.4 | SCK | SCLK | SPI clock |
| J1.5 | CS | CS_N | Active-low chip select |
| J1.6 | INT | IRQ_N | Active-low interrupt |
| J2.1 | G | GND | Common ground |
| J2.2 | V | 3V3 input | Module power; preserve existing rail |
| J2.3 | V | 3V3 input | Duplicate power pad |
| J2.4 | NC | NC | Leave unconnected |
| J2.5 | RST | RESET_N | LAN8651 reset, active low |
| J2.6 | M | SDO | Host SPI input |

**Observed row order in the photos:** viewed from the component side with the RJ45 jack at the bottom, J1 reads from top (RJ45-away end) toward the jack: `G, G, MO, SCK, CS, INT`; J2 reads `G, V, V, NC, RST, M`. The matching USR-ES1 drawing specifies 2.54 mm pin pitch and 20.32 mm between rows for the same W5500 Lite/USR-ES1 form factor. Confirm these against the controller's socket before committing the footprint; the module's vertical placement/insertion depth also depends on the host enclosure.

## Proposed circuit blocks

1. **LAN8651 MAC-PHY** — use the OPEN Alliance MAC-PHY SPI framing, not W5500 register/socket commands. The LAN8651 accepts the module's 3.3 V supply and avoids the external 1.8 V rail required by the LAN8650.
2. **Reference clock and bias** — use a 25 MHz crystal on XTI/XTO and 12.4 kΩ, 1% RBIAS resistor to ground, following the LAN8651 reference schematic.
3. **Power** — follow Microchip's LAN8651 no-sleep reference circuit for VDDP, VDDA, VDDAU and CCOMP. VDDP pins 7 and 17 each need 0.1 µF and 0.01 µF local bypassing. With sleep/wake unused, tie VDDAU pin 25 to the VDDA pin 29 rail; use the datasheet-recommended local bypassing, 4.7 µF at CCOMP, and place the VDDA 10 µF bulk capacitor after the optional ferrite bead. The W5500 Lite is specified for 3.3 V and a supply capable of at least 200 mA, so check host-rail headroom before use.
4. **T1S line interface** — C10/C11 are 100 nF, 100 V AC-coupling capacitors in series with the PHY pair wires, isolating the PHY from the nominal 24 V differential bus. Route the pair to a two-position field connector with ESD protection near the connector. Use Microchip AN1718's BIN as the layout/electrical baseline.
5. **Selectable bus-end termination** — a 3-pin shunt selects a single 100 Ω, 1% differential resistor in series with C12 (100 nF, 100 V), so the termination does not draw steady current from the powered pair. Pin 1 connects to T1S_P, pin 2 is TERM_SW, and pin 3 is NC/park; the series C12/R5 branch connects to T1S_N. Shunt 1–2 enables termination; 2–3 parks it off. This is a differential-only simplification of Microchip AN1718's two-leg termination; it does not reproduce its common-mode circuit.
6. **Optional power sidecar** — J5 (`T1S THROUGH`, toward the main module) and J4 (`T1S IN`, at the far end) pass the same bus as J3. J6 is a filtered, unregulated output after the series resistor; pin 1 is positive and pin 2 return. J8 is a 3-pin socket for a pin-compatible buck module: 1=VIN, 2=GND, 3=VOUT. Its VIN uses the filtered post-R6 supply. J7 is the separate regulated VOUT/GND terminal. C13/C14 provide bulk filtering; check the selected module's local input/output capacitance requirements. Confirm its pin order, input range, and desired output voltage/current before insertion. R6 limits current/inrush but is not a guaranteed soft-start circuit. The socket has no reverse-polarity or overvoltage protection. Snap off the tab if the extra ports are not needed; check source capacity, wiring, terminal rating, and board copper against the intended load.
7. **Common-mode damping and ESD** — reserve optional 10 kΩ common-mode resistors and a common-mode choke footprint, then select/populate them to suit cable and EMC requirements. Select low-capacitance ESD parts for the bus connector.
8. **Reset/interrupt** — expose LAN8651 RESET_N and IRQ_N on the same host pads used by W5500 RST and INT. Add datasheet-recommended 10 kΩ pull-ups on RESET_N and CS_N; IRQ_N pull-up is optional.
9. **Unused controls** — for a no-sleep module, tie WAKE_IN low, strap TEST as shown in the reference circuit, leave INH/WAKE_OUT unconnected, tie unused DIO pins directly to GND, leave DNC pins 6 and 15 floating, and connect VSS pins 2, 3, 5 and the exposed pad to GND as specified by Microchip.
10. **Bring-up access** — add labeled test pads for 3V3, GND, SDI, SDO, SCLK, CS_N, IRQ_N, RESET_N, crystal, and both T1S pair nets.

## ESPHome firmware path

ESPHome documents W5500 SPI Ethernet support for ESP32, but its current Ethernet component list does not include LAN865x SPI. Espressif maintains an ESP-IDF LAN865x MAC-PHY driver as an external Ethernet driver component. The intended integration is an ESPHome external component that instantiates that MAC-PHY driver and attaches its netif to ESPHome's network layer.

The resulting YAML will need a custom component entry for LAN8651 plus the usual SPI pin assignments; it cannot be a stock W5500-only YAML change. The custom component should expose the SPI host, CS, interrupt, reset, and SPI clock settings and use ESPHome's standard IP, API, OTA, and Ethernet event plumbing.

## Before schematic/PCB release

- Confirm the host socket's orientation, row spacing (provisionally 20.32 mm), pitch (provisionally 2.54 mm), and available insertion depth from the existing controller PCB/enclosure. Confirm J3–J8 and buck-module clearance in the enclosure. J4–J8 are on a perforated sidecar tab that can be snapped off if not needed. The module photos and USR-ES1 mechanical drawing identify the likely W5500 Lite footprint, but the exact BerryBase clone and host socket should be checked before fabrication.
- Confirm every controller's module supply voltage/current headroom and GPIO assignment; the replacement uses the same signals, but board variants may route different ESP32 pins.
- Select connector and protection parts for the actual cable/environment and decide whether each node is at a bus end or a middle drop; the T1S termination arrangement depends on topology.
- The PHY module remains powered from the host 3V3 header, not the T1S pair. The optional sidecar extracts power with discrete inductors and a bridge; this is an application-specific arrangement, not standardized PoDL. Any load shares the bus source and must stay within source, connector, wiring, and PCB copper limits. The ESD suppressors are rated 50 V DC; verify maximum bus voltage and transients remain within rating. Microchip notes that 10BASE-T1S multidrop PoDL has no standardized power scheme, so validate the engineered bus separately.
- Confirm ESPHome release, ESP32 family, and build framework (ESP-IDF versus Arduino). LAN865x driver integration is ESP-IDF-oriented; Arduino-based ESPHome builds may need a different route.
- Build and bench-test an ESPHome external component against the chosen ESPHome/ESP-IDF versions before ordering a batch of interface PCBs.
- Use the files linked from the selected variant's README. The addon and end-only boards have separate Gerber and drill packages.

## References

- BerryBase module listing and specifications: https://www.berrybase.ch/en/w5500-spi-ethernet-module
- BerryBase MO-W5500 datasheet: https://www.berrybase.de/en/product-datasheet/019234a4dbff71a3b2092d2714a8d725/create
- Cirkit W5500 Mini overview and SPI pin descriptions: https://docs.cirkitdesigner.com/component/5078e21b-ecb8-463f-88ea-60f304914ef6/wiznet-w5500-mini-ethernet
- USR-ES1/W5500 Lite dimension drawing: https://www.pusr.com/download/datasheet/USR-ES1_datasheet.pdf
- LAN8650/1 datasheet: https://ww1.microchip.com/downloads/aemDocuments/documents/AIS/ProductDocuments/DataSheets/LAN8650-1-Data-Sheet-60001734.pdf
- Microchip AN1718 BIN reference design: https://www.microchip.com/en-us/application-notes/an1718
- Microchip LAN8650/1 hardware design checklist: https://ww1.microchip.com/downloads/aemDocuments/documents/AIS/ProductDocuments/UserGuides/LAN8650-1-Hardware-Design-Checklist-UG-60001746.pdf
- ESPHome Ethernet component support: https://esphome.io/components/ethernet/
- Espressif LAN865x ESP-IDF driver: https://github.com/espressif/esp-eth-drivers/tree/master/lan865x
