import os, math, heapq, pcbnew

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'T1S_W5500_Lite.kicad_pcb')
FPROOT = r'C:\Program Files\KiCad\9.0\share\kicad\footprints'
board = pcbnew.BOARD()
board.SetFileName(OUT)
board.SetCopperLayerCount(4)

def mm(v): return pcbnew.FromMM(float(v))
def pt(x, y): return pcbnew.VECTOR2I(mm(x), mm(y))
def add_net(name):
    n = pcbnew.NETINFO_ITEM(board, name)
    board.Add(n)
    return n
nets = {n:add_net(n) for n in [
    'GND','3V3','MOSI','SCLK','CS_N','IRQ_N','RESET_N','MISO',
    'RBIAS','XTI','XTO','CCOMP','VDDA','PHY_P','PHY_N','PAIR_P','PAIR_N','T1S_P','T1S_N','TERM_SW','TERM_RES',
    'PWR_AC_P','PWR_AC_N','RECT_P','PWR_OUT_P','PWR_OUT_N','REG_OUT','DC_OUT'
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
    if ref in ('J1', 'J2', 'J3', 'J4', 'J5', 'J6', 'R6'):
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
J1 = add_fp('J1','HOST 1x6','Connector_PinHeader_2.54mm','PinHeader_1x06_P2.54mm_Vertical',1.34,3.50,0,
            {1:'GND',2:'GND',3:'MOSI',4:'SCLK',5:'CS_N',6:'IRQ_N'})
J2 = add_fp('J2','HOST 1x6','Connector_PinHeader_2.54mm','PinHeader_1x06_P2.54mm_Vertical',21.66,3.50,0,
            {1:'GND',2:'3V3',3:'3V3',4:None,5:'RESET_N',6:'MISO'})
JTERM = add_fp('J9','TERM SELECT','Connector_PinHeader_2.54mm','PinHeader_1x03_P2.54mm_Vertical',1.50,23.00,90,
            {1:'T1S_P',2:'TERM_SW',3:None})
t1s_terminal_x = 9.75  # Main-board T1S terminal.
J3 = add_fp('J3','T1S BUS','TerminalBlock_Phoenix','TerminalBlock_Phoenix_PT-1,5-2-3.5-H_1x02_P3.50mm_Horizontal',t1s_terminal_x,31.50,0,
            {1:'T1S_P',2:'T1S_N'})
# Optional snap-off terminal block. IN and THROUGH are parallel bus ports;
# J15 selects which source appears on the single DC output terminal J6.
J4 = add_fp('J4','T1S IN','TerminalBlock_Phoenix','TerminalBlock_Phoenix_PT-1,5-2-3.5-H_1x02_P3.50mm_Horizontal',13.25,66.00,0,
            {1:'T1S_P',2:'T1S_N'})
J5 = add_fp('J5','T1S THROUGH','TerminalBlock_Phoenix','TerminalBlock_Phoenix_PT-1,5-2-3.5-H_1x02_P3.50mm_Horizontal',14.40,43.10,180,
            {1:'T1S_P',2:'T1S_N'})
J6 = add_fp('J6','DC OUT','TerminalBlock_Phoenix','TerminalBlock_Phoenix_PT-1,5-2-3.5-H_1x02_P3.50mm_Horizontal',5.00,40.15,270,
            {1:'DC_OUT',2:'PWR_OUT_N'})
J8 = add_fp('J8','3-PIN BUCK SOCKET','PowerSplit','Regulator_3Pin_Socket',5.70,61.25,0,
            {1:'PWR_OUT_P',2:'PWR_OUT_N',3:'REG_OUT'})
J15 = add_fp('J15','DC OUTPUT SELECT','Connector_PinHeader_2.54mm',
             'PinHeader_1x03_P2.54mm_Vertical',21.10,64.15,0,
             {1:'PWR_OUT_P',2:'DC_OUT',3:'REG_OUT'})
# The host supply planes feed this bench header directly through its pads.
J16 = add_fp('J16','HOST 3V3 ACCESS','Connector_PinHeader_2.54mm',
             'PinHeader_1x02_P2.54mm_Vertical',10.23,2.3,90,
             {1:'GND',2:'3V3'})

# Optional bench headers wired pin-for-pin with the corresponding terminals.
bench_headers = {}
for ref, terminal, x, y, rotation, pair in (
    ('J10', 'J3', 10.23, 26.00, 90, ('T1S_P', 'T1S_N')),
    ('J11', 'J4', 16.40, 60.55, 90, ('T1S_P', 'T1S_N')),
    ('J12', 'J5', 18.50, 41.10, 0, ('T1S_P', 'T1S_N')),
    ('J13', 'J6', 2.35, 49.9, 0, ('DC_OUT', 'PWR_OUT_N')),
):
    bench_headers[terminal] = add_fp(
        ref, f'{terminal} TEST', 'Connector_PinHeader_2.54mm',
        'PinHeader_1x02_P2.54mm_Vertical', x, y, rotation,
        {1: pair[0], 2: pair[1]})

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
    ('J3 BUS',18.9,31.35), ('J9 TERM',4.2,28.4), ('J10',11.50,23.6),
    ('J16',15.80,0.90), ('GND',7.20,2.3), ('3V3',15.80,2.3),
    ('J4 T1S IN',5.2,65.45), ('1:P  2:N',5.2,66.7),
    ('J5 T1S THROUGH',13.05,46.85), ('2:N  1:P',13.15,47.95),
    ('J6 DC OUT',3.75,46.6), ('1:+  2:0V',3.75,47.55),
    ('J12 TEST',19.65,45.65), ('1:P',21.45,41.10), ('2:N',21.45,43.64),
    ('J11 IN TEST',19.0,57.05), ('1:P  2:N',18.0,58.3),
    ('J13 DC TEST',5.0,55.25), ('1:+  2:0V',5.0,56.45),
    ('J8 BUCK SOCKET',5.7,63.85), ('VIN',3.16,58.5), ('GND',5.70,58.5), ('OUT',8.24,58.5),
    ('J15 DC SELECT',5.95,68.0), ('1:24V  2:OUT',5.95,69.15), ('3:REG',5.95,70.3),
):
    connector_mark(label, x, y)
connector_mark('J15', 21.95, 60.25, angle=90)

# The bottom has room for a full, pad-adjacent pin legend. In KiCad these
# positions use top-view coordinates and the text is mirrored for viewing below.
for label, x, y in (
    ('J4 T1S IN',13.40,69.85), ('1 P',13.25,68.05), ('2 N',16.75,68.05),
    ('J5 T1S THRU',12.65,46.4), ('1 P',14.4,45.1), ('2 N',10.9,45.1),
    ('J6 DC OUT',5.4,46.1), ('1 +',7.5,40.15), ('2 0V',8.1,43.65),
    ('J8 BUCK',5.7,65.0), ('VIN',3.16,63.2), ('GND',5.70,63.2), ('OUT',8.24,63.2),
    ('J11 T1S',11.75,64.15), ('1 P',16.40,62.25), ('2 N',18.94,62.25),
    ('J12 T1S',19.3,47.2), ('1 P',21.05,41.10), ('2 N',21.05,43.64),
    ('J13 DC TEST',6.0,48.3), ('1 +',4.6,49.9), ('2 0V',4.9,52.44),
    ('J15 SEL',20.3,59.0), ('1 24V',18.4,64.15), ('3 REG',18.30,69.23),
):
    connector_mark(label, x, y, pcbnew.B_SilkS)
connector_mark('2 OUT', 19.35, 66.69, pcbnew.B_SilkS, angle=90)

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
U1=add_fp('U1','LAN8651B1-E/LMX','ModuleParts','LAN8651_LMX_VQFN-32_5x5mm_EP3.4x3.4mm',11.50,11.80,180,u1map)

# Helpers for 2-pad passives and crystal.
def add_r(ref, value, x, y, net1, net2, footprint='R_0603_1608Metric', rot=0, dnp=False):
    return add_fp(ref,value,'Resistor_SMD',footprint,x,y,rot,{1:net1,2:net2},dnp)
def add_c(ref, value, x, y, net1, net2, footprint='C_0603_1608Metric', rot=0, dnp=False):
    return add_fp(ref,value,'Capacitor_SMD',footprint,x,y,rot,{1:net1,2:net2},dnp)

# Optional 24 V power splitter on the perforated tab. The two 100 uH series
# inductors tap the T1S rails into a Schottky bridge, then R6 and C13/C14 form
# the unregulated output filter. J8 accepts a pin-compatible 3-pin buck module.
L2=add_fp('L2','TDK CLF6045NIT-101M-D 100uH','PowerSplit','L_CLF6045N_6.3x6.0',7.75,51.00,0,{1:'T1S_P',2:'PWR_AC_P'})
L3=add_fp('L3','TDK CLF6045NIT-101M-D 100uH','PowerSplit','L_CLF6045N_6.3x6.0',17.85,52.00,180,{1:'T1S_N',2:'PWR_AC_N'})
D3=add_fp('D3','CDBHM160L-HF','PowerSplit','Bridge_MBS_4Corner',13.00,56.55,180,
          {'N':'PWR_OUT_N','P':'RECT_P','A':'PWR_AC_N','B':'PWR_AC_P'})
R6=add_r('R6','4.7R 1W',5.10,56.50,'RECT_P','PWR_OUT_P','R_2010_5025Metric',0)
R6.Flip(R6.GetPosition(), pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
C13=add_c('C13','1uF 50V',17.00,56.00,'PWR_OUT_P','PWR_OUT_N','C_1206_3216Metric',90)
C14=add_c('C14','10uF 50V',20.50,56.00,'PWR_OUT_P','PWR_OUT_N','C_1210_3225Metric',90)
for cap in (C13, C14):
    cap.Flip(cap.GetPosition(), pcbnew.FLIP_DIRECTION_TOP_BOTTOM)

# Reset and SPI pulls.
add_r('R1','10k',17.00,5.20,'3V3','CS_N')
add_r('R2','10k',17.00,7.10,'3V3','RESET_N')
add_r('R3','10k',17.00,9.00,'3V3','IRQ_N')
add_r('R4','12.4k 1%',6.00,15.00,'RBIAS','GND')

# 25 MHz crystal and load caps.
Y1=add_fp('Y1','ABM8G-25.000MHZ-D4Y-T','Crystal','Crystal_SMD_3225-4Pin_3.2x2.5mm',7.40,6.10,0,{1:'XTI',2:None,3:'XTO',4:None})
add_c('C1','15pF C0G',6.00,8.40,'XTI','GND','C_0402_1005Metric')
add_c('C2','15pF C0G',10.80,5.00,'XTO','GND','C_0402_1005Metric')

# LAN8651 reference power decoupling and CCOMP.
add_c('C3','4.7uF',6.80,12.10,'CCOMP','GND','C_0805_2012Metric',90)
add_c('C4','10uF',16.50,16.50,'3V3','GND','C_0805_2012Metric')
add_c('C5','100nF',17.30,13.50,'3V3','GND')
add_c('C6','10nF',17.30,11.30,'3V3','GND')
# Separate analog bypass cluster on the back to keep clear of the host SPI pullups.
C7=add_c('C7','10uF',16.65,8.80,'VDDA','GND','C_0805_2012Metric')
C8=add_c('C8','100nF',16.50,11.00,'VDDA','GND')
C9=add_c('C9','10nF',16.50,13.20,'VDDA','GND')
for fp in (C7,C8,C9): fp.Flip(pt(16.50,pcbnew.ToMM(fp.GetPosition().y)), True)
FB=add_r('FB1','Ferrite bead',19.00,15.50,'3V3','VDDA','R_0603_1608Metric',90)
FB.Flip(pt(19.00,15.50), True)

# T1S medium-dependent interface. Use series caps, CMC, ESD, selectable 100-ohm end termination.
add_c('C10','100nF 100V',8.80,17.00,'PHY_P','PAIR_P','C_0805_2012Metric',90)
add_c('C11','100nF 100V',13.20,17.00,'PHY_N','PAIR_N','C_0805_2012Metric',90)
add_fp('L1','ACT1210D-131-2P-TL00','Filter','CMC_TDK_ACT1210D_3.2x2.5mm',12.20,20.80,0,
       {1:'PAIR_P',2:'PAIR_N',3:'T1S_N',4:'T1S_P'})
add_fp('D1','EZA-EG3W11AV','Diode_SMD','D_0603_1608Metric',6.00,26.00,0,{1:'T1S_P',2:'GND'})
add_fp('D2','EZA-EG3W11AV','Diode_SMD','D_0603_1608Metric',17.00,26.00,0,{1:'T1S_N',2:'GND'})
# Termination resistor is open-ended when selector is parked at 2-3.
add_r('R5','100R 1% 0.25W',6.00,18.50,'TERM_RES','T1S_N','R_1206_3216Metric',90,dnp=False)
# DC-block the selectable bus termination so a powered pair cannot feed 24 V
# through the 100-ohm load. Use 100 V rating for margin above the bus voltage.
CTERM=add_c('C12','100nF 100V',3.70,19.60,'TERM_SW','TERM_RES','C_0603_1608Metric',90)

# Ground pours connect the host ground pins, PHY exposed pad, and local bypasses.
def add_zone(netname, layer):
    z=pcbnew.ZONE(board); z.SetNet(nets[netname]); z.SetLayer(layer)
    z.SetLocalClearance(mm(0.20)); z.SetThermalReliefGap(mm(0.25)); z.SetThermalReliefSpokeWidth(mm(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    outline=z.Outline(); outline.NewOutline()
    for x,y in [(0.5,0.5),(22.5,0.5),(22.5,34.5),(0.5,34.5)]: outline.Append(pt(x,y))
    board.Add(z)
# Four-layer stack intent: top signal/ground pour, inner-1 ground plane,
# inner-2 3V3 plane, bottom signal routing. Power tab is deliberately left
# without planes; only the two T1S conductors cross the breakaway neck.
add_zone('GND',pcbnew.F_Cu)
add_zone('GND',pcbnew.In1_Cu)
add_zone('3V3',pcbnew.In2_Cu)

# Main 23 x 35 mm module with an optional sidecar tab for T1S in/through and
# a separate 24 V terminal.
# The tab joins through a narrow neck. Non-plated mouse-bite holes are added
# after routing; the two bus traces pass through the clear middle of the row.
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
                                 'L2','L3','D3','R6','C13','C14'):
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
        blocked=[set(s) for s in global_tracks]; via_block=set(global_vias)
        for ix,iy in global_vias:
            for li in (0,1):
                for ax in range(-6,7):
                    for ay in range(-6,7):
                        if ax*ax+ay*ay<=36 and 0<=ix+ax<=nx and 0<=iy+ay<=ny:
                            blocked[li].add((ix+ax,iy+ay)); via_block.add((ix+ax,iy+ay))
        for _,pad,pnet,x,y,sx,sy,avail in pads:
            ix0,iy0=cell(x-sx,y-sy); ix1,iy1=cell(x+sx,y+sy)
            if pnet != net:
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
    route_order=[n for n in nets if n not in ('GND','3V3','T1S_N','TERM_SW','TERM_RES','MISO','CS_N','RBIAS')]+['3V3']
    for net in route_order:
        eps=[p for p in pads if p[2]==net]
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
# XTO leaves the south edge of U1 on the top layer, then uses a bottom-layer
# corridor east of the IRQ breakout to reach the crystal's XTO pad.
via('XTO',11.14,15.13)
track('XTO',pcbnew.F_Cu,[padxy(U1,28),(11.14,15.13)],0.15)
via('XTO',8.50,4.20)
track('XTO',pcbnew.B_Cu,[(11.14,15.13),(11.65,14.40),(13.40,14.40),(13.40,4.20),(8.50,4.20)],0.18)
track('XTO',pcbnew.F_Cu,[(8.50,4.20),padxy(Y1,3)],0.15)
# Drill the mouse-bite line after coarse routing so the router only sees the
# main 23 mm envelope. These are NPTH holes, not routed Edge.Cuts circles.
for i,x in enumerate((7.30,8.50,11.50,12.70,15.70),start=1):
    add_fp('MB%d'%i,'MOUSE BITE','Breakaway','MouseBite_0.6mm',x,36.5)
# Route the termination jumper through its series DC-blocking capacitor,
# leaving JTERM northward to stay clear of the bus-positive route below it.
track('TERM_SW',pcbnew.F_Cu,[padxy(JTERM,2),(4.04,21.80),padxy(CTERM,1)],0.18)
track('TERM_RES',pcbnew.F_Cu,[padxy(next(f for f in board.GetFootprints() if f.GetReference()=='R5'),1),
                              (4.70,19.30),padxy(CTERM,2)],0.18)
# SCLK escapes north of the adjacent SPI fanouts, then uses B.Cu to reach J1.
via('SCLK',3.00,11.12)
track('SCLK',pcbnew.F_Cu,[padxy(J1,4),(3.00,11.12)],0.18)
via('SCLK',7.50,8.00)
track('SCLK',pcbnew.B_Cu,[(3.00,11.12),(5.95,8.55),(6.65,7.92),(7.50,8.00)],0.18)
track('SCLK',pcbnew.F_Cu,[padxy(U1,12),(11.75,8.4625),(11.75,8.00),(7.50,8.00)],0.15)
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
# RBIAS escapes from R4 below the QFN, then approaches pin 26 from the south
# so it does not cross the adjacent VDDA pin 25.
track('RBIAS',pcbnew.F_Cu,[padxy(next(f for f in board.GetFootprints() if f.GetReference()=='R4'),1),
                           (5.15,15.70),(6.90,16.20),(8.10,15.00),(9.98,15.00),(10.25,14.60),padxy(U1,26)],0.15)
# PHY_N detours around C11's PAIR_N pad and enters the PHY-side pad from below.
C11=next(f for f in board.GetFootprints() if f.GetReference()=='C11')
track('PHY_N',pcbnew.F_Cu,[padxy(U1,31),(12.78,14.70),(13.02,15.14),(14.20,15.14),(14.20,18.50),(13.20,18.50),padxy(C11,1)],0.15)
# LAN8651 exposed-pad thermal/ground via field; all vias are GND and connect
# the exposed pad/top pour to the inner-1 ground plane.
for x,y in [(10.90,11.20),(12.10,11.20),(10.90,12.40),(12.10,12.40)]: via('GND',x,y)
# Explicit T1S_N route exits below the choke on F.Cu, then uses B.Cu to reach
# the ESD device and field connector without crossing the T1S_P escape.
l1pin=padxy(next(f for f in board.GetFootprints() if f.GetReference()=='L1'),3)
d2pin=padxy(next(f for f in board.GetFootprints() if f.GetReference()=='D2'),1)
via('T1S_N',*l1pin); via('T1S_N',15.30,26.00)
track('T1S_N',pcbnew.F_Cu,[(15.30,26.00),d2pin],0.18)
track('T1S_N',pcbnew.B_Cu,[l1pin,(15.30,26.00)],0.18)
track('T1S_N',pcbnew.B_Cu,[l1pin,padxy(J3,2)],0.18)
r5=next(f for f in board.GetFootprints() if f.GetReference()=='R5')
via('T1S_N',7.00,17.00)
track('T1S_N',pcbnew.F_Cu,[padxy(r5,2),(7.00,17.00)],0.18)
track('T1S_N',pcbnew.B_Cu,[(7.00,17.00),l1pin],0.18)
# Only the two T1S rails cross the snap line. Route around the reversed
# through-terminal pads so each bus port retains the same pin numbering.
track('T1S_P', pcbnew.B_Cu, [padxy(J3,1), (9.75,37.45), (8.7,38.5),
                            (8.7,45.0), (9.75,46.05), (9.75,62.8),
                            (12.0,62.8), padxy(bench_headers['J4'],1), padxy(J4,1)], 0.60)
track('T1S_N', pcbnew.B_Cu, [padxy(J3,2), (14.25,31.50),
                            (14.25,37.8), (16.25,39.8), (16.25,46.0),
                            (14.25,48.0), (14.25,51.0), (13.65,51.6)], 0.60)
via('T1S_N', 13.65, 51.6)
track('T1S_N', pcbnew.In1_Cu, [(13.65,51.6),(16.6,51.6),(18.94,53.94),
                               padxy(bench_headers['J4'],2)], 0.60)
track('T1S_N', pcbnew.B_Cu, [padxy(bench_headers['J4'],2),(18.94,63.81),padxy(J4,2)], 0.60)
via('T1S_N', 16.25, 44.9)
track('T1S_N', pcbnew.In1_Cu, [(16.25,44.9),(12.7,44.9),padxy(J5,2)], 0.60)
via('T1S_P', 9.75, 47.0)
track('T1S_P', pcbnew.In2_Cu, [(9.75,47.0),(13.15,47.0),(14.4,45.75),padxy(J5,1)], 0.60)
track('T1S_P', pcbnew.F_Cu, [(9.75,47.0), (6.25,47.0), padxy(L2,1)], 0.70)
via('T1S_N', 15.25, 47.0)
track('T1S_N', pcbnew.F_Cu, [(15.25,47.0), (18.0,47.0), padxy(L3,1)], 0.70)
track('PWR_AC_P', pcbnew.F_Cu, [padxy(L2,2), padxy(D3,'B')], 0.50)
track('PWR_AC_N', pcbnew.F_Cu, [padxy(L3,2), padxy(D3,'A')], 0.50)

# The low-profile resistor and filter capacitors use the back. Keep the
# inductors, bridge, and plug-in connectors together on the front.
rect_top = (11.8,60.25)
rect_back = (2.0,56.50)
positive_tap = (17.50,58.65)
filter_positive = (15.65,54.525)
return_tap = (14.90,58.65)
resistor_tap = (8.65,55.25)
for net, position in (('RECT_P', rect_top), ('RECT_P', rect_back),
                      ('PWR_OUT_P', resistor_tap),
                      ('PWR_OUT_P', filter_positive),
                      ('PWR_OUT_N', return_tap)):
    via(net, *position)
track('RECT_P', pcbnew.F_Cu, [padxy(D3,'P'), rect_top], 0.50)
track('RECT_P', pcbnew.In2_Cu, [rect_top,(8.5,56.95),(2.0,56.95),rect_back], 0.60)
track('RECT_P', pcbnew.B_Cu, [rect_back, padxy(R6,1)], 0.50)
track('PWR_OUT_P', pcbnew.B_Cu, [padxy(R6,2),resistor_tap], 0.50)
track('PWR_OUT_P', pcbnew.B_Cu, [filter_positive,padxy(C13,1),padxy(C14,1)], 0.50)
track('PWR_OUT_N', pcbnew.F_Cu, [padxy(D3,'N'),return_tap], 0.50)
track('PWR_OUT_N', pcbnew.B_Cu, [return_tap,(16.075,57.475),padxy(C13,2),padxy(C14,2)], 0.50)
track('PWR_OUT_P', pcbnew.In2_Cu, [resistor_tap,(11.0,55.25),(13.55,57.8),(15.9,57.8),(16.75,58.65),positive_tap], 0.60)
track('PWR_OUT_P', pcbnew.In2_Cu, [(15.9,57.8),(16.2,57.5),(16.2,54.75),filter_positive], 0.60)
track('PWR_OUT_P', pcbnew.B_Cu, [padxy(R6,2),(7.4125,57.5),(5.4125,59.5),(3.16,59.5),padxy(J8,1)], 0.60)
track('PWR_OUT_N', pcbnew.In1_Cu, [return_tap,(15.275,56.6),(8.4,56.6),(7.1,55.3),
                                  (7.1,46.85),padxy(J6,2)], 0.65)
track('PWR_OUT_N', pcbnew.In1_Cu, [(7.1,55.3),(5.70,56.7),padxy(J8,2)], 0.60)

# A single shunt selects one source. The center pad is the DC output.
track('PWR_OUT_P', pcbnew.In2_Cu, [positive_tap,(20.3,58.65),(21.1,59.45),padxy(J15,1)], 0.60)
track('REG_OUT', pcbnew.In2_Cu, [padxy(J8,3),(8.24,62.7),(9.24,63.7),
                                 (19.1,63.7),(19.1,67.23),padxy(J15,3)], 0.60)
track('DC_OUT', pcbnew.In1_Cu, [padxy(J15,2),(18.9,66.69),(18.9,67.55),
                                (17.7,68.75),(2.0,68.75),(0.95,67.7),
                                (0.95,45.3),padxy(J6,1)], 0.65)

# The bench headers parallel their screw terminals pin for pin.
for net, pin in (('T1S_P', 1), ('T1S_N', 2)):
    track(net, pcbnew.In2_Cu, [padxy(J3,pin),padxy(bench_headers['J3'],pin)], 0.50)
track('T1S_P', pcbnew.In2_Cu, [padxy(J5,1),(16.4,41.1),padxy(bench_headers['J5'],1)], 0.50)
track('T1S_N', pcbnew.B_Cu, [(16.25,43.64),padxy(bench_headers['J5'],2)], 0.50)
track('DC_OUT', pcbnew.In1_Cu, [(0.95,49.9),padxy(bench_headers['J6'],1)], 0.50)
track('PWR_OUT_N', pcbnew.In1_Cu, [(7.1,52.44),padxy(bench_headers['J6'],2)], 0.50)
# Tie the three backside VDDA bypass ground pads to the inner-1 plane and the
# top-side ground pour with one short B.Cu trunk and a stitching via.
via('GND',18.00,11.00)
track('GND',pcbnew.B_Cu,[padxy(C7,2),padxy(C8,2),padxy(C9,2)],0.18)
track('GND',pcbnew.B_Cu,[padxy(C8,2),(18.00,11.00)],0.18)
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

via('XTI',6.10,7.60)
track('XTI',pcbnew.F_Cu,[padxy(Y1,1),(6.10,7.60)],0.15)
via('XTI',10.61,15.78)
track('XTI',pcbnew.In1_Cu,[(6.10,7.60),(6.10,8.90),(10.10,13.55),(10.61,15.78)],0.15)
track('XTI',pcbnew.F_Cu,[padxy(U1,27),(10.69,14.65),(10.53,15.05),(10.53,15.30),(10.61,15.78)],0.15)
# Connect the host 3.3 V plane to the PHY, pull-up and bypass network.
for ref, pin, entry in (
    ('U1', 4, (14.90, 12.05)), ('U1', 17, (8.55, 9.85)),
    ('C4', 1, (15.0, 16.80)), ('C6', 1, (16.525, 12.30)),
    ('FB1', 1, (18.35, 14.675)), ('R3', 1, (14.65, 9.30)),
):
    fp = next(f for f in board.GetFootprints() if f.GetReference() == ref)
    track('3V3', fp.GetLayer(), [padxy(fp, pin), entry], 0.18 if ref != 'U1' else 0.15)
    via('3V3', *entry)
track('3V3', pcbnew.F_Cu, [padxy(U1, 7), (14.90, 10.55), (14.90, 12.05)], 0.15)
track('3V3', pcbnew.F_Cu, [padxy(board.FindFootprintByReference('C5'), 1), (16.525, 12.30)], 0.18)

# Feed both VDDA pins from the filtered side of FB1 through the bypass bank.
for item in list(board.GetTracks()):
    if item.GetNetname() == 'PHY_P':
        board.Remove(item)
analog_entries = [(9.20, 14.24), (11.75, 15.82)]
for pin, entry in zip((25, 29), analog_entries):
    escape = [(11.725, 14.80), (11.725, 15.50)] if pin == 29 else []
    track('VDDA', pcbnew.F_Cu, [padxy(U1, pin), *escape, entry], 0.15)
    via('VDDA', *entry)
track('VDDA', pcbnew.B_Cu, [padxy(C7, 1), padxy(C8, 1), padxy(C9, 1)], 0.22)
analog_tap = (15.0, 13.20)
track('VDDA', pcbnew.B_Cu, [padxy(C9, 1), analog_tap], 0.22)
via('VDDA', *analog_tap)
track('VDDA', pcbnew.In2_Cu, [analog_entries[0], (13.8, 14.24), analog_tap], 0.25)
track('VDDA', pcbnew.In1_Cu, [analog_entries[1], (14.0, 15.82), (15.0, 14.82), analog_tap], 0.25)

# Stitch the outer ground pour to the inner plane on the main board.
via('GND', 6.89, 8.56)

via('PHY_P', 12.315, 15.10)
via('PHY_P', 9.90, 17.95)
track('PHY_P', pcbnew.F_Cu, [padxy(U1, 30), (12.315, 15.10)], 0.15)
track('PHY_P', pcbnew.In2_Cu, [(12.315, 15.10), (12.43, 15.45), (12.43, 16.55), (11.03, 17.95), (9.90, 17.95)], 0.18)
track('PHY_P', pcbnew.F_Cu, [(9.90, 17.95), padxy(board.FindFootprintByReference('C10'), 1)], 0.18)
route_inner('MISO',U1,10,J2,6,pcbnew.In1_Cu,(0,-0.90))

# The generator emits editable CAD for prototype review.
# Mirror the single-row host headers across their pin axes. Their holes and
# pin assignments stay in place, with the long pins facing the ESP socket.
for header in (J1, J2):
    header.Flip(header.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)

# Save, reload, and fill the ground pours. KiCad's zone filler expects a loaded
# board and an explicit ZONES vector in pcbnew 9.0.
pcbnew.SaveBoard(OUT,board)
filled=pcbnew.LoadBoard(OUT)
zone_list=pcbnew.ZONES()
for z in filled.Zones(): zone_list.push_back(z)
pcbnew.ZONE_FILLER(filled).Fill(zone_list)
pcbnew.SaveBoard(OUT,filled)
print('Wrote',OUT,'footprints=',len(list(board.GetFootprints())),'nets=',len(nets))
