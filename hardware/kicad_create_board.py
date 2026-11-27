import os, math, heapq, pcbnew
from pathlib import Path

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'T1S_W5500_Lite.kicad_pcb')
FPROOT = r'C:\Program Files\KiCad\9.0\share\kicad\footprints'
board = pcbnew.BOARD()
board.SetFileName(OUT)
board.SetCopperLayerCount(4)

def mm(v): return pcbnew.FromMM(float(v))
def pt(x, y): return pcbnew.VECTOR2I(mm(x), mm(y))
def add_net(name):
    local = {
        'PHY_P', 'PHY_N', 'PAIR_P', 'PAIR_N', 'TERM_RES', 'TERM_SW',
        'PWR_AC_P', 'PWR_AC_N', 'RECT_P', 'RBIAS', 'CCOMP',
        'EFUSE_UV', 'EFUSE_OV', 'EFUSE_ILIM', 'EFUSE_SLEW',
    }
    n = pcbnew.NETINFO_ITEM(board, '/' + name if name in local else name)
    board.Add(n)
    return n
nets = {n:add_net(n) for n in [
    'GND','3V3','MOSI','SCLK','CS_N','IRQ_N','RESET_N','MISO',
    'RBIAS','XTI','XTO','CCOMP','VDDA','PHY_P','PHY_N','PAIR_P','PAIR_N','T1S_P','T1S_N','TERM_RES','TERM_SW',
    'ADDON_P','ADDON_N','PWR_AC_P','PWR_AC_N','RECT_P','PWR_OUT_P','PWR_OUT_N',
    'REG_OUT','DC_OUT','EFUSE_UV','EFUSE_OV','EFUSE_ILIM','EFUSE_SLEW'
]}

def load_fp(lib, name):
    project_path = os.path.join(ROOT, 'footprints', lib + '.pretty')
    path = project_path if os.path.isdir(project_path) else os.path.join(FPROOT, lib + '.pretty')
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise RuntimeError('Cannot load footprint ' + lib + ':' + name)
    return fp

def add_fp(ref, value, lib, name, x, y, rot=0, mapping=None, dnp=False):
    # These project footprints move the silkscreen outline off tight edges.
    if ref in ('J1', 'J2', 'J3', 'J4', 'J5', 'J6'):
        lib = 'ModuleParts'
    fp = load_fp(lib, name)
    fp.SetFPIDAsString(f'{lib}:{name}')
    fp.SetReference(ref)
    fp.SetValue(value)
    # Keep the assembly designators on the fabrication/assembly layer. This
    # avoids collisions in the unusually dense 23 mm plug-in envelope.
    fp.Reference().SetLayer(pcbnew.F_Fab)
    fp.Value().SetLayer(pcbnew.F_Fab)
    fp.SetPosition(pt(x,y))
    fp.SetOrientationDegrees(rot)
    if dnp:
        fp.SetDNP(True)
    board.Add(fp)
    if mapping:
        for num, netname in mapping.items():
            matches = [pad for pad in fp.Pads() if pad.GetNumber() == str(num)]
            if not matches: raise RuntimeError('%s missing pad %s' % (ref,num))
            # Some exposed-pad footprints model thermal vias as multiple pads
            # sharing pad number 33; assign the net to all of them.
            for pad in matches:
                pad.SetNet(nets[netname] if netname else None)
    return fp

# Host header coordinates match the USR-ES1/W5500 Lite 23 x 25 mm interface;
# the prototype outline is extended to 23 x 35 mm for the T1S hardware.
J1 = add_fp('J1','Header 1x06 2.54mm','Connector_PinHeader_2.54mm','PinHeader_1x06_P2.54mm_Vertical',1.34,3.50,0,
            {1:'GND',2:'GND',3:'MOSI',4:'SCLK',5:'CS_N',6:'IRQ_N'})
J2 = add_fp('J2','Header 1x06 2.54mm','Connector_PinHeader_2.54mm','PinHeader_1x06_P2.54mm_Vertical',21.66,3.50,0,
            {1:'GND',2:'3V3',3:'3V3',4:None,5:'RESET_N',6:'MISO'})
t1s_terminal_x = 9.75  # Main-board T1S terminal.
J3 = add_fp('J3','PT 1,5/2-3,5-H','TerminalBlock_Phoenix','TerminalBlock_Phoenix_PT-1,5-2-3.5-H_1x02_P3.50mm_Horizontal',t1s_terminal_x,31.50,0,
            {1:'T1S_P',2:'T1S_N'})
# Optional snap-off terminal block. IN and THROUGH are parallel bus ports;
# J15 selects which source appears on the single DC output terminal J6.
J4 = add_fp('J4','PT 1,5/2-3,5-H','TerminalBlock_Phoenix','TerminalBlock_Phoenix_PT-1,5-2-3.5-H_1x02_P3.50mm_Horizontal',9.75,66.00,0,
            {1:'ADDON_P',2:'ADDON_N'})
J5 = add_fp('J5','PT 1,5/2-3,5-H','TerminalBlock_Phoenix','TerminalBlock_Phoenix_PT-1,5-2-3.5-H_1x02_P3.50mm_Horizontal',13.25,43.10,180,
            {1:'ADDON_P',2:'ADDON_N'})
J6 = add_fp('J6','PT 1,5/2-3,5-H','TerminalBlock_Phoenix','TerminalBlock_Phoenix_PT-1,5-2-3.5-H_1x02_P3.50mm_Horizontal',5.00,51.00,270,
            {1:'DC_OUT',2:'PWR_OUT_N'})
J8 = add_fp('J8','Socket 1x03 2.54mm','PowerSplit','Regulator_3Pin_Socket',2.70,64.65,270,
            {1:'PWR_OUT_P',2:'PWR_OUT_N',3:'REG_OUT'})
J15 = add_fp('J15','Header 1x03 2.54mm','Connector_PinHeader_2.54mm',
             'PinHeader_1x03_P2.54mm_Vertical',15.55,52.25,0,
             {1:'PWR_OUT_P',2:'DC_OUT',3:'REG_OUT'})
# The host supply planes feed this bench header directly through its pads.
J16 = add_fp('J16','Header 1x02 2.54mm','Connector_PinHeader_2.54mm',
             'PinHeader_1x02_P2.54mm_Vertical',10.23,2.3,90,
             {1:'GND',2:'3V3'})

# Optional bench headers wired pin-for-pin with the corresponding terminals.
bench_headers = {}
for ref, terminal, x, y, rotation, pair in (
    ('J10', 'J3', 10.23, 26.00, 90, ('T1S_P', 'T1S_N')),
    ('J11', 'J4', 9.40, 60.50, 90, ('ADDON_P', 'ADDON_N')),
    ('J12', 'J5', 10.65, 48.55, 90, ('ADDON_P', 'ADDON_N')),
    ('J13', 'J6', 10.65, 52.25, 0, ('DC_OUT', 'PWR_OUT_N')),
):
    bench_headers[terminal] = add_fp(
        ref, 'Header 1x02 2.54mm', 'Connector_PinHeader_2.54mm',
        'PinHeader_1x02_P2.54mm_Vertical', x, y, rotation,
        {1: pair[0], 2: pair[1]})
J10 = bench_headers['J3']
J17 = add_fp('J17','Header 1x03 2.54mm','Connector_PinHeader_2.54mm',
             'PinHeader_1x03_P2.54mm_Vertical',17.70,23.80,0,
             {1:'TERM_SW',2:'T1S_N',3:None})

def connector_mark(label, x, y, layer=pcbnew.F_SilkS, angle=0):
    marking = pcbnew.PCB_TEXT(board)
    marking.SetText(label)
    marking.SetPosition(pt(x,y))
    marking.SetLayer(layer)
    marking.SetMirrored(layer == pcbnew.B_SilkS)
    marking.SetTextAngle(pcbnew.EDA_ANGLE(angle, pcbnew.DEGREES_T))
    marking.SetTextSize(pt(0.80,0.80))
    marking.SetTextThickness(mm(0.12))
    board.Add(marking)


