"""J1850 VPW <-> CAN bridge, rev C: STM32G031K8 (J1850 VPW) + discrete VPW transceiver + ESP32 + TCAN334G."""

PROJECT = "J1850_CAN_Bridge"

def _stm32_pins():
    used_left = [("4", "VDD/VDDA"), ("6", "PF2-NRST"), ("24", "PA13/SWDIO"), ("25", "PA14-BOOT0/SWCLK"),
                 ("5", "VSS/VSSA"), ("33", "EP")]
    used_right = [("27", "PB3 (VPW_TX)"), ("28", "PB4 (VPW_RX)"), ("12", "PA5/SPI1_SCK"), ("13", "PA6/SPI1_MISO"),
                  ("14", "PA7/SPI1_MOSI"), ("11", "PA4/SPI1_NSS"), ("7", "PA0 (DRDY)"),
                  ("15", "PB0 (J1850)"), ("16", "PB1"), ("29", "PB5")]
    names = {1: "PB9", 2: "PC14", 3: "PC15", 8: "PA1", 9: "PA2", 10: "PA3", 26: "PA15",
             17: "PB2", 18: "PA8", 19: "PA9/USART1_TX", 20: "PC6", 21: "PA10/USART1_RX", 22: "PA11[PA9]",
             23: "PA12[PA10]", 30: "PB6", 31: "PB7", 32: "PB8"}
    spare = [(str(k), v) for k, v in sorted(names.items())]
    return used_left + spare[:10], used_right + spare[10:]

_L, _R = _stm32_pins()

SYMBOLS = {
    "R": {"kind": "R"}, "C": {"kind": "C"}, "L": {"kind": "L"}, "D": {"kind": "D"},
    "LED": {"kind": "LED"}, "TVS": {"kind": "TVS"}, "SW": {"kind": "SW"}, "MH": {"kind": "MH"},
    "LMR16006": {"kind": "box", "w": 12.7,
        "left": [("5", "VIN"), ("4", "SHDN"), ("2", "GND")], "right": [("1", "CB"), ("6", "SW"), ("3", "FB")]},
    "REG78L": {"kind": "box", "w": 12.7, "left": [("3", "IN"), ("2", "GND")], "right": [("1", "OUT")]},
    "NPN": {"kind": "box", "w": 7.62, "left": [("1", "B")], "right": [("3", "C"), ("2", "E")]},
    "PNP": {"kind": "box", "w": 7.62, "left": [("1", "B")], "right": [("3", "E"), ("2", "C")]},
    "PNP23": {"kind": "box", "w": 7.62, "left": [("1", "B")], "right": [("3", "C"), ("2", "E")]},
    "PMOS": {"kind": "box", "w": 10.16, "left": [("2", "S")], "right": [("3", "D"), ("1", "G")]},
    "DPMOS": {"kind": "box", "w": 12.7,
        "left": [("1", "S1"), ("2", "G1"), ("3", "D2")],
        "right": [("6", "D1"), ("5", "G2"), ("4", "S2")]},
    "DNMOS": {"kind": "box", "w": 12.7,
        "left": [("1", "S1"), ("2", "G1"), ("3", "D2")],
        "right": [("6", "D1"), ("5", "G2"), ("4", "S2")]},
    "TLV3691": {"kind": "box", "w": 12.7,
        "left": [("1", "IN+"), ("3", "IN-")],
        "right": [("4", "OUT"), ("5", "V+"), ("2", "GND")]},
    "LM393": {"kind": "box", "w": 12.7,
        "left": [("3", "IN1+"), ("2", "IN1-"), ("6", "IN2-"), ("5", "IN2+")],
        "right": [("1", "OUT1"), ("7", "OUT2"), ("8", "VCC"), ("4", "GND")]},
    "STM32G031K8U6": {"kind": "box", "w": 35.56, "left": _L, "right": _R},
    "ESP32_WROOM_32E": {"kind": "box", "w": 30.48,
        "left": [("2", "3V3"), ("3", "EN"), ("1", "GND"), ("15", "GND"), ("38", "GND"), ("39", "GND_PAD"),
                 ("4", "SENSOR_VP/IO36"), ("5", "SENSOR_VN/IO39"), ("6", "IO34"), ("7", "IO35"),
                 ("17", "SD2/IO9"), ("18", "SD3/IO10"), ("19", "CMD/IO11"), ("20", "CLK/IO6"),
                 ("21", "SD0/IO7"), ("22", "SD1/IO8"), ("32", "NC")],
        "right": [("25", "IO0"), ("35", "TXD0/IO1"), ("24", "IO2"), ("34", "RXD0/IO3"), ("26", "IO4"),
                  ("29", "IO5"), ("14", "IO12"), ("16", "IO13"), ("13", "IO14"), ("23", "IO15"),
                  ("27", "IO16/RX2"), ("28", "IO17/TX2"), ("30", "IO18"), ("31", "IO19"), ("33", "IO21"),
                  ("36", "IO22"), ("37", "IO23"), ("10", "IO25"), ("11", "IO26"), ("12", "IO27"),
                  ("8", "IO32"), ("9", "IO33")]},
    "TCAN334": {"kind": "box", "w": 15.24,
        "left": [("3", "VCC"), ("1", "TXD"), ("4", "RXD"), ("8", "STB"), ("2", "GND")],
        "right": [("7", "CANH"), ("6", "CANL"), ("5", "SHDN")]},
    "PESD2CAN": {"kind": "box", "w": 10.16, "left": [("2", "CANH"), ("1", "CANL")], "right": [("3", "GND")]},
    "USB_C": {"kind": "box", "w": 12.7,
        "left": [("A1", "GND"), ("A12", "GND"), ("B1", "GND"), ("B12", "GND"), ("S1", "SHIELD")],
        "right": [("A4", "VBUS"), ("A9", "VBUS"), ("B4", "VBUS"), ("B9", "VBUS"), ("A5", "CC1"), ("B5", "CC2"),
                  ("A6", "D+"), ("B6", "D+"), ("A7", "D-"), ("B7", "D-"), ("A8", "SBU1"), ("B8", "SBU2")]},
    "USBLC6": {"kind": "box", "w": 10.16,
        "left": [("1", "I/O1"), ("6", "I/O1"), ("3", "I/O2"), ("4", "I/O2")], "right": [("5", "VBUS"), ("2", "GND")]},
    "CH340C": {"kind": "box", "w": 20.32,
        "left": [("16", "VCC"), ("4", "V3"), ("5", "UD+"), ("6", "UD-"), ("15", "R232"), ("1", "GND")],
        "right": [("2", "TXD"), ("3", "RXD"), ("13", "~DTR"), ("14", "~RTS"), ("9", "~CTS"), ("10", "~DSR"),
                  ("11", "~RI"), ("12", "~DCD"), ("7", "NC"), ("8", "~OUT")]},
    "CONN_2": {"kind": "box", "w": 7.62, "left": [("1", "1"), ("2", "2")], "right": []},
    "CONN_2R": {"kind": "box", "w": 7.62, "left": [], "right": [("1", "1"), ("2", "2")]},
    "CONN_2_REV": {"kind": "box", "w": 7.62, "left": [("2", "2"), ("1", "1")], "right": []},
    "CONN_3": {"kind": "box", "w": 7.62, "left": [("1", "1"), ("2", "2"), ("3", "3")], "right": []},
    "CONN_5": {"kind": "box", "w": 7.62, "left": [(str(i), str(i)) for i in range(1, 6)], "right": []},
    "CONN_2X5": {"kind": "box", "w": 20.32,
        "left": [("1", "NRST"), ("3", "SWIM"), ("5", "GND"), ("7", "3V3"), ("9", "5V")],
        "right": [("2", "SWCLK"), ("4", "SWDIO"), ("6", "GND"), ("8", "3V3"), ("10", "5V")]},
    "CONN_6": {"kind": "box", "w": 7.62, "left": [(str(i), str(i)) for i in range(1, 7)], "right": []},
    "DT13_08PB": {"kind": "box", "w": 12.7,
        "left": [],
        "right": [("1", "VBAT"), ("2", "GND"), ("3", "J1850"), ("4", "GND"),
                  ("5", "CANH"), ("6", "CANL"), ("7", "GND"), ("8", "NC")]},
}

