"""DressCheck v3, 35 x 35 mm square: single source of truth. Schematic x,y in 1.27 mm steps.
Board positions: fixed ones are here, the rest come from place.json (written by place.py)."""
import os,json
R4="Resistor_SMD:R_0402_1005Metric"; C4="Capacitor_SMD:C_0402_1005Metric"; C6="Capacitor_SMD:C_0603_1608Metric"
S5="Package_TO_SOT_SMD:SOT-23-5"; S3="Package_TO_SOT_SMD:SOT-23"; S6="Package_TO_SOT_SMD:SOT-23-6"; SC70="Package_TO_SOT_SMD:SOT-353_SC-70-5"; LF="LED_SMD:LED_0603_1608Metric"; V="dresscheck_v3:"
# underside snaps: number -> board x, y, net
SNAPS={1:(104,131,"GND"),2:(131,109.5,"S_EXC"),3:(131,119,"S_CENTER"),4:(131.25,131,"S_EDGE"),5:(116,119.6,"T_WOUND"),6:(114,131,"T_SKIN"),7:(104,109.5,"PH_WE"),8:(104,119,"PH_REF")}
SC=(117.5,117.5)
P={}; NEAR=[]
DNP={"R3"}  # left off: without it the charger cannot run. Fit only once the charging firmware is written and tested
def add(ref,sym,val,fp,pins,sch,pcb=None,near=None):
    P[ref]=dict(sym=sym,val=val,fp=fp,pins={str(k):v for k,v in pins.items()},sch=sch,pcb=pcb)
    if near: NEAR.append((ref,)+near)