# Top-side legends identify the connector and key its pins by number.
for label, x, y in (
    ('J3 BUS',18.9,31.35), ('J10 LINK',5.2,26.0), ('1:P  2:N',5.2,27.15),
    ('J16',15.80,0.90), ('GND',7.20,2.3), ('3V3',15.80,2.3),
    ('J4 T1S IN',18.95,64.10), ('1:P  2:N',18.95,65.25),
    ('J5 T1S',4.05,40.65), ('THROUGH',4.05,41.80), ('2:N  1:P',4.05,42.95),
    ('J6 DC OUT',3.80,44.7), ('1:+  2:0V',3.80,45.85),
    ('J12 T1S LINK',4.60,47.05), ('1:P  2:N',4.85,48.20),
    ('J11 IN TEST',3.95,59.50), ('1:P  2:N',10.67,58.60),
    ('J13 DC TEST',5.0,57.45), ('+',12.73,52.25), ('0V',12.73,54.79),
    ('VIN',5.65,62.11), ('GND',5.65,64.65), ('OUT',5.65,67.19),
    ('J15',15.8,48.0),
    ('1:RAW',18.95,66.60), ('2:OUT',18.95,67.95), ('3:REG',18.95,69.30),
):
    connector_mark(label, x, y)
connector_mark('J8 BUCK SOCKET', 7.40, 65.1, angle=90)
connector_mark('TERM', 20.30, 26.15, angle=90)
connector_mark('ON 1-2', 21.50, 26.15, angle=90)

# The bottom has room for a full, pad-adjacent pin legend. In KiCad these
# positions use top-view coordinates and the text is mirrored for viewing below.
for label, x, y in (
    ('J4 T1S IN',11.50,69.55), ('1 P',9.75,67.95), ('2 N',13.25,67.95),
    ('J5 T1S THRU',11.50,39.9), ('1 P',13.25,41.15), ('2 N',9.75,41.15),
    ('J6 DC OUT',4.60,47.80), ('1 +',2.60,51.0), ('2 0V',2.25,54.5),
    ('J8 BUCK',4.50,59.70),
    ('J11 IN TEST',10.67,57.55), ('1 P',9.40,58.85), ('2 N',11.94,58.85),
    ('J12 T1S LINK',9.15,45.3), ('1 P',10.65,46.92), ('2 N',13.19,46.92),
    ('J13 DC TEST',7.60,56.45), ('1 +',8.55,52.25), ('2 0V',8.45,54.79),
    ('J15 SELECT',18.95,39.25), ('1 RAW',19.35,40.45),
    ('2 OUT',19.35,41.60), ('3 REG',19.35,42.75),
):
    connector_mark(label, x, y, pcbnew.B_SilkS)

for label,y in (('VIN',62.11),('GND',64.65),('OUT',67.19)):
    connector_mark(label,0.80,y,pcbnew.B_SilkS,angle=90)

# The host header legend reads from the bottom, where the pins plug into the ESP.
for x, ref, names in ((4.25, 'J1', ('GND','GND','MOSI','SCK','CS','INT')),
                     (19.25, 'J2', ('GND','3V3','3V3','NC','RST','MISO'))):
    for y, label in [(1.85, ref), *[(3.50 + i * 2.54, name) for i, name in enumerate(names)]]:
        if label == 'MISO':
            y += 1.1  # Clear the ferrite and mark the terminal end of this row.
        connector_mark(label, x, y, pcbnew.B_SilkS)

# U1 pin map is from Microchip LAN8651B 32-VQFN datasheet; rotate so TRX pads face the T1S connector.
u1map = {
    1:None,2:'GND',3:'GND',4:'3V3',5:'GND',6:None,7:'3V3',8:'RESET_N',9:'IRQ_N',10:'MISO',11:'CS_N',12:'SCLK',13:'MOSI',
    14:'GND',15:None,16:'GND',17:'3V3',18:'GND',19:'GND',20:'GND',21:'CCOMP',22:'GND',23:'GND',24:None,25:'VDDA',26:'RBIAS',
    27:'XTI',28:'XTO',29:'VDDA',30:'PHY_P',31:'PHY_N',32:'GND',33:'GND'
}
U1=add_fp('U1','LAN8651B MAC-PHY','ModuleParts','LAN8651_LMX_VQFN-32_5x5mm_EP3.4x3.4mm',11.50,11.80,180,u1map)

# Helpers for 2-pad passives and crystal.
def add_r(ref, value, x, y, net1, net2, footprint='R_0603_1608Metric', rot=0, dnp=False):
    return add_fp(ref,value,'Resistor_SMD',footprint,x,y,rot,{1:net1,2:net2},dnp)
def add_c(ref, value, x, y, net1, net2, footprint='C_0603_1608Metric', rot=0, dnp=False):
    return add_fp(ref,value,'Capacitor_SMD',footprint,x,y,rot,{1:net1,2:net2},dnp)

# A matched extraction pair feeds the bridge and protected DC rail.
L2=add_fp('L2','47uH shielded','Inductor_SMD','L_Coilcraft_LPS4018',20.12,48.24,0,{1:'ADDON_P',2:'PWR_AC_P'})
L3=add_fp('L3','47uH shielded','Inductor_SMD','L_Coilcraft_LPS4018',20.12,43.78,0,{1:'ADDON_N',2:'PWR_AC_N'})
D3=add_fp('D3','Schottky bridge 60V 1A','PowerSplit','Bridge_MBS_4Corner',19.50,54.38,180,
          {'N':'PWR_OUT_N','P':'RECT_P','A':'PWR_AC_N','B':'PWR_AC_P'})