FP = {
    "0603R": "Resistor_SMD:R_0603_1608Metric", "0805R": "Resistor_SMD:R_0805_2012Metric",
    "1206R": "Resistor_SMD:R_1206_3216Metric", "0603C": "Capacitor_SMD:C_0603_1608Metric",
    "0805C": "Capacitor_SMD:C_0805_2012Metric", "1206C": "Capacitor_SMD:C_1206_3216Metric",
    "LED0603": "LED_SMD:LED_0603_1608Metric", "SMA": "Diode_SMD:D_SMA", "SMB": "Diode_SMD:D_SMB",
    "SOD123": "Diode_SMD:D_SOD-123", "SOT236": "Package_TO_SOT_SMD:SOT-23-6", "SOT23": "Package_TO_SOT_SMD:SOT-23",
    "SC70": "Package_TO_SOT_SMD:SOT-353_SC-70-5",
    "SOT363": "Package_TO_SOT_SMD:SOT-363_SC-70-6",
    "SOIC8": "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
    "SOT223": "Package_TO_SOT_SMD:SOT-223-3_TabPin2", "SOT89": "Package_TO_SOT_SMD:SOT-89-3",
    "SOIC8": "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "QFN32": "Package_DFN_QFN:UFQFPN-32-1EP_5x5mm_P0.5mm_EP3.5x3.5mm",
    "WROOM": "RF_Module:ESP32-WROOM-32", "SRN6045": "Inductor_SMD:L_Bourns_SRN6045TA",
    "0805L": "Inductor_SMD:L_0805_2012Metric",
    "TB2": "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
    "TB3": "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal",
    "DT13": "J1850_CAN_Bridge:DT13-08PB",
    "HDR2": "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
    "HDR5": "Connector_PinHeader_2.54mm:PinHeader_1x05_P2.54mm_Vertical",
    "IDC2X5": "Connector_IDC:IDC-Header_2x05_P2.54mm_Vertical",
    "HDR6": "Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical",
    "USBC": "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12", "SOIC16": "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm",
    "F1206": "Fuse:Fuse_1206_3216Metric",
    "TL3342": "Button_Switch_SMD:SW_SPST_TL3342", "MH": "MountingHole:MountingHole_3.2mm_M3",
}

P = []
def part(ref, sym, val, fp, pins, mpn="", block="", dnp=False):
    P.append(dict(ref=ref, sym=sym, val=val, fp=fp, pins=pins, mpn=mpn, block=block, dnp=dnp))

# ------------------------------------------------------------------ power
B = "POWER"
part("J1", "DT13_08PB", "DT13-08PB", "DT13",
     {"1": "VBAT_IN", "2": "GND", "3": "J1850_BUS", "4": "GND",
      "5": "CANH", "6": "CANL", "7": "GND"},
     "TE DEUTSCH DT13-08PB vehicle I/O, key B, mates DT06-08SB. 1 VBAT, 2 GND, 3 J1850, 4 GND, 5 CANH, 6 CANL, 7 GND, 8 NC", B)
part("D1", "D", "SS26", "SMA", {"1": "VBAT", "2": "VBAT_IN"}, "SS26 60V 2A Schottky - reverse polarity", B)
part("D2", "TVS", "SMBJ24A", "SMB", {"1": "VBAT", "2": "GND"}, "SMBJ24A 600W TVS", B)
part("C1", "C", "10uF 50V", "1206C", {"1": "VBAT", "2": "GND"}, "X7R 1206", B)
part("C2", "C", "100nF 50V", "0603C", {"1": "VBAT", "2": "GND"}, "X7R 0603", B)
part("R1", "R", "100k", "0603R", {"1": "VBAT", "2": "BUCK_EN"}, "1% 0603", B)
part("U1", "LMR16006", "LMR16006XDDCR", "SOT236",
     {"5": "VBAT", "4": "BUCK_EN", "2": "GND", "1": "BUCK_CB", "6": "BUCK_SW", "3": "BUCK_FB"},
     "TI LMR16006XDDCR 60V 0.6A buck -> 3.3V", B)
