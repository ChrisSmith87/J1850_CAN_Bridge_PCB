# J1850 VPW ↔ CAN Bridge

This is the schematic and layout of the board that will bridge J1850 VPW and CAN communications.

The STM32 is used as a coprocessor for the J1850 VPW, since the protocol must be bit banged.
The STM32 interfaces with the main processor, the ESP32 via UART. The ESP32 is responsible for CAN communication and handling reception/transmission of VPW message requests.

## Board Connector

Vehicle I/O is **J1**, a TE Deutsch **DT13-08PB** right-angle 8-pin sealed header (key B). It mates with a **DT06-08SB** plug. **J9** is an optional JST XA **B05B-XASK-1** vertical 5-pin header (LCSC C265079, mates XAP-05V-1) if the DT is DNP. **J3** is the ESP32 programming header. **J7** is ST-LINK only.

Cavity numbering is 1–4 on one row and 5–8 on the other, as marked on the DT housing.

### J1 DT13-08PB

| Pin | Net | Function |
|---|---|---|
| 1 | VBAT_IN | Vehicle 12 V supply. Reverse-polarity protected by D1 (SS26) into VBAT. |
| 2 | J1850_BUS | SAE J1850 VPW bus |
| 3 | — | No connect |
| 4 | — | No connect |
| 5 | — | No connect |
| 6 | CANL | CAN low |
| 7 | CANH | CAN high |
| 8 | GND | Vehicle ground |

### J9 B05B-XASK-1

| Pin | Net | Function |
|---|---|---|
| 1 | VBAT_IN | Vehicle 12 V supply |
| 2 | J1850_BUS | SAE J1850 VPW bus |
| 3 | CANH | CAN high |
| 4 | CANL | CAN low |
| 5 | GND | Vehicle ground |

### J3 ESP PROG

1×06, 2.54 mm. Use a 3.3 V USB-UART adapter. There is no USB connector and no auto-reset circuit.

| Pin | Net | Function |
|---|---|---|
| 1 | +3V3 | 3.3 V. Do not feed 5 V into this pin. |
| 2 | TXD0 | ESP32 IO1 / U0TXD |
| 3 | RXD0 | ESP32 IO3 / U0RXD |
| 4 | EN | ESP32 enable / reset |
| 5 | IO0 | ESP32 boot strap |
| 6 | GND | Ground |

### J7 ST-LINK

Würth 61201021621, shrouded 2×5, 2.54 mm. Pin 1 is at the keyway stripe.

| Pin | Net | Function |
|---|---|---|
| 1 | STM_NRST | STM32 NRST |
| 2 | SWCLK | STM32 PA14 |
| 3 | — | No connect |
| 4 | SWDIO | STM32 PA13 |
| 5 | GND | Ground |
| 6 | GND | Ground |
| 7 | +3V3 | Board 3.3 V |
| 8 | +3V3 | Board 3.3 V |
| 9 | — | No connect |
| 10 | — | No connect |

## Block connections

UART is the fitted link: 0603 0 Ω jumpers **R51** and **R52**. The five SPI jumpers (R46–R50) are DNP. Do not fit both sets.

ESP32 GPIOs used by firmware (ESP32-WROOM-32E module pin in parentheses):