C13=add_c('C13','1uF 100V X7R',18.60,59.40,'RECT_P','PWR_OUT_N','C_1206_3216Metric',0)
C14=add_c('C14','10uF 50V',21.00,63.50,'PWR_OUT_P','PWR_OUT_N','C_1210_3225Metric',90)
D4=add_fp('D4','28V TVS','Diode_SMD','D_SMA',20.00,54.55,90,{1:'RECT_P',2:'PWR_OUT_N'})
D5=add_fp('D5','28V TVS','Diode_SMD','D_SMA',6.00,66.80,90,{1:'PWR_OUT_P',2:'PWR_OUT_N'})
for part in (C13,C14,D4,D5):
    part.Flip(part.GetPosition(), pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
U2=add_fp('U2','TPS26624 eFuse','Package_SON','VSON-10-1EP_3x3mm_P0.5mm_EP1.65x2.4mm',19.53,60.35,0,
          {1:'RECT_P',2:'EFUSE_UV',3:'EFUSE_OV',4:None,5:'PWR_OUT_N',6:'PWR_OUT_N',
           7:'EFUSE_ILIM',8:'EFUSE_SLEW',9:None,10:'PWR_OUT_P',11:'PWR_OUT_N'})
R7=add_r('R7','715k 1%',16.05,59.70,'RECT_P','EFUSE_UV','R_0402_1005Metric')
R8=add_r('R8','20k 1%',16.05,60.77,'EFUSE_UV','EFUSE_OV','R_0402_1005Metric')
R9=add_r('R9','30.1k 1%',16.40,61.80,'EFUSE_OV','PWR_OUT_N','R_0402_1005Metric')
R10=add_r('R10','22.1k 1%',22.18,61.20,'EFUSE_ILIM','PWR_OUT_N','R_0402_1005Metric',270)
C19=add_c('C19','10nF 50V X7R',22.18,59.10,'EFUSE_SLEW','PWR_OUT_N','C_0402_1005Metric',90)

# Reset and SPI pulls.
add_r('R1','10k 1%',17.00,5.20,'3V3','CS_N')
add_r('R2','10k 1%',17.00,7.10,'3V3','RESET_N')
add_r('R3','10k 1%',17.00,9.00,'3V3','IRQ_N')
R4=add_r('R4','12.4k 1%',5.40,14.60,'RBIAS','GND',rot=180)

# 25 MHz crystal and load caps.
Y1=add_fp('Y1','25MHz CL 10pF','Crystal','Crystal_SMD_3225-4Pin_3.2x2.5mm',8.65,17.55,270,{1:'XTI',2:'GND',3:'XTO',4:'GND'})
C1=add_c('C1','12pF 50V C0G',5.80,16.15,'XTI','GND','C_0402_1005Metric',180)
C2=add_c('C2','12pF 50V C0G',9.50,20.65,'XTO','GND','C_0402_1005Metric',270)

# LAN8651 reference power decoupling and CCOMP.
add_c('C3','4.7uF 16V X7R',6.80,12.10,'CCOMP','GND','C_0805_2012Metric',90)
add_c('C4','10uF 16V X7R',16.50,16.50,'3V3','GND','C_0805_2012Metric')
C7=add_c('C7','10uF 16V X7R',16.65,8.80,'VDDA','GND','C_0805_2012Metric')
C7.Flip(C7.GetPosition(),pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
FB=add_fp('FB1','300R @ 100MHz','Inductor_SMD','L_0603_1608Metric',19.00,15.50,90,{1:'3V3',2:'VDDA'})
FB.Flip(FB.GetPosition(),pcbnew.FLIP_DIRECTION_TOP_BOTTOM)

# Each row gives the PHY supply pin, its escape via, and the two local
# underside capacitors with their individual ground via locations.
local_bypass = (
    (7,'3V3',(14.90,10.80),(
        ('C5',15.55,10.25,0,(16.85,10.70)),('C6',15.55,11.55,0,(16.85,11.65)))),
    (17,'3V3',(8.55,9.85),(
        ('C15',7.75,9.35,180,(7.25,10.0)),('C16',8.73,8.10,0,(9.88,7.8)))),
    (25,'VDDA',(9.20,14.24),(
        ('C8',8.25,14.55,180,(7.15,14.35)),('C9',8.25,13.35,180,(7.85,13.92)))),
    (29,'VDDA',(11.73,15.31),(
        ('C17',12.87,14.60,180,(12.10,12.40)),('C18',12.87,13.55,180,(12.10,11.20)))),
)

# Flow-through bus interface and a DC-blocked, population-only termination.
C10=add_c('C10','100nF 100V X7S',12.35,17.10,'PHY_P','PAIR_P','C_0603_1608Metric',270)
C11=add_c('C11','100nF 100V X7S',13.91,17.10,'PHY_N','PAIR_N','C_0603_1608Metric',270)
L1=add_fp('L1','10BASE-T1S choke','Filter','CMC_TDK_ACT1210D_3.2x2.5mm',13.13,20.65,90,
          {1:'T1S_P',2:'T1S_N',3:'PAIR_N',4:'PAIR_P'})
D1=add_fp('D1','ESD suppressor 50V','Diode_SMD','D_0603_1608Metric',10.6625,23.45,180,{1:'T1S_P',2:'GND'})
D2=add_fp('D2','ESD suppressor 50V','Diode_SMD','D_0603_1608Metric',13.9375,23.45,0,{1:'T1S_N',2:'GND'})
R5=add_r('R5','100R 1% 0.25W',13.60,28.70,'TERM_RES','TERM_SW','R_1206_3216Metric')
C12=add_c('C12','100nF 100V X7R',9.35,28.70,'T1S_P','TERM_RES','C_0603_1608Metric')
for part in (R5,C12):
    part.Flip(part.GetPosition(), pcbnew.FLIP_DIRECTION_TOP_BOTTOM)

# Ground pours connect the host ground pins, PHY exposed pad, and local bypasses.
def add_zone(netname, layer):
    z=pcbnew.ZONE(board); z.SetNet(nets[netname]); z.SetLayer(layer)
    z.SetLocalClearance(mm(0.20)); z.SetThermalReliefGap(mm(0.25)); z.SetThermalReliefSpokeWidth(mm(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    outline=z.Outline(); outline.NewOutline()
    for x,y in [(0.5,0.5),(22.5,0.5),(22.5,34.5),(0.5,34.5)]: outline.Append(pt(x,y))
    # Reduce shunt capacitance under the balanced section and the choke.
    # The suppressor ground pads sit outside this opening on either side.
    hole = outline.NewHole(0)
    for x,y in [(11.65,16.05),(14.60,16.05),(14.60,22.05),
                (13.85,23.45),(13.65,25.00),(13.65,27.00),(12.95,28.00),
                (14.55,30.75),(14.55,33.60),(8.45,33.60),(8.45,30.75),
                (10.05,28.00),(9.35,27.00),(9.35,25.00),(10.75,23.45),(11.65,22.05)]:
        outline.Append(pt(x,y),0,hole)
    board.Add(z)
# Four-layer stack intent: top signal/ground pour, inner-1 ground plane,
# inner-2 3V3 plane, bottom signal routing. Power tab is deliberately left
# without host ground. The breakaway neck is free of copper.
add_zone('GND',pcbnew.F_Cu)
add_zone('GND',pcbnew.In1_Cu)
add_zone('3V3',pcbnew.In2_Cu)

# Main 23 x 35 mm module with an optional sidecar tab for T1S in/through and
# a separate 24 V terminal.
# The tab joins through a narrow neck. Non-plated mouse-bite holes are added
# after routing. The removable harness carries T1S across the neck.
def edge(x1,y1,x2,y2):
    s=pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(pt(x1,y1)); s.SetEnd(pt(x2,y2)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.05)); board.Add(s)
outline=[(0,0),(23,0),(23,35),(16.5,35),(16.5,38),(23,38),(23,71),
         (0,71),(0,38),(6.5,38),(6.5,35),(0,35),(0,0)]
for a,b in zip(outline,outline[1:]): edge(*a,*b)

# Keep board rule constraints suitable for fine-pitch QFN and standard 4-layer prototype fabrication.
settings=board.GetDesignSettings()
settings.m_TrackMinWidth=mm(0.15)
settings.m_ViasMinSize=mm(0.60)
settings.m_ViasMinDrill=mm(0.30)
settings.m_CopperEdgeClearance=mm(0.45)

# Track/via helpers. All signal routes are kept on the outside of U1 and use B.Cu for crossings.
def track(net, layer, pts, width=0.18):
    n=nets[net]
    for a,b in zip(pts,pts[1:]):
        if a == b:
            continue
        t=pcbnew.PCB_TRACK(board); t.SetStart(pt(*a)); t.SetEnd(pt(*b)); t.SetWidth(mm(width)); t.SetLayer(layer); t.SetNet(n); board.Add(t)
def via(net,x,y):
    v=pcbnew.PCB_VIA(board); v.SetPosition(pt(x,y)); v.SetWidth(pcbnew.F_Cu,mm(0.60)); v.SetDrill(mm(0.30)); v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); v.SetNet(nets[net]); board.Add(v)
def padxy(fp,num):
    p=fp.FindPadByNumber(str(num)).GetPosition(); return (pcbnew.ToMM(p.x),pcbnew.ToMM(p.y))
def fnet(ref,num):
    for f in board.GetFootprints():
        if f.GetReference()==ref: return f.FindPadByNumber(str(num)).GetNetname()
    raise KeyError(ref)

def autoroute_all():
    """Coarse-grid two-layer router for prototype connectivity, followed by DRC."""
    step=0.10; nx=230; ny=350; margin=0.20+0.075+0.10
    layer_ids=(pcbnew.F_Cu,pcbnew.B_Cu)
    layer_index={pcbnew.F_Cu:0,pcbnew.B_Cu:1}
    pads=[]
    for fp in board.GetFootprints():
        if fp.GetReference() in ('J4','J5','J6','J8','J10','J11','J12','J13','J15','J16',
                                 'L2','L3','D3','D4','D5','U2','R7','R8','R9','R10','C13','C14','C19'):
            # Optional sidecar terminals use explicit wide tracks below;
            # keep the coarse router inside the 23 mm main-board envelope.
            continue
        for pad in fp.Pads():
            net=pad.GetNetname()
            pos=pad.GetPosition(); x=pcbnew.ToMM(pos.x); y=pcbnew.ToMM(pos.y)
            ls=pad.GetLayerSet(); avail=[]
            for layer in layer_ids:
                if ls.Contains(layer): avail.append(layer_index[layer])
            if avail:
                sz=pad.GetSize(); sx=pcbnew.ToMM(sz.x)/2+margin; sy=pcbnew.ToMM(sz.y)/2+margin
                pads.append((fp.GetReference(),pad,net,x,y,sx,sy,avail))

    global_tracks=[set(),set()]; global_vias=set(); route_fail=[]
    moves=[(-1,0,1.0),(1,0,1.0),(0,-1,1.0),(0,1,1.0),(-1,-1,1.414),(1,-1,1.414),(-1,1,1.414),(1,1,1.414)]

    def cell(x,y): return (max(0,min(nx,round(x/step))),max(0,min(ny,round(y/step))))
    def build_masks(net):
        net_name = nets[net].GetNetname()
        blocked=[set(s) for s in global_tracks]; via_block=set(global_vias)
        for ix,iy in global_vias:
            for li in (0,1):
                for ax in range(-6,7):
                    for ay in range(-6,7):
                        if ax*ax+ay*ay<=36 and 0<=ix+ax<=nx and 0<=iy+ay<=ny:
                            blocked[li].add((ix+ax,iy+ay)); via_block.add((ix+ax,iy+ay))
        for _,pad,pnet,x,y,sx,sy,avail in pads:
            ix0,iy0=cell(x-sx,y-sy); ix1,iy1=cell(x+sx,y+sy)
            if pnet != net_name:
                for li in avail:
                    for ix in range(ix0,ix1+1):
                        for iy in range(iy0,iy1+1): blocked[li].add((ix,iy))
            # Leave a wider keepout for a through via around every pad.
            vx=pcbnew.ToMM(pad.GetSize().x)/2+0.60; vy=pcbnew.ToMM(pad.GetSize().y)/2+0.60
            a,b=cell(x-vx,y-vy); c,d=cell(x+vx,y+vy)
            for ix in range(a,c+1):
                for iy in range(b,d+1): via_block.add((ix,iy))
        return blocked,via_block

    def astar(start,goal,blocked,via_block):
        sx,sy,sl=start; gx,gy,gl=goal
        starts=[(sx,sy,l) for l in sl]
        goals={(gx,gy,l) for l in gl}
        def h(n): return math.hypot(n[0]-gx,n[1]-gy)+ (0 if n[2] in gl else 8.0)
        openq=[]; came={}; g={}
        for n in starts:
            g[n]=0; heapq.heappush(openq,(h(n),0,n))
        end=None
        while openq:
            _,cost,n=heapq.heappop(openq)
            if cost!=g.get(n): continue
            if n in goals: end=n; break
            ix,iy,li=n
            for dx,dy,w in moves:
                xx,yy=ix+dx,iy+dy
                if not (0<=xx<=nx and 0<=yy<=ny): continue
                if (xx,yy) in blocked[li] and (xx,yy)!=(gx,gy) and (xx,yy)!=(sx,sy): continue
                if dx and dy and ((ix+dx,iy) in blocked[li] or (ix,iy+dy) in blocked[li]): continue
                nn=(xx,yy,li); ng=cost+w
                if ng<g.get(nn,1e12): g[nn]=ng; came[nn]=n; heapq.heappush(openq,(ng+h(nn),ng,nn))
            other=1-li
            # Keep layer changes out of the dense QFN escape area. A
            # standard 0.6 mm via cannot safely sit beside 0.5 mm-pitch
            # fanout traces, even if a coarse grid thinks it can.
            near_qfn=(8.0<=ix*step<=15.0 and 8.0<=iy*step<=15.5)
            if not near_qfn and (ix,iy) not in via_block and (ix,iy) not in blocked[li] and (ix,iy) not in blocked[other]:
                nn=(ix,iy,other); ng=cost+10.0
                if ng<g.get(nn,1e12): g[nn]=ng; came[nn]=n; heapq.heappush(openq,(ng+h(nn),ng,nn))
        if end is None: return None
        path=[end]
        while path[-1] in came: path.append(came[path[-1]])
        path.reverse(); return path

    def escape_point(ep):
        if ep[0]=='U1':
            x,y=ep[3],ep[4]; dx,dy=x-11.50,y-11.80
            if abs(dx)>abs(dy): return (x+(0.90 if dx>0 else -0.90),y)
            return (x,y+(0.90 if dy>0 else -0.90))
        return (ep[3],ep[4])

    def add_path(net,src,dst,path,src_point,dst_point):
        # Convert grid path into straight runs, splitting at vias.
        startcell=cell(*src_point); goalcell=cell(*dst_point)
        expanded=[(ix*step,iy*step,li) for ix,iy,li in path]
        expanded.insert(0,(startcell[0]*step,startcell[1]*step,path[0][2]))
        expanded.append((goalcell[0]*step,goalcell[1]*step,path[-1][2]))
        expanded.append((dst_point[0],dst_point[1],path[-1][2]))
        current_layer=expanded[0][2]; run=[src_point]
        for x,y,li in expanded[1:]:
            prev=run[-1]
            if li!=current_layer:
                if (x,y)!=prev: run.append((x,y))
                track(net,layer_ids[current_layer],run,0.15); via(net,x,y)
                current_layer=li; run=[(x,y)]
            else:
                if (x,y)!=prev: run.append((x,y))
        if dst_point!=run[-1]: run.append(dst_point)
        track(net,layer_ids[current_layer],run,0.15)
        fanouts=[]
        if src[0]=='U1':
            pin=padxy(U1,src[1].GetNumber()); track(net,pcbnew.F_Cu,[pin,src_point],0.15); fanouts.append((pin,src_point))
        if dst[0]=='U1':
            pin=padxy(U1,dst[1].GetNumber()); track(net,pcbnew.F_Cu,[dst_point,pin],0.15); fanouts.append((dst_point,pin))
        # Reserve routed copper on both layers with 0.2 mm clearance.
        for i in range(1,len(path)):
            x0,y0,l0=path[i-1]; x1,y1,l1=path[i]
            if l0!=l1: global_vias.add((x0,y0)); continue
            n=max(abs(x1-x0),abs(y1-y0),1)
            for j in range(n+1):
                ix=round(x0+(x1-x0)*j/n); iy=round(y0+(y1-y0)*j/n)
                for ax in range(-4,5):
                    for ay in range(-4,5):
                        if ax*ax+ay*ay<=16 and 0<=ix+ax<=nx and 0<=iy+ay<=ny: global_tracks[l0].add((ix+ax,iy+ay))
        for a,b in fanouts:
            x0,y0=cell(*a); x1,y1=cell(*b); count=max(abs(x1-x0),abs(y1-y0),1)
            for j in range(count+1):
                ix=round(x0+(x1-x0)*j/count); iy=round(y0+(y1-y0)*j/count)
                for ax in range(-7,8):
                    for ay in range(-7,8):
                        if ax*ax+ay*ay<=49 and 0<=ix+ax<=nx and 0<=iy+ay<=ny: global_tracks[0].add((ix+ax,iy+ay))

    # Route timing/PHY signals before the broad 3V3 fanout so the power tree
    # does not consume the narrow channels around the QFN and support parts.
    route_order=[n for n in nets if n not in ('GND','3V3','VDDA','T1S_P','T1S_N','PAIR_P','PAIR_N','PHY_P','PHY_N','XTI','XTO','TERM_RES','TERM_SW','MISO','CS_N','RBIAS')]+['3V3']
    for net in route_order:
        eps=[p for p in pads if p[2]==nets[net].GetNetname()]
        if len(eps)<2: continue
        # Host supply pins make a robust anchor for the power tree.
        root=next((p for p in eps if p[0]=='J2' and p[1].GetNumber() in ('2','3')),eps[0]) if net=='3V3' else eps[0]
        remaining=[p for p in eps if p is not root]
        connected=[root]
        blocked,via_block=build_masks(net)
        while remaining:
            candidates=sorted(((math.hypot(a[3]-b[3],a[4]-b[4]),a,b) for a in connected for b in remaining),key=lambda q:q[0])
            routed=False
            for _,a,b in candidates:
                pa=escape_point(a); pb=escape_point(b)
                al=[0] if a[0]=='U1' else a[7]; bl=[0] if b[0]=='U1' else b[7]
                path=astar((*cell(*pa),al),(*cell(*pb),bl),blocked,via_block)
                if path:
                    add_path(net,a,b,path,pa,pb); connected.append(b); remaining.remove(b)
                    blocked,via_block=build_masks(net); routed=True; break
            if not routed:
                route_fail.append((net,[(p[0],p[1].GetNumber()) for p in remaining])); break
    print('Autorouter unresolved:',route_fail)
def connect_route(ref,num,net,entry,exitp,via_at, lane, qfn_at, qfnpad):
    # Host/header to far via on top, across bottom, then fan into the QFN pad on top.
    a=padxy(next(f for f in board.GetFootprints() if f.GetReference()==ref),num)
    via(net,*entry); via(net,*exitp)
    track(net,pcbnew.F_Cu,[a,entry],0.18)
    track(net,pcbnew.B_Cu,[entry,lane,exitp],0.18)
    track(net,pcbnew.F_Cu,[exitp,qfn_at],0.15)
    # qfn_at must terminate at the pad itself or on its escape segment
    track(net,pcbnew.F_Cu,[qfn_at,padxy(U1,qfnpad)],0.15)

# No manual routes are retained from the exploratory draft. Those routes created
# shorts across the QFN escape area; routing must be rebuilt after placement.
autoroute_all()
# Drill the mouse-bite line after coarse routing so the router only sees the
# main 23 mm envelope. These are NPTH holes, not routed Edge.Cuts circles.
for i,x in enumerate((7.30,8.50,9.70,10.90,12.10,13.30,14.50,15.70),start=1):
    add_fp('MB%d'%i,'MOUSE BITE','Breakaway','MouseBite_0.6mm',x,36.5)
# SCLK escapes north of the adjacent SPI fanouts, then uses B.Cu to reach J1.
via('SCLK',3.00,11.12)
track('SCLK',pcbnew.F_Cu,[padxy(J1,4),(3.00,11.12)],0.18)
via('SCLK',10.65,6.85)
track('SCLK',pcbnew.B_Cu,[(3.00,11.12),(4.27,11.12),(8.54,6.85),(10.65,6.85)],0.18)
track('SCLK',pcbnew.F_Cu,[padxy(U1,12),(11.75,8.10),(10.65,7.00),(10.65,6.85)],0.15)
# CS_N leaves J1 on the bottom layer and returns beside its existing QFN
# escape stub, keeping the neighboring SCLK lane separate.
via('CS_N',3.00,13.66)
track('CS_N',pcbnew.F_Cu,[padxy(J1,5),(3.00,13.66)],0.18)
via('CS_N',12.00,7.00)
track('CS_N',pcbnew.B_Cu,[(3.00,13.66),(8.60,10.55),(9.50,10.10),(12.00,7.00)],0.18)
track('CS_N',pcbnew.F_Cu,[(12.00,7.00),(12.25,8.4625)],0.15)
track('CS_N',pcbnew.F_Cu,[padxy(U1,11),(12.25,8.4625)],0.15)
r1=next(f for f in board.GetFootprints() if f.GetReference()=='R1')
via('CS_N',18.80,5.20)
track('CS_N',pcbnew.F_Cu,[padxy(r1,2),(18.80,5.20)],0.15)
track('CS_N',pcbnew.In1_Cu,[(18.80,5.20),(12.00,7.00)],0.18)
# IRQ_N joins the existing pull-up/PHY route on the board's eastern side,
# avoiding the dense neighboring SPI breakout lanes at the QFN.
r3=next(f for f in board.GetFootprints() if f.GetReference()=='R3')
via('IRQ_N',3.00,16.20)
track('IRQ_N',pcbnew.F_Cu,[padxy(J1,6),(3.00,16.20)],0.18)
via('IRQ_N',14.00,8.80)
track('IRQ_N',pcbnew.B_Cu,[(3.00,16.20),(10.00,16.20),(10.30,16.50),(13.00,16.50),(14.00,16.20),(14.00,8.80)],0.18)
track('IRQ_N',pcbnew.F_Cu,[(14.00,8.80),(14.00,8.10)],0.15)
# Join the two deterministic RESET_N escape stubs left by the grid router.
# This short top-layer bridge is outside the QFN fanout and avoids a via.
track('RESET_N',pcbnew.F_Cu,[(14.838,10.05),(18.70,9.90)],0.15)
via('RESET_N',19.80,13.66)
track('RESET_N',pcbnew.F_Cu,[padxy(J2,5),(19.80,13.66)],0.18)
via('RESET_N',19.20,10.50)
track('RESET_N',pcbnew.B_Cu,[(19.80,13.66),(19.40,12.20),(19.20,10.50)],0.18)
track('RESET_N',pcbnew.F_Cu,[(19.20,10.50),(18.70,9.90)],0.18)
# Keep the crystal and load capacitors beside XTI/XTO. Both clock nets
# stay on the component layer and neither has a signal via.
track('RBIAS', pcbnew.F_Cu, [padxy(U1,26),(10.25,14.79),(10.09,14.95),
                             (6.575,14.95),padxy(R4,1)], 0.15)
track('XTI', pcbnew.F_Cu, [padxy(U1,27),(10.75,14.95),(10.35,15.35),
                           (8.65,15.35),padxy(Y1,1),padxy(C1,1)], 0.15)
track('XTO', pcbnew.F_Cu, [padxy(U1,28),(11.25,14.96),(10.98,15.23),
                           (10.98,17.17),padxy(Y1,3),padxy(C2,1)], 0.15)
for x,y in ((5.32,17.0),(9.5,21.60)):
    via('GND',x,y)
track('GND', pcbnew.F_Cu, [padxy(C1,2),(5.32,17.0)], 0.20)
track('GND', pcbnew.F_Cu, [padxy(C2,2),(9.5,21.60)], 0.20)
via('GND',6.62,18.65)
track('GND',pcbnew.F_Cu,[padxy(Y1,2),(6.62,18.65)],0.20)

# Keep the PHY-to-connector pair on F.Cu, going directly through the
# coupling capacitors, choke, suppressor pads, and the test-header pads.
track('PHY_P', pcbnew.F_Cu, [padxy(U1,30),(12.25,14.85),(12.88,15.48),
                              (12.35,16.01),padxy(C10,1)], 0.15)
track('PHY_N', pcbnew.F_Cu, [padxy(U1,31),(12.75,14.85),(13.91,16.01),padxy(C11,1)], 0.15)
track('PAIR_P', pcbnew.F_Cu, [padxy(C10,2),(12.35,18.30),(12.48,18.43),padxy(L1,4)], 0.18)
track('PAIR_N', pcbnew.F_Cu, [padxy(C11,2),(13.91,18.30),(13.78,18.43),padxy(L1,3)], 0.18)
# Keep the connector-side run parallel through the inside edge of the J10
# pads. The choke, ESD and terminal pad pitches require short local fanouts.
for net, choke_pin, esd, terminal_x, landing_x in (
    ('T1S_P', 1, D1, 9.75, 10.85),
    ('T1S_N', 2, D2, 13.25, 12.15),
):
    choke_x, _ = padxy(L1, choke_pin)
    esd_x, esd_y = padxy(esd, 1)
    track(net, pcbnew.F_Cu, [
        padxy(L1, choke_pin),
        (choke_x, esd_y - (choke_x - esd_x)),
        padxy(esd, 1),
        (landing_x, esd_y + (esd_x - landing_x)),
        (landing_x, 28.50),
        (terminal_x, 29.60),
        (terminal_x, 31.50),
    ], 0.25)
track('T1S_P', pcbnew.B_Cu, [padxy(J10,1),(10.23,27.045),padxy(C12,1)], 0.25)
track('TERM_RES', pcbnew.B_Cu, [padxy(C12,2),padxy(R5,1)], 0.25)
track('TERM_SW', pcbnew.B_Cu, [padxy(R5,2),(15.0625,26.4375),padxy(J17,1)], 0.25)
track('T1S_N', pcbnew.F_Cu, [(12.15,26.0),padxy(J10,2),(17.36,26.0),padxy(J17,2)], 0.25)
# LAN8651 exposed-pad thermal/ground via field; all vias are GND and connect
# the exposed pad/top pour to the inner-1 ground plane.
for x,y in [(10.90,11.20),(12.10,11.20),(10.90,12.40),(12.10,12.40)]: via('GND',x,y)
# J10 and J12 are connected by the removable link. J4 and J5 preserve
# their pin assignments at the two outward-facing connector openings.
thru_test = bench_headers['J5']
in_test = bench_headers['J4']
dc_test = bench_headers['J6']
track('ADDON_P',pcbnew.In2_Cu,[padxy(thru_test,1),(13.25,45.95),padxy(J5,1)],0.30)
track('ADDON_N',pcbnew.In1_Cu,[padxy(thru_test,2),(9.75,45.11),padxy(J5,2)],0.30)
track('ADDON_P',pcbnew.B_Cu,[padxy(thru_test,1),(12.16,50.06),(12.16,57.74),
                             padxy(in_test,1),(9.40,65.65),padxy(J4,1)],0.30)
track('ADDON_N',pcbnew.B_Cu,[padxy(thru_test,2),(12.91,48.83),(12.91,59.53),
                             padxy(in_test,2),(11.94,64.69),padxy(J4,2)],0.30)

# Both extraction branches start at J12 and use one via each.
tap_p,tap_n = (17.10,48.24),(17.10,43.78)
via('ADDON_P',*tap_p)
via('ADDON_N',*tap_n)
track('ADDON_P',pcbnew.In2_Cu,[padxy(thru_test,1),(10.65,49.90),(15.44,49.90),tap_p],0.30)
track('ADDON_N',pcbnew.B_Cu,[padxy(thru_test,2),(13.19,47.0),(16.41,43.78),tap_n],0.30)
track('ADDON_P',pcbnew.F_Cu,[tap_p,padxy(L2,1)],0.30)
track('ADDON_N',pcbnew.F_Cu,[tap_n,padxy(L3,1)],0.30)
coil_p,bridge_p = (21.95,50.67),(17.55,52.68)
coil_n,bridge_n = (21.89,41.73),(20.15,50.64)
for net,coil_end,bridge_end,layer,pin,inductor,bend in (
    ('PWR_AC_P',coil_p,bridge_p,pcbnew.In2_Cu,'B',L2,(19.94,52.68)),
    ('PWR_AC_N',coil_n,bridge_n,pcbnew.In1_Cu,'A',L3,(20.15,43.47)),
):
    via(net,*coil_end)
    via(net,*bridge_end)
    track(net,pcbnew.F_Cu,[padxy(inductor,2),coil_end],0.40)
    track(net,layer,[coil_end,bend,bridge_end],0.40)
    track(net,pcbnew.F_Cu,[bridge_end,padxy(D3,pin)],0.40)

# Local protection supply, return stitching, and thermal pad.
rect_via = (17.35,56.55)
bridge_return = (21.35,56.55)
out_via = (21.35,58.91)
filter_positive = (15.65,62.90)
filter_return = (22.05,66.45)
thermal_return = (19.10,62.70)
slew_return = (22.13,57.78)
tvs_output = (5.00,63.20)
tvs_return = (7.38,68.80)
for net,coordinates in (
    ('RECT_P',(rect_via,)),
    ('PWR_OUT_P',(out_via,tvs_output)),
    ('PWR_OUT_N',(bridge_return,filter_return,thermal_return,slew_return,tvs_return)),
):
    for p in coordinates:
        via(net,*p)

track('RECT_P',pcbnew.F_Cu,[padxy(D3,'P'),rect_via,(17.35,58.70),padxy(U2,1)],0.30)
track('RECT_P',pcbnew.F_Cu,[(17.35,58.70),(16.54,58.70),padxy(R7,1)],0.18)
track('RECT_P',pcbnew.B_Cu,[padxy(D4,1),(17.35,55.20),rect_via,padxy(C13,1)],0.45)
track('PWR_OUT_N',pcbnew.F_Cu,[padxy(D3,'N'),(20.95,57.38),bridge_return],0.45)
track('PWR_OUT_N',pcbnew.B_Cu,[padxy(D4,2),bridge_return],0.45)
track('PWR_OUT_N',pcbnew.B_Cu,[padxy(C13,2),(20.075,58.1),padxy(D4,2)],0.45)

track('EFUSE_UV',pcbnew.F_Cu,[padxy(U2,2),(17.15,59.85),padxy(R7,2),padxy(R8,1)],0.15)
track('EFUSE_OV',pcbnew.F_Cu,[padxy(U2,3),(16.73,60.35),padxy(R8,2),padxy(R9,1)],0.15)
track('EFUSE_SLEW',pcbnew.F_Cu,[padxy(U2,8),(21.56,60.35),(22.18,59.73),padxy(C19,1)],0.15)
track('EFUSE_ILIM',pcbnew.F_Cu,[padxy(U2,7),(21.42,60.85),padxy(R10,1)],0.15)

track('PWR_OUT_N',pcbnew.F_Cu,[padxy(C19,2),slew_return],0.22)
track('PWR_OUT_N',pcbnew.F_Cu,[padxy(R10,2),padxy(U2,6),(19.30,61.35),padxy(U2,5),padxy(R9,2)],0.24)
track('PWR_OUT_N',pcbnew.F_Cu,[(19.30,61.35),thermal_return],0.40)
track('PWR_OUT_N',pcbnew.B_Cu,[padxy(C14,2),filter_return],0.45)

track('PWR_OUT_P',pcbnew.F_Cu,[padxy(U2,10),(21.08,58.645),out_via],0.25)
track('PWR_OUT_P',pcbnew.B_Cu,[out_via,(21.40,61.50),padxy(C14,1)],0.45)
track('PWR_OUT_P',pcbnew.In2_Cu,[out_via,(21.40,63.70),(16.45,63.70),filter_positive],0.45)
track('PWR_OUT_P',pcbnew.In2_Cu,[(7.0,58.95),(5.0,60.95),tvs_output],0.40)
track('PWR_OUT_P',pcbnew.B_Cu,[tvs_output,padxy(D5,1)],0.45)
track('PWR_OUT_N',pcbnew.In1_Cu,[bridge_return,(22.18,57.03),(22.18,65.5),filter_return],0.55)
track('PWR_OUT_N',pcbnew.In1_Cu,[thermal_return,(20.00,63.15),(22.18,63.15)],0.50)
track('PWR_OUT_N',pcbnew.B_Cu,[padxy(D5,2),tvs_return],0.45)
track('PWR_OUT_N',pcbnew.In1_Cu,[tvs_return,(7.38,65.8),(6.23,64.65),(4.85,64.65)],0.45)
track('PWR_OUT_N',pcbnew.In1_Cu,[slew_return,(22.18,57.83)],0.40)

# The terminal and its test header share the selectable DC output and return.
track('DC_OUT', pcbnew.In1_Cu, [padxy(J6,1),(9.4,51.0),padxy(dc_test,1),(12.26,52.25),padxy(J15,2)], 0.65)
track('PWR_OUT_N', pcbnew.In2_Cu, [padxy(J6,2),(10.36,54.5),padxy(dc_test,2)], 0.65)
track('PWR_OUT_N', pcbnew.In1_Cu, [padxy(dc_test,2),(7.4,58.04),(7.4,61.4),
                                  (6.6,62.2),(6.6,62.9),(4.85,64.65),padxy(J8,2)], 0.65)
track('PWR_OUT_N', pcbnew.In1_Cu, [thermal_return,(18.10,63.7),(8.0,63.7),
                                  (7.05,64.65),(4.85,64.65)], 0.65)
track('PWR_OUT_P', pcbnew.In2_Cu, [filter_positive,(15.65,60.575),(14.025,58.95),
                                  (7.0,58.95),(3.84,62.11),padxy(J8,1)], 0.60)
track('PWR_OUT_P', pcbnew.In2_Cu, [filter_positive,(18.30,60.25),(18.30,55.0),padxy(J15,1)], 0.60)
track('REG_OUT', pcbnew.F_Cu, [padxy(J8,3),(6.05,67.19),(7.3,65.94),(7.3,59.50),
                               (9.35,57.45),(12.18,57.45),padxy(J15,3)], 0.60)

# Give the analog bulk capacitor a nearby path to the ground plane.
via('GND',19.45,8.35)
track('GND',pcbnew.B_Cu,[padxy(C7,2),(19.45,8.35)],0.20)

def route_inner(net, source_fp, source_pad, target_fp, target_pad, target_layer, escape=None):
    """Route a dense signal over F/B/In1 while honoring existing copper."""
    step=0.10; nx=230; ny=350
    layers=(pcbnew.F_Cu,pcbnew.B_Cu,pcbnew.In1_Cu)
    li={layer:i for i,layer in enumerate(layers)}
    blocked=[set(),set(),set()]; via_block=set()
    def cell(x,y): return (max(0,min(nx,round(x/step))),max(0,min(ny,round(y/step))))
    def reserve_disk(mask,ix,iy,r):
        for ax in range(-r,r+1):
            for ay in range(-r,r+1):
                if ax*ax+ay*ay<=r*r and 0<=ix+ax<=nx and 0<=iy+ay<=ny:
                    mask.add((ix+ax,iy+ay))
    # Include every existing track and via as an obstacle. The spacing expands
    # with the existing copper width so the new route honors the board rules.
    for item in board.GetTracks():
        if item.GetNetname()==net: continue
        if isinstance(item,pcbnew.PCB_VIA):
            p=item.GetPosition(); x=pcbnew.ToMM(p.x); y=pcbnew.ToMM(p.y); ix,iy=cell(x,y)
            r=math.ceil((pcbnew.ToMM(item.GetWidth(pcbnew.F_Cu))/2+0.075+0.20)/step)
            for mask in blocked: reserve_disk(mask,ix,iy,r)
            reserve_disk(via_block,ix,iy,math.ceil((pcbnew.ToMM(item.GetWidth(pcbnew.F_Cu))/2+0.50)/step))
            continue
        layer=item.GetLayer()
        if layer not in li: continue
        a=item.GetStart(); b=item.GetEnd()
        x0,y0=cell(pcbnew.ToMM(a.x),pcbnew.ToMM(a.y)); x1,y1=cell(pcbnew.ToMM(b.x),pcbnew.ToMM(b.y))
        steps=max(abs(x1-x0),abs(y1-y0),1); r=math.ceil((pcbnew.ToMM(item.GetWidth())/2+0.075+0.20)/step)
        for j in range(steps+1):
            ix=round(x0+(x1-x0)*j/steps); iy=round(y0+(y1-y0)*j/steps)
            reserve_disk(blocked[li[layer]],ix,iy,r)
            reserve_disk(via_block,ix,iy,math.ceil((pcbnew.ToMM(item.GetWidth())/2+0.50)/step))
    # The MISO through-via must leave room for the neighboring IRQ_N and CS_N
    # fanouts; the fine grid otherwise understates annular-ring clearance.
    if net=='MISO':
        irq_ix,irq_iy=cell(13.4,8.4)
        reserve_disk(via_block,irq_ix,irq_iy,math.ceil(1.60/step))
        cs_ix,cs_iy=cell(12.1,7.8)
        reserve_disk(via_block,cs_ix,cs_iy,math.ceil(1.70/step))
    # Keep clear of other-net pads on the layer being routed, and provide the
    # larger annular-ring clearance needed for a through via.
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            if pad.GetNetname()==net: continue
            p=pad.GetPosition(); x=pcbnew.ToMM(p.x); y=pcbnew.ToMM(p.y); ix,iy=cell(x,y)
            size=pad.GetSize(); hx=pcbnew.ToMM(size.x)/2; hy=pcbnew.ToMM(size.y)/2
            pad_layers=pad.GetLayerSet()
            for layer,index in li.items():
                if not pad_layers.Contains(layer): continue
                x0,y0=cell(x-hx-0.275,y-hy-0.275); x1,y1=cell(x+hx+0.275,y+hy+0.275)
                for xx in range(x0,x1+1):
                    for yy in range(y0,y1+1): blocked[index].add((xx,yy))
            vx=pcbnew.ToMM(size.x)/2+0.60; vy=pcbnew.ToMM(size.y)/2+0.60
            x0,y0=cell(x-vx,y-vy); x1,y1=cell(x+vx,y+vy)
            for xx in range(x0,x1+1):
                for yy in range(y0,y1+1): via_block.add((xx,yy))
    src=padxy(source_fp,source_pad); dst=padxy(target_fp,target_pad)
    start=src if escape is None else (src[0]+escape[0],src[1]+escape[1])
    startcell=cell(*start); goalcell=cell(*dst); goal_layer=li[target_layer]
    # The expanded pad keepouts are deliberately conservative; relax only the
    # last 0.2 mm around the target pad so a fine pitch pin can be approached.
    for dx in range(-2,3):
        for dy in range(-2,3):
            if dx*dx+dy*dy<=4:
                blocked[goal_layer].discard((goalcell[0]+dx,goalcell[1]+dy))
    moves=[(-1,0,1.0),(1,0,1.0),(0,-1,1.0),(0,1,1.0),(-1,-1,1.414),(1,-1,1.414),(-1,1,1.414),(1,1,1.414)]
    starts=[(*startcell,li[pcbnew.F_Cu])]; goals={(*goalcell,goal_layer)}
    def h(n): return math.hypot(n[0]-goalcell[0],n[1]-goalcell[1])+(0 if n[2]==goal_layer else 8.0)
    openq=[]; came={}; cost={}
    for n in starts: cost[n]=0; heapq.heappush(openq,(h(n),0,n))
    end=None
    while openq:
        _,g,n=heapq.heappop(openq)
        if g!=cost.get(n): continue
        if n in goals: end=n; break
        ix,iy,layer=n
        for dx,dy,w in moves:
            xx,yy=ix+dx,iy+dy
            if not (0<=xx<=nx and 0<=yy<=ny): continue
            if (xx,yy) in blocked[layer] and (xx,yy)!=(goalcell): continue
            if dx and dy and ((ix+dx,iy) in blocked[layer] or (ix,iy+dy) in blocked[layer]): continue
            nn=(xx,yy,layer); ng=g+w
            if ng<cost.get(nn,1e12): cost[nn]=ng; came[nn]=n; heapq.heappush(openq,(ng+h(nn),ng,nn))
        for other in (0,1,2):
            if other==layer or (ix,iy) in via_block or (ix,iy) in blocked[layer] or (ix,iy) in blocked[other]: continue
            nn=(ix,iy,other); ng=g+10.0
            if ng<cost.get(nn,1e12): cost[nn]=ng; came[nn]=n; heapq.heappush(openq,(ng+h(nn),ng,nn))
    if end is None:
        print(net,'inner-layer router: no clear path found',
              'blocked=',[len(x) for x in blocked],
              'start=',startcell,'layers_blocked=',[startcell in x for x in blocked],
              'via_blocked=',startcell in via_block,
              'goal=',goalcell,'goal_layers_blocked=',[goalcell in x for x in blocked])
        return False
    path=[end]
    while path[-1] in came: path.append(came[path[-1]])
    path.reverse()
    points=[(ix*step,iy*step,layer) for ix,iy,layer in path]
    # Remove collinear grid points to keep a compact, clean copper geometry.
    compact=[]
    for point in points:
        if len(compact)>=2 and point[2]==compact[-1][2]==compact[-2][2]:
            a,b=compact[-2],compact[-1]
            if (round(b[0]-a[0],5)*round(point[1]-b[1],5)==round(b[1]-a[1],5)*round(point[0]-b[0],5)):
                compact[-1]=point; continue
        compact.append(point)
    if src!=start: track(net,pcbnew.F_Cu,[src,start],0.15)
    current=compact[0][2]; run=[start]
    for x,y,layer in compact[1:]:
        prev=run[-1]
        if layer!=current:
            if (x,y)!=prev: run.append((x,y))
            track(net,layers[current],run,0.15); via(net,x,y)
            current=layer; run=[(x,y)]
        elif (x,y)!=prev: run.append((x,y))
    if dst!=run[-1]: run.append(dst)
    track(net,layers[current],run,0.18 if current==goal_layer else 0.15)
    print(net,'routed; vias=',sum(1 for a,b in zip(compact,compact[1:]) if a[2]!=b[2]))
    return True

# Connect the host 3.3 V plane to the PHY, pull-up and bypass network.
for ref, pin, entry in (
    ('U1', 4, (14.90, 12.05)), ('C4', 1, (15.0, 16.80)),
    ('FB1', 1, (18.35, 14.675)), ('R3', 1, (14.65, 9.30)),
):
    fp = next(f for f in board.GetFootprints() if f.GetReference() == ref)
    track('3V3', fp.GetLayer(), [padxy(fp, pin), entry], 0.18 if ref != 'U1' else 0.15)
    via('3V3', *entry)

for pin,net,entry,capacitors in local_bypass:
    escape = {7:[(14.65,10.55)],29:[(11.75,14.95)]}.get(pin,[])
    track(net,pcbnew.F_Cu,[padxy(U1,pin),*escape,entry],0.15)
    via(net,*entry)
    supply_path = [entry]
    for index,(ref,x,y,rotation,ground) in enumerate(capacitors):
        value = ('100nF 16V X7R','10nF 16V X7R')[index]
        cap = add_c(ref,value,x,y,net,'GND','C_0402_1005Metric',rotation)
        cap.Flip(cap.GetPosition(),pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
        if pin == 29:
            if index == 0:
                supply_path.append((12.64,15.31))
            supply_path.append(padxy(cap,1))
            # Return each capacitor to a different existing EP stitching via.
            ground_bends = ((11.85,14.06),(11.85,12.65)) if index == 0 else ((12.79,13.15),(12.79,11.89))
        else:
            track(net,pcbnew.B_Cu,[entry,padxy(cap,1)],0.18)
            via('GND',*ground)
            ground_bends = ()
        track('GND',pcbnew.B_Cu,[padxy(cap,2),*ground_bends,ground],0.18)
    if pin == 29:
        track(net,pcbnew.B_Cu,supply_path,0.18)

# The analog bulk capacitor and pin-local branches share the filtered rail.
bulk_entry = (14.25,7.50)
bead_entry = (19.0,17.35)
analog_tap = (15.6,13.2)
for point in (bulk_entry,bead_entry,analog_tap):
    via('VDDA',*point)
track('VDDA',pcbnew.B_Cu,[padxy(C7,1),bulk_entry],0.25)
track('VDDA',pcbnew.B_Cu,[padxy(FB,2),bead_entry],0.25)
track('VDDA',pcbnew.In2_Cu,[bulk_entry,(14.25,7.85),(15.6,9.20),analog_tap],0.25)
track('VDDA',pcbnew.In2_Cu,[bead_entry,(17.6,17.35),(15.6,15.35),analog_tap],0.25)
track('VDDA',pcbnew.In2_Cu,[local_bypass[2][2],(14.56,14.24),analog_tap],0.25)
track('VDDA',pcbnew.In1_Cu,[local_bypass[3][2],(14.0,15.31),(15.6,13.71),analog_tap],0.25)

# Stitch the outer ground pour to the inner plane on the main board.
via('GND', 5.60, 6.70)

route_inner('MISO',U1,10,J2,6,pcbnew.In1_Cu,(0,-0.90))

def merge_collinear_tracks():
    """Make each straight section a single KiCad segment."""
    from collections import defaultdict

    def xy(position):
        return position.x, position.y

    endpoints = defaultdict(list)
    fixed = set()
    for item in board.GetTracks():
        if isinstance(item, pcbnew.PCB_VIA):
            fixed.add(xy(item.GetPosition()))
        else:
            endpoints[xy(item.GetStart())].append(item)
            endpoints[xy(item.GetEnd())].append(item)
    for footprint in board.GetFootprints():
        fixed.update(xy(pad.GetPosition()) for pad in footprint.Pads())

    for node in endpoints:
        connected = endpoints[node]
        if node in fixed or len(connected) != 2:
            continue
        first, second = connected
        if (first.GetNetCode(), first.GetLayer(), first.GetWidth()) != (
                second.GetNetCode(), second.GetLayer(), second.GetWidth()):
            continue
        a = next(point for point in (xy(first.GetStart()), xy(first.GetEnd())) if point != node)
        b = next(point for point in (xy(second.GetStart()), xy(second.GetEnd())) if point != node)
        ax, ay = a[0] - node[0], a[1] - node[1]
        bx, by = b[0] - node[0], b[1] - node[1]
        if ax * by != ay * bx or ax * bx + ay * by >= 0:
            continue
        endpoints[b].remove(second)
        endpoints[b].append(first)
        connected.clear()
        first.SetStart(pcbnew.VECTOR2I(*a))
        first.SetEnd(pcbnew.VECTOR2I(*b))
        board.Remove(second)

merge_collinear_tracks()

# The generator emits editable CAD for prototype review.
# Mirror the single-row host headers across their pin axes. Their holes and
# pin assignments stay in place, with the long pins facing the ESP socket.
for header in (J1, J2):
    header.Flip(header.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)

# Lay out components in board-relative coordinates, then place the finished
# outline inside the PCB editor's drawing frame.
sheet_offset = pt(40, 30)
for items in (board.GetFootprints(), board.GetTracks(), board.GetDrawings(), board.Zones()):
    for item in items:
        item.Move(sheet_offset)

# Save, reload, and fill the ground pours. KiCad's zone filler expects a loaded
# board and an explicit ZONES vector in pcbnew 9.0.
project_path = Path(OUT).with_suffix('.kicad_pro')
project_settings = project_path.read_bytes() if project_path.exists() else None

def save_board(pcb):
    # Saving a new BOARD object can rewrite the sibling project's net classes.
    # The checked-in KiCad project is the source of those routing settings.
    try:
        pcbnew.SaveBoard(OUT, pcb)
    finally:
        if project_settings is not None and project_path.read_bytes() != project_settings:
            project_path.write_bytes(project_settings)

save_board(board)
filled=pcbnew.LoadBoard(OUT)
zone_list=pcbnew.ZONES()
for z in filled.Zones(): zone_list.push_back(z)
pcbnew.ZONE_FILLER(filled).Fill(zone_list)
save_board(filled)
print('Wrote',OUT,'footprints=',len(list(board.GetFootprints())),'nets=',len(nets))