part("C3", "C", "100nF", "0603C", {"1": "BUCK_CB", "2": "BUCK_SW"}, "X7R 0603", B)
part("D3", "D", "SS26", "SMA", {"1": "BUCK_SW", "2": "GND"}, "SS26 catch diode", B)
part("L1", "L", "22uH", "SRN6045", {"1": "BUCK_SW", "2": "+3V3"}, "Bourns SRN6045TA-220M", B)
part("R2", "R", "33.2k", "0603R", {"1": "+3V3", "2": "BUCK_FB"}, "1% (Vout=0.765*(1+33.2/10)=3.30V)", B)
part("R3", "R", "10k", "0603R", {"1": "BUCK_FB", "2": "GND"}, "1% 0603", B)
part("C4", "C", "22uF 10V", "1206C", {"1": "+3V3", "2": "GND"}, "X5R 1206", B)
part("C5", "C", "22uF 10V", "1206C", {"1": "+3V3", "2": "GND"}, "X5R 1206", B)
part("C7", "C", "22uF 10V", "1206C", {"1": "+3V3", "2": "GND"}, "X5R 1206 - bulk at ESP32", B)
part("R4", "R", "1k", "0603R", {"1": "3V3_SW", "2": "LED_PWR_A"}, "awake indicator, powered from 3V3_SW", B)
part("D4", "LED", "GREEN PWR", "LED0603", {"1": "GND", "2": "LED_PWR_A"}, "Green 0603", B)
part("R9", "R", "100k", "0603R", {"1": "VBAT", "2": "VSENSE"}, "1% - battery sense", B)
part("R10", "R", "22k", "0603R", {"1": "VSENSE", "2": "GND"}, "1%", B)
part("C11", "C", "100nF", "0603C", {"1": "VSENSE", "2": "GND"}, "X7R", B)

# ------------------------------------------------------------------ ESP32
B = "ESP32"
esp = {"2": "+3V3", "3": "EN", "1": "GND", "15": "GND", "38": "GND", "39": "GND",
       "7": "VSENSE", "25": "IO0", "35": "TXD0", "34": "RXD0",
       "10": "ESP_MOSI", "11": "ESP_MISO", "12": "ESP_SCK", "13": "ESP_CS", "16": "ESP_DRDY",
       "27": "ESP_RX", "28": "ESP_TX", "26": "ESP_STM_RST", "6": "BUS_WAKE",
       "33": "CAN_TX", "36": "CAN_RX", "5": "CAN_RX", "37": "CAN_STB",
       "8": "LED_CAN_FAULT", "9": "LED_CAN"}
part("U3", "ESP32_WROOM_32E", "ESP32-WROOM-32E-N4", "WROOM", esp, "Espressif ESP32-WROOM-32E-N4", B)
part("C8", "C", "10uF", "0805C", {"1": "+3V3", "2": "GND"}, "X5R 0805", B)
part("C9", "C", "100nF", "0603C", {"1": "+3V3", "2": "GND"}, "X7R", B)
part("R5", "R", "10k", "0603R", {"1": "+3V3", "2": "EN"}, "", B)
part("C10", "C", "1uF", "0603C", {"1": "EN", "2": "GND"}, "X7R", B)
part("R6", "R", "10k", "0603R", {"1": "+3V3", "2": "IO0"}, "", B)
part("SW1", "SW", "RESET", "TL3342", {"1": "EN", "2": "GND"}, "E-Switch TL3342", B)
part("SW2", "SW", "BOOT", "TL3342", {"1": "IO0", "2": "GND"}, "E-Switch TL3342", B)
part("J3", "CONN_6", "ESP PROG", "HDR6", {"1": "+3V3", "2": "TXD0", "3": "RXD0", "4": "EN", "5": "IO0", "6": "GND"},
     "1x6: 3V3 TX RX EN IO0 GND (USB-UART)", B)
part("R36", "R", "1k", "0603R", {"1": "LED_CAN_FAULT", "2": "LED_FAULT_A"}, "CAN fault LED, ESP32 IO32", B)
part("D12", "LED", "RED FAULT", "LED0603", {"1": "GND", "2": "LED_FAULT_A"}, "Red 0603, CAN fault", B)
part("R8", "R", "1k", "0603R", {"1": "LED_CAN", "2": "LED_CAN_A"}, "", B)
part("D6", "LED", "BLUE CAN", "LED0603", {"1": "GND", "2": "LED_CAN_A"}, "Blue 0603", B)

# ------------------------------------------------------------------ STM32 J1850 coprocessor
B = "STM32"
stm = {"4": "+3V3", "5": "GND", "33": "GND", "6": "STM_NRST", "24": "SWDIO", "25": "SWCLK",
       "27": "VPW_TX", "28": "VPW_RX", "15": "LED_J1850", "16": "BUS_WAKE", "29": "RUN",
       "12": "SPI_SCK", "13": "SPI_MISO", "14": "SPI_MOSI", "11": "SPI_CS", "7": "SPI_DRDY",
       "19": "STM_TX", "21": "STM_RX"}
part("U8", "STM32G031K8U6", "STM32G031K8U6", "QFN32", stm,
     "ST STM32G031K8U6 UFQFPN32 - J1850 VPW coprocessor, SPI1 slave or USART1", B)
part("R45", "R", "10k", "0603R", {"1": "+3V3", "2": "SPI_CS"}, "SPI chip-select pull-up (keeps the STM32 deselected while the ESP32 boots)", B)
# Series 0603 0R select the ESP32 link. Fit R51-R52 for UART (default), or R46-R50 for SPI.
part("R46", "R", "0R", "0603R", {"1": "ESP_SCK", "2": "SPI_SCK"}, "0603 0R SPI link, DNP (IO27 SCK -> PA5). Fit only for SPI.", B, True)
part("R47", "R", "0R", "0603R", {"1": "ESP_MOSI", "2": "SPI_MOSI"}, "0603 0R SPI link, DNP (IO25 MOSI -> PA7). Fit only for SPI.", B, True)
part("R48", "R", "0R", "0603R", {"1": "ESP_MISO", "2": "SPI_MISO"}, "0603 0R SPI link, DNP (PA6 MISO -> IO26). Fit only for SPI.", B, True)
part("R49", "R", "0R", "0603R", {"1": "ESP_CS", "2": "SPI_CS"}, "0603 0R SPI link, DNP (IO14 CS -> PA4 NSS). Fit only for SPI.", B, True)
part("R50", "R", "0R", "0603R", {"1": "ESP_DRDY", "2": "SPI_DRDY"}, "0603 0R SPI link, DNP (PA0 DRDY -> IO13). Fit only for SPI.", B, True)
part("R51", "R", "0R", "0603R", {"1": "ESP_TX", "2": "STM_RX"}, "0603 0R UART link, fit (IO17 TX2 -> PA10 USART1_RX). Omit when SPI is fitted.", B)
part("R52", "R", "0R", "0603R", {"1": "STM_TX", "2": "ESP_RX"}, "0603 0R UART link, fit (PA9 USART1_TX -> IO16 RX2). Omit when SPI is fitted.", B)
part("C27", "C", "100nF", "0603C", {"1": "+3V3", "2": "GND"}, "X7R - VDD", B)
part("C28", "C", "4.7uF", "0603C", {"1": "+3V3", "2": "GND"}, "X5R - VDD bulk", B)
part("C29", "C", "100nF", "0603C", {"1": "STM_NRST", "2": "GND"}, "X7R - NRST filter", B)
part("R37", "R", "1k", "0603R", {"1": "ESP_STM_RST", "2": "STM_NRST"}, "ESP32 IO4 -> NRST (drive open-drain)", B)
part("J7", "CONN_2X5", "ST-LINK", "IDC2X5",
     {"1": "STM_NRST", "2": "SWCLK", "4": "SWDIO", "5": "GND", "6": "GND"},
     "Shrouded 2x5 IDC, 2.54mm, for the ST-LINK V2 ribbon (case legend RST/SWCLK). Pin 3 SWIM and pins 7-10 (probe 3.3V and 5V outputs) stay open.", B)