def R(ref,val,a,b,sch,near=None): add(ref,"Device:R",val,R4,{1:a,2:b},sch,None,near)
def C(ref,val,a,sch,fp=C4,near=None,b="GND"): add(ref,"Device:C",val,fp,{1:a,2:b},sch,None,near)
# --- USB
add("J1","Connector:USB_C_Receptacle_USB2.0_16P","USB-C","Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12",dict(A1="GND",A12="GND",B1="GND",B12="GND",SH="GND",A4="VBUS",A9="VBUS",B4="VBUS",B9="VBUS",A5="CC1",B5="CC2",A6="USB_DP",B6="USB_DP",A7="USB_DM",B7="USB_DM"),(28,40),(122.7,131.8,0,"F"))
R("R1","5k1","CC1","GND",(54,58)); R("R2","5k1","CC2","GND",(64,58))
add("U6","Power_Protection:USBLC6-2SC6","USBLC6-2SC6",S6,{1:"USB_DP",6:"USB_DP",2:"GND",5:"VBUS",3:"USB_DM",4:"USB_DM"},(60,34),None,("J1",))
# --- charger, off unless the processor enables it
C("C1","4u7","VBUS",(86,58),C6,("U1",))
add("U1","Battery_Management:MCP73831-2-OT","MCP73831-2-OT",S5,{1:"CHG_STAT",2:"GND",3:"VBAT",4:"VBUS",5:"PROG"},(104,38))
R("R3","20k","PROG","PROG_SW",(92,58),("U1",)); add("Q5","Transistor_FET:BSS138","BSS138",S3,{1:"CHG_EN",2:"GND",3:"PROG_SW"},(124,66)); R("R29","100k","CHG_EN","GND",(110,72))
C("C2","4u7","VBAT",(116,54),C6,("U1",)); R("R4","1k","VBUS","CHG_A",(128,28)); add("D1","Device:LED","CHARGE",LF,{1:"CHG_STAT",2:"CHG_A"},(136,50))
# --- power path + 3.3 V
add("D5","Diode:MBR0520LT","MBR0520LT","Diode_SMD:D_SOD-123",{1:"VSYS",2:"VBUS"},(166,24))
add("Q2","Transistor_FET:AO3401A","AO3401A",S3,{1:"VBUS",2:"VSYS",3:"VBAT"},(166,42)); R("R17","100k","VBUS","GND",(152,58))
C("C3","10u","VSYS",(176,58),C6,("U2",)); add("U2","Regulator_Linear:AP2112K-3.3","AP2112K-3.3",S5,{1:"VSYS",2:"GND",3:"VSYS",5:"+3V3"},(196,38)); C("C4","10u","+3V3",(214,58),C6,("U2",))
R("R5","470k","VBAT","VBAT_SENSE",(236,32)); R("R6","470k","VBAT_SENSE","GND",(236,66)); C("C14","100n","VBAT_SENSE",(250,66),C4,("U3",))
add("TH1","Device:Thermistor_NTC","100k CELL","Resistor_SMD:R_0603_1608Metric",{1:"T_CELL",2:"GND"},(276,66)); R("R35","100k","+3V3","T_CELL",(276,32))
# --- processor
G={str(n):"GND" for n in [1,2,11,14]+list(range(36,54))}
add("U3",V+"ESP32-C3-MINI-1","ESP32-C3-MINI-1",V+"ESP32-C3-MINI-1",{**G,3:"+3V3",5:"RED_N",6:"T_CELL",8:"EN_MCU",12:"M_CENTER",13:"M_EDGE",16:"EXC_DRV",18:"VBAT_SENSE",19:"MOTOR_PWM",20:"SDA",21:"SCL",22:"GRN_N",23:"BTN",26:"USB_DM",27:"USB_DP",30:"CHG_EN",31:"M_SINK"},(70,116),(117.5,111.1,0,"F"))
C("C5","10u","+3V3",(16,96),C6,("U3","3")); C("C6","100n","+3V3",(28,96),C4,("U3","3"))
R("R7","10k","+3V3","EN_MCU",(16,122)); C("C7","1u","EN_MCU",(28,122),C4,("U3","8"))
R("R20","10k","+3V3","RED_N",(16,146)); R("R19","10k","+3V3","GRN_N",(28,146)); R("R18","10k","+3V3","BTN",(40,146))
add("SW1","Switch:SW_Push","NEW DRESSING / BOOT","Button_Switch_SMD:SW_SPST_B3U-1000P",{1:"BTN",2:"GND"},(110,100),(129.7,104.0,90,"F"))
R("R25","1k","+3V3","RED_A",(114,118)); add("D6","Device:LED","RED",LF,{1:"RED_N",2:"RED_A"},(114,142)); R("R36","1k","+3V3","GRN_A",(134,118)); add("D7","Device:LED","GREEN",LF,{1:"GRN_N",2:"GRN_A"},(134,142),None,("D6",))
# --- 16-bit ADC: two temperatures + pH
add("U4","Analog_ADC:ADS1115IDGS","ADS1115IDGS","Package_SO:MSOP-10_3x3mm_P0.5mm",{1:"GND",3:"GND",4:"T_WOUND",5:"T_SKIN",6:"PH_OUT",7:"PH_BIAS",8:"+3V3",9:"SDA",10:"SCL"},(222,116))
C("C8","100n","+3V3",(246,96),C4,("U4","8")); R("R12","10k 0.1%","+3V3","T_WOUND",(180,98)); R("R13","10k 0.1%","+3V3","T_SKIN",(192,98)); R("R21","4k7","+3V3","SDA",(244,118)); R("R22","4k7","+3V3","SCL",(256,118))
# --- moisture: every electrode can be let go, so nothing disturbs the pH reading
R("R26","470R","EXC_DRV","EXC",(180,134)); R("R10","4k7","M_CENTER","M_SINK",(194,134)); R("R11","4k7","M_EDGE","M_SINK",(208,134))
# why: block steady current through the wet pad if the firmware ever stops with the drive on
C("C24","1u","EXC",(180,152),C4,None,"S_EXC"); C("C25","1u","M_CENTER",(194,152),C4,None,"S_CENTER"); C("C26","1u","M_EDGE",(208,152),C4,None,"S_EDGE")
# --- pH front end
R("R33","100k","+3V3","VMID",(14,178)); R("R34","100k","VMID","GND",(14,200)); C("C21","100n","VMID",(26,200))
add("U5","Amplifier_Operational:MCP6001x-LT","MCP6001",SC70,{1:"PH_BIAS",2:"GND",3:"VMID",4:"PH_BIAS",5:"+3V3"},(50,182)); R("R30","1k","PH_BIAS","PH_REF",(68,196)); C("C22","100n","+3V3",(40,204),C4,("U5","5"))
R("R31","10k","PH_WE","PH_IN",(84,178),("U7","3")); C("C19","1n","PH_IN",(84,200),C4,("U7","3"))
add("U7","Amplifier_Operational:MCP6001x-LT","MCP6001",SC70,{1:"PH_BUF",2:"GND",3:"PH_IN",4:"PH_BUF",5:"+3V3"},(108,182)); C("C23","100n","+3V3",(98,204),C4,("U7","5"))
R("R32","1k","PH_BUF","PH_OUT",(126,178)); C("C20","100n","PH_OUT",(126,200),C4,("U4","6"))
# --- coin cell + protection
TP3="TestPoint:TestPoint_Pad_3.0x3.0mm"
add("J2","Connector_Generic:Conn_01x01","CELL +",TP3,{1:"CELL_P"},(150,178),(102.6,102.6,0,"F")); add("J3","Connector_Generic:Conn_01x01","CELL -",TP3,{1:"CELL_N"},(150,198),(132.4,125,0,"F"))
add("Q6","Transistor_FET:AO3401A","AO3401A",S3,{1:"CELL_N",2:"VBAT",3:"CELL_P"},(166,184)); C("C17","100u","VBAT",(182,200),"Capacitor_SMD:C_1206_3216Metric")
R("R27","100R","VBAT","PROT_VCC",(182,176)); C("C16","100n","PROT_VCC",(194,200),C4,("U8","5"),"CELL_N")
add("U8","Battery_Management:DW01A","DW01A",S6,{1:"OD",2:"CS",3:"OC",5:"PROT_VCC",6:"CELL_N"},(212,180)); R("R28","1k","CS","GND",(230,182))
add("Q7","Transistor_FET:AO3400A","AO3400A",S3,{1:"OD",2:"CELL_N",3:"FET_D"},(208,206)); add("Q8","Transistor_FET:AO3400A","AO3400A",S3,{1:"OC",2:"GND",3:"FET_D"},(228,206))
# --- motor
R("R15","10k","MOTOR_PWM","MOTOR_GATE",(246,150)); R("R16","100k","MOTOR_GATE","GND",(254,172)); add("Q1","Transistor_FET:AO3400A","AO3400A",S3,{1:"MOTOR_GATE",2:"GND",3:"MOTOR_N"},(270,168)); add("D3","Diode:1N4148W","1N4148WS","Diode_SMD:D_SOD-323",{1:"+3V3",2:"MOTOR_N"},(284,152)); add("M1","Motor:Motor_DC","COIN 10mm",V+"Motor_Coin_10mm",{1:"+3V3",2:"MOTOR_N"},(300,166),(110,125,0,"F"))
add("J4","Connector_Generic:Conn_01x08","GAUZE SNAPS",V+"GauzeSnaps_8_keyed",{k:v[2] for k,v in SNAPS.items()},(286,116),(SC[0],SC[1],0,"F"))
j=os.path.join(os.path.dirname(os.path.abspath(__file__)),"place.json"); place=json.load(open(j)) if os.path.exists(j) else {}
for r,p in P.items():
    p["fixed"]=p["pcb"] is not None
    if not p["fixed"]: p["pcb"]=tuple(place.get(r,(150,100,0)))[:3]+("F",)
FLAGS=["VBUS","GND","VSYS","CELL_N","PROT_VCC"]
TITLES=[(12,14,"USB-C"),(84,14,"CHARGER (OFF UNTIL PROCESSOR ALLOWS IT)"),(150,14,"POWER PATH + 3.3 V"),(228,14,"BATTERY LEVEL + CELL TEMPERATURE"),(12,82,"PROCESSOR"),(108,82,"BUTTON + STATUS LIGHTS"),(174,82,"TEMPERATURE + pH ADC, MOISTURE DRIVE"),(270,82,"GAUZE CONTACTS"),(12,164,"pH ELECTRODE AMPLIFIER"),(144,164,"COIN CELL + PROTECTION"),(242,136,"VIBRATION MOTOR")]