| ESP32 GPIO | Direction | Connects to | Net | Notes |
|---|---|---|---|---|
| IO17 / TX2 (28) | out | STM32 PB7 USART1_RX via R51 | ESP_TX → STM_RX | UART2 to the coprocessor |
| IO16 / RX2 (27) | in | STM32 PB6 USART1_TX via R52 | ESP_RX ← STM_TX | UART2 from the coprocessor |
| IO4 (26) | open-drain out | STM32 NRST (PF2) via R37 1 k | ESP_STM_RST | Hold low to reset the STM32 |
| IO21 (33) | out | TCAN334G TXD | CAN_TX | TWAI TX |
| IO22 (36) | in | TCAN334G RXD via R12 0 Ω | CAN_RX | TWAI RX |
| IO39 (5) | in | TCAN334G RXD via R11 0 Ω | CAN_RX | Same RXD, RTC-capable. Not a TWAI pin |
| IO23 (37) | out | TCAN334G STB | CAN_STB | Drive low for normal mode. R13 pulls STB high (standby) |
| IO32 (8) | out | red LED D12 via R36 | LED_CAN_FAULT | CAN fault LED |
| IO33 (9) | out | blue LED D6 via R8 | LED_CAN_ACT | CAN activity LED |
| IO34 (6) | in | BUS_WAKE | BUS_WAKE | High on J1850 or CAN wake. RTC-capable |
| IO35 (7) | analog in | VBAT divider R9/R10 | VSENSE | Battery voltage sense. R9 100 k / R10 22 k |
| IO0 (25) | in | BOOT switch SW2, J3 pin 5 | IO0 | Programming. R6 10 k pulls IO0 high |
| IO1 / TXD0 (35) | out | J3 pin 2 | TXD0 | UART0 console / flash |
| IO3 / RXD0 (34) | in | J3 pin 3 | RXD0 | UART0 console / flash |
| EN (3) | in | RESET switch SW1, J3 pin 4 | EN | Module enable. R5 10 k pulls EN high |

Optional SPI (fit R46–R50 instead of R51–R52): IO27 SCK, IO25 MOSI, IO26 MISO, IO14 CS, IO12 DRDY to STM32 SPI1 (PA5, PA7, PA6, PA4, PA0). IO13 is unconnected.

STM32 coprocessor pins that firmware uses:

| STM32 | Function |
|---|---|
| PB6 / PB7 | USART1 TX / RX (UART link to the ESP32). PA9/PA10 are unconnected |
| PB3 | VPW_TX, high = drive the J1850 bus active |
| PB4 | VPW_RX, high = bus active |
| PB0 | yellow J1850 activity LED (D5) |
| PB1 | BUS_WAKE input |
| PB5 | RUN (PWR_EN), high = 8 V rail and 3V3_SW on |

## Discrete VPW transceiver

The J1850 bus is driven and received with discrete parts, not a VPW PHY IC. The STM32 only sees 3.3 V logic on `VPW_TX` and `VPW_RX`.

**8 V bus supply.** Switched battery (`VBAT_SW`) feeds the 78L08 (U9) directly. That 8 V rail powers the PNP driver and the LM393 receiver. It is off in sleep (RUN low), so this node cannot talk VPW until the STM32 brings RUN high.

**Driver.** STM32 PB3 high turns on Q1 (MMBT3904) through R24 (4.7 k). Q1 then turns on Q2 (BCP53-16 PNP, emitter at 8 V). The bus path is Q2 collector → R28 (22 Ω) → D10 (1N4148W) → L2 (47 µH) → J1850. C23 (1 nF) from Q2 collector to base shapes both edges (about 4 µs rise, 10 µs fall on a vehicle). R27 (510 Ω) turns Q2 off quickly; R25 (100 k) holds the driver off while the STM32 is in reset. D10 stops a bus shorted to battery from back-feeding the 8 V rail.

**Bus network.** R29 (10 k) is the normal node load. C17 (330 pF) and L2 form the bus filter. D11 (SMAJ24A) clamps transients.

**Receiver.** The bus is divided by R30/R31 (33 k / 15 k, ×0.3125) into `RX_SENSE`. U10 (LM393) compares that to a 1.185 V reference from R32/R33 on `3V3_SW`. Trip is about 3.8 V on the bus (SAE: passive ≤ 3.5 V, active ≥ 4.25 V). R35 (470 k) adds hysteresis. R34 (4.7 k) pulls the open-collector output up to `3V3_SW` as `VPW_RX` into STM32 PB4.

## Firmware
- **STM32:** Flash firmware from the J1850_CAN_Bridge_STM32 github project through J7 with ST-LINK.
- **ESP32 flashing:** connect a 3.3 V USB-UART adapter to J3 and flash firmware from the J1850_CAN_Bridge_ESP32. Hold SW2 (BOOT) while tapping SW1 (RESET) to enter download mode. There is no onboard USB-UART and no auto-reset.