part("R7", "R", "1k", "0603R", {"1": "LED_J1850", "2": "LED_J1850_A"}, "J1850 activity LED, STM32 PB0", B)
part("D5", "LED", "YELLOW J1850", "LED0603", {"1": "GND", "2": "LED_J1850_A"}, "Yellow 0603, J1850 activity", B)

# ------------------------------------------------------------------ discrete VPW transceiver
B = "VPW"
part("R23", "R", "10R", "0805R", {"1": "VBAT_SW", "2": "8V0_IN"}, "0805 - surge limit into 78L08", B)
part("C21", "C", "1uF 50V", "0805C", {"1": "8V0_IN", "2": "GND"}, "X7R 0805", B)
part("U9", "REG78L", "78L08", "SOT89", {"3": "8V0_IN", "2": "GND", "1": "8V0"}, "L78L08ACUTR / MC78L08ACHT1G, 8V 100mA, SOT-89", B)
part("C22", "C", "1uF", "0805C", {"1": "8V0", "2": "GND"}, "X7R 0805 25V", B)
part("R24", "R", "4.7k", "0603R", {"1": "VPW_TX", "2": "Q1_B"}, "", B)
part("R25", "R", "100k", "0603R", {"1": "Q1_B", "2": "GND"}, "driver off while MCU in reset", B)
part("Q1", "NPN", "MMBT3904", "SOT23", {"1": "Q1_B", "2": "GND", "3": "Q1_C"}, "MMBT3904 NPN", B)
part("R26", "R", "2.7k", "0603R", {"1": "Q1_C", "2": "Q2_B"}, "PNP base drive: sets rise slew with C23", B)
part("R27", "R", "510R", "0603R", {"1": "8V0", "2": "Q2_B"}, "PNP turn-off: sets fall slew with C23 (10k was too slow)", B)
part("Q2", "PNP", "BCP53-16", "SOT223", {"1": "Q2_B", "3": "8V0", "2": "VPW_DRV"}, "BCP53-16 PNP 1A, SOT-223 (tab = C)", B)
part("C23", "C", "1nF", "0603C", {"1": "VPW_DRV", "2": "Q2_B"}, "C0G 50V - Miller waveshaping (~5 us edges)", B)
part("R28", "R", "22R", "1206R", {"1": "VPW_DRV", "2": "VPW_D"}, "1206 - output current limit", B)
part("D10", "D", "1N4148W", "SOD123", {"1": "VPW_INT", "2": "VPW_D"}, "1N4148W - blocks bus->8V0 back-feed", B)
part("L2", "L", "47uH", "0805L", {"1": "VPW_INT", "2": "J1850_BUS"}, "TDK MLZ2012M470WT000 (as Rev C)", B)
part("C17", "C", "330pF", "0603C", {"1": "J1850_BUS", "2": "GND"}, "C0G 50V - bus filter (as Rev C)", B)
part("R29", "R", "10k", "0603R", {"1": "J1850_BUS", "2": "GND"}, "node load resistor", B)
part("R38", "R", "1k", "0805R", {"1": "J1850_BUS", "2": "BENCH_LOAD"}, "bench load (no vehicle): faster passive edge", B)
part("JP2", "CONN_2", "BENCH", "HDR2", {"1": "BENCH_LOAD", "2": "GND"}, "jumper ON only when bench testing without a vehicle", B)
part("D11", "TVS", "SMAJ24A", "SMA", {"1": "J1850_BUS", "2": "GND"}, "SMAJ24A TVS - ESD / transients", B)
part("R30", "R", "33k", "0603R", {"1": "J1850_BUS", "2": "RX_SENSE"}, "1% - bus divider (x0.3125)", B)
part("R31", "R", "15k", "0603R", {"1": "RX_SENSE", "2": "GND"}, "1%", B)
part("C24", "C", "100pF", "0603C", {"1": "RX_SENSE", "2": "GND"}, "C0G - noise filter", B)
part("R32", "R", "10k", "0603R", {"1": "3V3_SW", "2": "RX_REF"}, "1% - threshold ref 1.185V, from 3V3_SW", B)
part("R33", "R", "5.6k", "0603R", {"1": "RX_REF", "2": "GND"}, "1%", B)
part("C25", "C", "100nF", "0603C", {"1": "RX_REF", "2": "GND"}, "X7R", B)
part("U10", "LM393", "LM393", "SOIC8",
     {"3": "RX_SENSE", "2": "RX_REF", "5": "GND", "6": "RX_REF", "8": "8V0", "4": "GND", "1": "VPW_RX"},
     "LM393DR dual comparator (half 2 unused, tied off)", B)
part("C26", "C", "100nF", "0603C", {"1": "8V0", "2": "GND"}, "X7R - LM393 VCC", B)
part("R34", "R", "4.7k", "0603R", {"1": "+3V3", "2": "VPW_RX"}, "open-collector pull-up to 3.3V", B)
part("R35", "R", "470k", "0603R", {"1": "VPW_RX", "2": "RX_SENSE"}, "hysteresis (~0.2V at bus)", B)

# ------------------------------------------------------------------ CAN
B = "CAN"
part("U5", "TCAN334", "TCAN334GDR", "SOIC8",
     {"3": "+3V3", "5": "GND", "1": "CAN_TX", "4": "CAN_RX", "8": "CAN_STB", "2": "GND", "7": "CANH", "6": "CANL"},
     "TI TCAN334GDR. VCC on always-on +3V3 so standby wake still runs. SHDN grounded (internal pull-down, high disables wake). STB high = standby, internal pull-down", B)
part("C14", "C", "100nF", "0603C", {"1": "+3V3", "2": "GND"}, "X7R - CAN VCC, always on for wake", B)
part("R13", "R", "10k", "0603R", {"1": "+3V3", "2": "CAN_STB"}, "STB pull-up overcomes the internal pull-down: standby until IO23 drives it low", B)
part("D7", "PESD2CAN", "PESD2CAN", "SOT23", {"2": "CANH", "1": "CANL", "3": "GND"}, "Nexperia PESD2CAN,215", B)
part("R14", "R", "120R", "1206R", {"1": "CANH", "2": "CAN_TERM"}, "termination", B)
part("JP1", "CONN_2", "TERM", "HDR2", {"1": "CAN_TERM", "2": "CANL"}, "jumper: 120R on/off", B)

# ------------------------------------------------------------------ USB-C: CH340C programming/serial + 5 V bench power
B = "USB"
usb = {"S1": "GND"}
for n in ("A1", "A12", "B1", "B12"): usb[n] = "GND"
for n in ("A4", "A9", "B4", "B9"): usb[n] = "VBUS"
usb.update({"A5": "CC1", "B5": "CC2", "A6": "USB_DP", "B6": "USB_DP", "A7": "USB_DN", "B7": "USB_DN"})
part("J8", "USB_C", "USB-C", "USBC", usb, "HRO TYPE-C-31-M-12 (LCSC C165948), USB 2.0 16-pin receptacle", B)
part("R40", "R", "5.1k", "0603R", {"1": "CC1", "2": "GND"}, "1% - CC1 pull-down (5 V sink)", B)
part("R41", "R", "5.1k", "0603R", {"1": "CC2", "2": "GND"}, "1% - CC2 pull-down (5 V sink)", B)
part("U11", "USBLC6", "USBLC6-2SC6", "SOT236", {"1": "USB_DP", "6": "USB_DP", "3": "USB_DN", "4": "USB_DN", "5": "VBUS", "2": "GND"},
     "ST USBLC6-2SC6 USB ESD (flow-through)", B)
part("F1", "R", "PTC 500mA", "F1206", {"1": "VBUS", "2": "VBUS_F"}, "Bourns MF-NSMF050-2 (1206, 0.5 A hold)", B)
part("D13", "D", "B5819W", "SOD123", {"1": "VBAT", "2": "VBUS_F"}, "B5819W 40V 1A Schottky - USB 5V OR-ing into VBAT", B)
part("U12", "CH340C", "CH340C", "SOIC16",
     {"16": "+3V3", "4": "+3V3", "1": "GND", "15": "GND", "5": "USB_DP", "6": "USB_DN",
      "2": "CH_TXD", "3": "TXD0", "13": "USB_DTR", "14": "USB_RTS"}, "WCH CH340C USB-UART, internal clock, 3.3 V (V3 tied to VCC)", B)
part("C31", "C", "100nF", "0603C", {"1": "+3V3", "2": "GND"}, "X7R - CH340C VCC", B)
part("R44", "R", "1k", "0603R", {"1": "CH_TXD", "2": "RXD0"}, "CH340 TX -> ESP RXD0 (lets a J3 adapter override)", B)
part("R42", "R", "10k", "0603R", {"1": "USB_DTR", "2": "Q3_B"}, "", B)
part("Q3", "NPN", "MMBT3904", "SOT23", {"1": "Q3_B", "2": "USB_RTS", "3": "EN"}, "auto-reset: DTR/RTS -> EN", B)
part("R43", "R", "10k", "0603R", {"1": "USB_RTS", "2": "Q4_B"}, "", B)
part("Q4", "NPN", "MMBT3904", "SOT23", {"1": "Q4_B", "2": "USB_DTR", "3": "IO0"}, "auto-reset: DTR/RTS -> IO0", B)

# ------------------------------------------------------------------ sleep: 8V and CAN off, wake on J1850 activity
B = "SLEEP"
part("Q5", "DPMOS", "DMP2200UDW", "SOT363",
     {"1": "VBAT", "2": "8V0_GATE", "6": "VBAT_SW",
      "4": "+3V3", "5": "CAN_GATE", "3": "3V3_SW"},
     "Diodes DMP2200UDW-13 dual P-channel, SOT-363, -20V. Vgs +/-8V. Rdson 260mohm at -4.5V, 500mohm at -2.5V. FET1 (S1/G1/D1, pins 1/2/6) switches VBAT to VBAT_SW. FET2 (S2/G2/D2, pins 4/5/3) switches +3V3 to 3V3_SW", B)
part("R58", "R", "47k", "0603R", {"1": "VBAT", "2": "8V0_GATE"}, "8V0-switch gate pull-up, FET off until RUN. Divider with R59", B)
part("R59", "R", "75k", "0603R", {"1": "8V0_GATE", "2": "8V0_DIV"}, "gate divider with R58: |Vgs| 4.62V at 12V and 7.70V at 20V, so at least 4.5V for 260mohm and under the DMP2200 +/-8V gate limit", B)
part("Q6", "DNMOS", "2N7002DW", "SOT363",
     {"1": "GND", "2": "SW_GATE", "3": "CAN_GATE", "4": "GND", "5": "SW_GATE", "6": "8V0_DIV"},
     "Diodes 2N7002DW-7-F dual N-channel, SOT-363, 60V. Vgs(th) 1.0-2.0V at 250uA. Gates share SW_GATE. D1 (pin 6) pulls 8V0_DIV down, D2 (pin 3) pulls CAN_GATE down", B)
part("R60", "R", "10k", "0603R", {"1": "RUN", "2": "SW_GATE"}, "RUN to both Q6 gates", B)
part("R62", "R", "100k", "0603R", {"1": "+3V3", "2": "CAN_GATE"}, "3V3-switch gate pull-up, FET off until RUN", B)
part("R61", "R", "100k", "0603R", {"1": "RUN", "2": "GND"}, "holds RUN low while PB5 is high-Z (reset and stop)", B)
part("U13", "TLV3691", "TLV3691", "SC70",
     {"1": "WAKE_IN", "3": "WAKE_REF", "4": "VPW_BUS_WAKE", "5": "+3V3", "2": "GND"},
     "TI TLV3691IDCKR nanopower comparator, 75nA, push-pull, SC-70-5", B)
part("C32", "C", "100nF", "0603C", {"1": "+3V3", "2": "GND"}, "X7R - wake comparator supply", B)
part("R56", "R", "470k", "0603R", {"1": "+3V3", "2": "WAKE_REF"}, "wake reference top, 0.579V", B)
part("R57", "R", "100k", "0603R", {"1": "WAKE_REF", "2": "GND"}, "wake reference bottom", B)
part("C33", "C", "100nF", "0603C", {"1": "WAKE_REF", "2": "GND"}, "X7R - reference bypass", B)
part("R53", "R", "470k", "0603R", {"1": "J1850_BUS", "2": "WAKE_DIV"}, "wake divider, series with R54", B)
part("R54", "R", "100k", "0603R", {"1": "WAKE_DIV", "2": "WAKE_IN"}, "wake divider", B)
part("R55", "R", "100k", "0603R", {"1": "WAKE_IN", "2": "GND"}, "wake divider bottom. Trip = 0.579*670/100 = 3.88V on the bus", B)
part("D14", "D", "1N4148W", "SOD123", {"2": "VPW_BUS_WAKE", "1": "BUS_WAKE"}, "ORs the VPW comparator onto BUS_WAKE; blocks it from clamping the node low", B)
part("R65", "R", "100k", "0603R", {"1": "BUS_WAKE", "2": "GND"}, "BUS_WAKE idle low", B)
part("C35", "C", "100nF", "0603C", {"1": "BUS_WAKE", "2": "GND"}, "holds BUS_WAKE high about 10ms after a CAN wake pulse", B)
part("Q7", "PNP23", "MMBT3906", "SOT23",
     {"1": "CAN_WAKE_B", "2": "+3V3", "3": "BUS_WAKE"},
     "MMBT3906 PNP, SOT-23 pin 1 base, 2 emitter, 3 collector. RXD low turns it on and pulls BUS_WAKE high", B)
part("R64", "R", "10k", "0603R", {"1": "CAN_RX", "2": "CAN_WAKE_B"}, "option: remove to leave BUS_WAKE as VPW-only", B)
part("R66", "R", "100k", "0603R", {"1": "+3V3", "2": "CAN_WAKE_B"}, "holds Q7 off while RXD is high, and if R64 is removed", B)

B = "MECH"
for i in range(1, 5):
    part(f"H{i}", "MH", "M3", "MH", {}, "M3 mounting hole", B)

def _nc(sym, pins):
    s = SYMBOLS[sym]
    return [p for p, _ in s["left"] + s["right"] if p not in pins]
NO_CONNECT = {"U3": _nc("ESP32_WROOM_32E", esp), "U8": _nc("STM32G031K8U6", stm), "U10": ["7"],
              "J8": ["A8", "B8"], "U12": ["7", "8", "9", "10", "11", "12"], "J7": ["3", "7", "8", "9", "10"],
              "J1": ["8"]}

# ------------------------------------------------------------------ schematic placement (mm)
# Regenerated from the saved .kicad_sch files. Rearrange in KiCad, save, then:
#   python generator/sync_sch_placement.py
def _col(x, y0, refs, dy=10.16):
    return {r: (x, round(y0 + i * dy, 2)) for i, r in enumerate(refs)}
SCH = {
    # power.kicad_sch
    "R23": (240.51, 25.4),
    "D1": (34.77, 27.94),
    "U9": (268.45, 27.94),
    "C3": (130.02, 29.21),
    "C21": (251.94, 29.21),
    "C22": (282.42, 29.21),
    "D2": (44.93, 31.75),
    "C1": (55.09, 31.75),
    "C2": (65.25, 31.75),
    "R9": (75.41, 31.75),
    "R1": (99.54, 33.02),
    "U1": (116.05, 33.02),
    "L1": (145.26, 33.02),
    "D3": (135.1, 36.83),
    "R2": (154.15, 36.83),
    "C4": (164.31, 36.83),
    "C5": (174.47, 36.83),
    "C7": (184.63, 36.83),
    "R4": (197.33, 36.83),
    "R10": (75.41, 39.37),
    "C11": (83.03, 39.37),
    "R3": (154.15, 44.45),
    "D4": (197.33, 44.45),
    # Sleep switches: origins on the 1.27 mm grid so DNMOS/DPMOS pins land on-grid.
    "R62": (127.0, 50.8),
    "Q6": (53.34, 63.5),
    "R59": (91.44, 63.5),
    "Q5": (116.84, 63.5),
    "R60": (29.21, 71.12),
    "R58": (140.97, 74.93),
    "R61": (25.4, 77.47),
    "J1": (22.86, 154.94),

    # transceivers.kicad_sch
    "R27": (263.13, 64.77),
    "Q2": (278.37, 71.12),
    "R28": (296.15, 71.12),
    "D10": (307.58, 71.12),
    "L2": (319.01, 71.12),
    "R26": (258.05, 72.39),
    "C17": (327.9, 74.93),
    "R29": (338.06, 74.93),
    "R38": (348.22, 74.93),
    "D11": (368.54, 74.93),
    "R30": (391.16, 74.93),
    "R24": (227.57, 76.2),
    "Q1": (246.62, 78.74),
    "R25": (236.46, 80.01),
    "C23": (278.37, 81.28),
    "JP2": (359.65, 83.82),
    "R53": (77.47, 93.98),
    "R54": (100.33, 93.98),
    "U13": (142.24, 96.52),
    "R35": (375.92, 96.52),
    "C32": (161.29, 100.33),
    "R55": (114.3, 104.14),
    "R31": (391.16, 105.41),
    "C24": (398.78, 105.41),
    "U10": (375.92, 106.68, 180),
    "R34": (350.52, 107.95),
    "R66": (205.98, 110.49),
    "C26": (359.41, 110.49),
    "R56": (58.42, 114.3),
    "R64": (183.12, 114.3),
    "Q7": (221.22, 114.3),
    "D14": (195.82, 119.38),
    "C33": (68.58, 121.92),
    "R65": (233.92, 123.19),
    "C35": (249.16, 123.19),
    "R32": (391.16, 125.73),
    "R57": (58.42, 129.54),
    "C25": (383.54, 133.35),
    "R33": (391.16, 133.35),
    "D7": (131.18, 163.83),
    "R14": (81.65, 168.91),
    "JP1": (95.62, 171.45),
    "R13": (39.74, 179.07),
    "C14": (29.58, 180.34),
    "U5": (57.52, 181.61),

    # mcus.kicad_sch
    "R6": (99.06, 20.07),
    "SW2": (107.95, 23.88),
    "C28": (251.46, 27.69),
    "C27": (261.62, 27.69),
    "R46": (193.04, 28.96),
    "C8": (15.24, 32.77),
    "C9": (25.4, 32.77),
    "R5": (45.72, 32.77),
    "R47": (193.04, 36.58),
    "J3": (128.27, 39.12),
    "R37": (255.27, 39.12),
    "SW1": (35.56, 40.39),
    "C10": (45.72, 40.39),
    "C29": (261.62, 42.93),
    "R48": (193.04, 44.2),
    "J7": (383.54, 46.74),
    "R49": (193.04, 51.82),
    "R7": (334.01, 54.36),
    "D5": (344.17, 54.36),
    "U3": (76.2, 56.9),
    "U8": (297.18, 56.9),
    "R50": (193.04, 59.44),
    "R45": (337.82, 69.6),
    "R51": (193.04, 72.14),
    "R36": (110.49, 79.76),
    "D12": (120.65, 79.76),
    "R52": (193.04, 79.76),
    "R8": (110.49, 87.38),
    "D6": (120.65, 87.38),
    "F1": (59.69, 121.67),
    "D13": (74.93, 121.67),
    "R44": (186.69, 129.29),
    "C31": (124.46, 133.1),
    "R42": (215.9, 136.91),
    "U11": (99.06, 139.45),
    "Q3": (231.14, 139.45),
    "R40": (69.85, 143.26),
    "J8": (33.02, 144.53),
    "R41": (62.23, 145.8),
    "U12": (165.1, 147.07),
    "H1": (259.08, 149.61),
    "H2": (274.32, 149.61),
    "H3": (289.56, 149.61),
    "H4": (304.8, 149.61),
    "R43": (215.9, 152.15),
    "Q4": (231.14, 154.69),
}

SCH_TEXT = [
    ("12V INPUT, PROTECTION, VBAT SENSE", 22.86, 30.48),
    ("12V -> 3.3V BUCK (LMR16006)", 99.06, 30.48),
    ("DISCRETE J1850 VPW TRANSCEIVER: 8V supply, shaped PNP driver, comparator receiver", 223.52, 30.48),
    ("ESP32-WROOM-32E (CAN via TWAI, BT/WiFi, UART2 or SPI to STM32)", 22.86, 170.18),
    ("ESP32 support", 22.86, 271.78),
    ("STM32G031K8 J1850 VPW COPROCESSOR (USART1 or SPI1 slave)", 233.68, 170.18),
    ("CAN TRANSCEIVER (TCAN334G)", 419.1, 195.58),
    ("MOUNTING", 477.52, 330.2),
]
SCH_NOTES = [
    "NOTES:",
    "1. STM32G031K8U6 pins per DS12992 UFQFPN32: VDD 4, VSS 5, NRST 6, PA0 7, PA4 11, PA5 12, PA6 13, PA7 14, PB0 15, PA9 19, PA10 21, SWDIO 24, SWCLK 25, PB3 27, PB4 28. Same footprint as the C031.",
    "2. VPW driver: PB3 high -> Q1 on -> Q2 on -> bus 6.5-7.5V. C23 + R26/R27 give ~4us rise, ~10us fall. R25 keeps bus passive in reset.",
    "3. VPW receiver: threshold = 1.185V / 0.3125 = 3.79V on bus (SAE: <3.5 passive, >4.25 active). PB4 high = bus active.",
    "4. ESP32 link is chosen with 0603 0R. Fit R51-R52 for UART (default). Fit R46-R50 instead for SPI (those five are DNP). Do not fit both sets. IO4 -> NRST via R37 stays connected either way (drive open-drain).",
    "5. SPI, ESP32 master / STM32 SPI1 slave: IO27 SCK -> PA5, IO25 MOSI -> PA7, PA6 MISO -> IO26, IO14 CS -> PA4 (NSS, R45 keeps it high), PA0 DRDY -> IO13. LEDs: PB0 yellow J1850 activity, IO32 red CAN fault, IO33 blue CAN.",
    "6. UART is the fitted link, 3.3V, no flow control: ESP32 UART2 IO17/TX2 -> PA10 USART1_RX (R51), PA9 USART1_TX -> IO16/RX2 (R52).",
    "7. Buck now makes 3.3V directly (R2 = 33.2k). No 5V rail on rev C.",
    "8. USB-C: CH340C (3.3V) = ESP32 programming/serial with esptool auto-reset (Q3/Q4). USB 5V -> F1 -> D13 -> VBAT runs the logic on the bench; J1850 needs the 12V input.",
    "9. Sleep: PB5 (RUN) low turns off both channels of Q5, so VBAT_SW and 3V3_SW lose power. 3V3_SW feeds the RX threshold reference and the green power LED. CAN VCC stays on +3V3. SHDN is grounded. IO23 releases STB and R13 pulls it high, so the TCAN334G goes to standby (about 20uA). ESP32 deep-sleeps; STM32 stops. The 3.3V buck stays up.",
    "10. Wake: U13 trips when J1850 rises through about 3.88V and drives VPW_BUS_WAKE high. D14 ORs that onto BUS_WAKE (ESP32 IO34 and STM32 PB1). R65 holds BUS_WAKE low otherwise. A CAN wake drives RXD low; with R64 fitted, Q7 pulls BUS_WAKE high and C35 holds it about 10ms. Remove R64 to leave BUS_WAKE as VPW-only. Firmware then drives STB low and sets RUN high.",
    "11. J7 is the ST-LINK V2 ribbon: shrouded 2x5, 2.54mm, pin 1 at the keyway stripe. Case legend RST/SWCLK means pin 1 NRST, pin 2 SWCLK, pin 4 SWDIO, pins 5 and 6 GND. Pin 3 (SWIM) and pins 7-10 (the probe's own 3.3V and 5V) stay open. A case marked RST/SWDIO has SWDIO on pin 2 and SWCLK on pin 6.",
    "12. Vehicle harness is J1 TE DT13-08PB (key B, mates DT06-08SB): 1 VBAT, 2 GND, 3 J1850, 4 GND, 5 CANH, 6 CANL, 7 GND, 8 NC. J7 is the only other off-board connector (ST-LINK).",
]

# JLCPCB / LCSC product codes. Mounting holes and the TL3342 switches have none:
# the switches are not a confirmed stocked JLCPCB line, so they stay unlinked.
LCSC = {}
def _lcsc(code, *refs):
    for ref in refs:
        LCSC[ref] = code

_lcsc("C13585", "C1")                                  # 10uF 50V X5R 1206 (schematic says X7R)
_lcsc("C14663", "C2", "C3", "C9", "C11", "C14", "C25", "C26", "C27", "C29", "C31", "C32", "C33", "C35")  # 100nF X7R 50V 0603
_lcsc("C5672", "C4", "C5", "C7")                       # 22uF 10V X5R 1206
_lcsc("C15850", "C8")                                  # 10uF 25V X5R 0805
_lcsc("C15849", "C10")                                 # 1uF 50V X5R 0603 (schematic says X7R)
_lcsc("C1664", "C17")                                  # 330pF C0G 50V 0603
_lcsc("C28323", "C21", "C22")                          # 1uF 50V X7R 0805
_lcsc("C106246", "C23")                                # 1nF C0G 50V 0603
_lcsc("C14858", "C24")                                 # 100pF C0G 50V 0603
_lcsc("C19666", "C28")                                 # 4.7uF 16V X5R 0603
_lcsc("C727056", "D1", "D3")                           # SS26 SMA 60V 2A
_lcsc("C5353267", "D2")                                # SMBJ24A SMB 600W 24V
_lcsc("C72043", "D4")                                  # green 0603
_lcsc("C72038", "D5")                                  # yellow 0603
_lcsc("C72041", "D6")                                  # blue 0603
_lcsc("C75176", "D7")                                  # PESD2CAN,215
_lcsc("C81598", "D10", "D14")                          # 1N4148W SOD-123
_lcsc("C10769", "D11")                                 # SMAJ24A SMA 400W 24V
_lcsc("C2286", "D12")                                  # red 0603
_lcsc("C8598", "D13")                                  # B5819W SOD-123 40V 1A
_lcsc("C75464", "F1")                                  # Bourns MF-NSMF050-2, 13.2V, USB input
_lcsc("C17285006", "J1")                               # TE DT13-08PB vehicle header
_lcsc("C2847672", "J3")                                # 1x6 2.54mm straight pin header
_lcsc("C5665", "J7")                                  # BOOMELE 2.54-2*5P shrouded IDC box header
_lcsc("C165948", "J8")                                 # HRO TYPE-C-31-M-12
_lcsc("C27543", "JP1", "JP2")                          # 1x2 2.54mm straight pin header
_lcsc("C2044314", "L1")                                # Bourns SRN6045TA-220M
_lcsc("C383408", "L2")                                 # TDK MLZ2012M470WT000
_lcsc("C426835", "Q1", "Q3", "Q4")                      # MMBT3904
_lcsc("C111114", "Q7")                                 # MMBT3906 PNP SOT-23
_lcsc("C2760654", "Q5")                                # Diodes DMP2200UDW-13 dual P-channel, SOT-363, -20V
_lcsc("C83571", "Q6")                                  # Diodes 2N7002DW-7-F dual N-channel 60V
_lcsc("C85085", "Q2")                                  # Nexperia BCP53-16,115
_lcsc("C25803", "R1", "R9", "R25", "R54", "R55", "R57", "R61", "R62", "R65", "R66")  # 100k 0603
_lcsc("C2933200", "R2")                                # 33.2k 1% 0603
_lcsc("C25804", "R3", "R5", "R6", "R13", "R29", "R32", "R42", "R43", "R45", "R60", "R64")  # 10k 0603
_lcsc("C21190", "R4", "R7", "R8", "R36", "R37", "R44") # 1k 0603
_lcsc("C31850", "R10")                                 # 22k 0603
_lcsc("C21189", "R46", "R47", "R48", "R49", "R50", "R51", "R52")  # 0R 0603
_lcsc("C17909", "R14")                                 # 120R 1206
_lcsc("C17415", "R23")                                 # 10R 0805
_lcsc("C23162", "R24", "R34")                          # 4.7k 0603
_lcsc("C13167", "R26")                                 # 2.7k 0603
_lcsc("C23193", "R27")                                 # 510R 0603
_lcsc("C17958", "R28")                                 # 22R 1206
_lcsc("C4216", "R30")                                  # 33k 0603
_lcsc("C25819", "R58")                                 # 47k 0603
_lcsc("C23242", "R59")                                 # 75k 0603
_lcsc("C22809", "R31")                                 # 15k 0603
_lcsc("C23189", "R33")                                 # 5.6k 0603
_lcsc("C23178", "R35", "R53", "R56")                    # 470k 0603
_lcsc("C17513", "R38")                                 # 1k 0805
_lcsc("C23186", "R40", "R41")                          # 5.1k 0603
_lcsc("C87080", "U1")                                  # LMR16006XDDCR
_lcsc("C701341", "U3")                                 # ESP32-WROOM-32E-N4
_lcsc("C189939", "U5")                                 # TI TCAN334GDR
_lcsc("C432207", "U8")                                 # STM32G031K8U6
_lcsc("C39490", "U9")                                  # L78L08ACUTR
_lcsc("C67470", "U10")                                 # LM393DR
_lcsc("C7519", "U11")                                  # USBLC6-2SC6
_lcsc("C84681", "U12")                                 # CH340C
_lcsc("C180352", "U13")                                # TLV3691IDCKR

ORDER_NOTE = {
    "C1": "JLCPCB basic part is X5R 50V, same size and voltage",
    "C10": "JLCPCB basic part is X5R 50V",
    "C22": "order the 50V part; it covers the 25V spec",
    "C28": "16V rating, for the 3.3V rail",
    "J1": "TE DT13-08PB is not a JLCPCB basic part; LCSC C17285006",
    "SW1": "E-Switch TL3342 is not a confirmed JLCPCB part; order it separately",
    "SW2": "E-Switch TL3342 is not a confirmed JLCPCB part; order it separately",
}

for _p in P:
    _code = LCSC.get(_p["ref"], "")
    _p["lcsc"] = _code
    _p["jlc"] = f"https://jlcpcb.com/partdetail/{_code}" if _code else ""
    _p["order_note"] = ORDER_NOTE.get(_p["ref"], "")
