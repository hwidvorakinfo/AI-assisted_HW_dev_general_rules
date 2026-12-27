"""Pravidla pro rozšíření ki_keywords. Jen PŘIDÁVÁ; maže výhradně slova z REMOVE (schválil Petr 27. 12. 2026).
Řádek: (regex knihovny, regex textu, povinná slova, doplňková slova)
Text = "název | #tag #tag | popis" (malými). Povinná slova se přidají vždy, doplňková jen do TARGET slov.
Pravidla se vyhodnocují shora dolů: konkrétní nahoře, obecná dole."""
import re
TARGET = 3
NOCOUNT = re.compile(r"^!(aec-q\d+|flexpcb|jlcpcb|basic)$")   # kvalifikace se do počtu 3 nepočítá
R = [
# --- opravy chybějícího správného slova u konkrétních dílů (chybné slovo zůstává)
("zdroje", r"^adp7118", "ldo supply", "linear"), ("opamp", r"^ba8391", "comparator", ""), ("logika", r"^74hc04 ", "inverter", "gate"),
("zdroje", r"^cyt1000", "led driver", "current"), ("komunikatory", r"^rf4432", "433", "transceiver"), ("komunikatory", r"^rfm96", "433 lora", "module transceiver"),
("komunikatory", r"^nrf24", "rf transceiver", ""), ("komunikatory", r"^tusb319", "usb usb-c", ""), ("zdroje", r"^mcp73831", "charger battery", "liion"),
("ostatni", r"^cpi-1375", "buzzer", "piezo audio"), ("ostatni", r"^m_tab", "", "mechanical pcb"), ("ostatni", r"^dac11001_cover", "cover shield", "mechanical"),
("ostatni", r"^fmc_front", "fmc front-panel", "mechanical"), ("i2c", r"^adp5587", "expander gpio", "keypad i2c"), ("logika", r"^9dbl", "clock buffer", "pcie"),
("mcu", r"^rpi_4b", "rpi module", "raspberry"), ("zdroje", r"^lgs5145", "buck supply", "dcdc"), ("krystaly", r"^ics871", "clock", "jitter buffer"),
("ostatni", r"^lm66100", "", ""),
("mcu", r"rp2[03]", "mcu", "rpi arm"), ("tranzistory", r"triac", "triac", "thyristor switch"), ("zdroje", r"^up9616", "usb charger buck", ""), ("logika", r"^74hc245", "buffer transceiver", "bus"),
# --- senzory
("opamp", r"^opa1611", "amplifier", "low-noise audio"), ("diody", r"^led_blue_18v", "led", "light"), ("diody", r"^1206_led_yellow", "led yellow", "indicator"),
("adcdac|ostatni|senzory", r"current sensor", "sensor current", "hall magnetic"),
("i2c|senzory", r"#ina\b|#current-monitor|#energymonitor|power monitor|ivt sensor", "sensor current", "power-monitor monitor"),
("i2c|senzory|ostatni", r"6-axis", "sensor imu", "accelerometer gyroscope motion"),
("i2c|senzory|ostatni", r"#acc\b|accelerometer|3-axis, i2c", "sensor accelerometer", "motion"),
("i2c|senzory|ostatni", r"#gyroscope", "sensor", "motion"),
("i2c|senzory|ostatni", r"magnetometer|angle sensor", "sensor magnetic", "angle"),
("i2c|senzory|ostatni", r"#hall|#magnetic", "sensor magnetic", "switch"),
("i2c", r"co2", "sensor co2", "gas air"), ("i2c", r"#gas|air quality", "sensor gas", "air voc"),
("i2c", r"temperature and humidity", "sensor temperature humidity", ""), ("i2c", r"#pressure", "sensor", "temperature humidity"),
("i2c|senzory|ostatni", r"#kty81", "sensor temperature", "thermistor ptc"),
("i2c|senzory|ostatni", r"thermometer|temperature sensor|#temperature|sensor digital", "sensor temperature", "thermometer"),
("i2c", r"dtof|#tof", "sensor distance", "tof"), ("i2c", r"proximity|#proxy", "sensor proximity", "optical light"),
("i2c", r"color sensor|colour|spectral|rgbcir", "sensor light", "color spectral"), ("i2c", r"ambient light|opt ambient|#light", "sensor light", "ambient optical"),
("i2c", r"infrared sensor", "sensor ir", "presence"), ("ostatni", r"#pir", "sensor motion", "pir"),
("ostatni", r"cny70", "sensor optical", "reflective"), ("ostatni", r"^ldc0851", "sensor switch", "proximity"),
("ostatni", r"^touch_", "button capacitive", "pad"), ("i2c|ostatni", r"#touch|proxfusion", "sensor touch", "capacitive button"),
("senzory|ostatni", r"microphone", "audio microphone", "mems sensor"), ("senzory", r"liquid", "sensor", "level"),
# --- I2C a spol.
("i2c", r"expander|io port|#expander", "expander", "gpio io i2c"), ("i2c", r"led (drive|controller)|leddriver", "led driver", "pwm i2c"),
("i2c", r"haptic", "haptic driver", "motor lra"), ("i2c", r"#fan", "fan controller", "motor"), ("i2c", r"realtime clock", "rtc", "clock i2c"),
("i2c", r"level transl", "level translator", "shifter i2c"), ("i2c", r"nfc", "nfc rf", "tag eeprom"), ("i2c", r"i2c hub|i2c switch", "mux switch", "hub"),
("i2c", r"redriver i2c", "buffer redriver", "extender"), ("i2c", r"1-wire", "onewire", "bridge"), ("i2c", r"fuel-gauge", "battery", "gauge bms"),
# --- převodníky, zesilovače
("adcdac", r"#adc|analog to digital", "adc", "converter analog"), ("adcdac", r"#dac", "dac", "converter analog"), ("adcdac", r"#codec", "codec audio", "converter"),
("opamp", r"#lna", "amplifier", "lna rf"), ("opamp", r"current.?sens|curr sense|current shunt|#sense", "amplifier current", "sense shunt"),
("opamp", r"inst\w*mentation", "amplifier instrumentation", "ina"), ("opamp", r"comparator", "comparator", "analog open-drain"),
("opamp", r"#isolation|isolat", "amplifier isolated", ""), ("opamp", r"class.?d|d-class|headphone", "amplifier audio", "speaker"),
("opamp", r"jfet|fet input", "amplifier", "jfet low-noise"), ("opamp", r"low.?noi|ultralow noise|ultralow dist", "amplifier", "low-noise"),
("opamp", r"r2r|rail.to.rail", "amplifier", "rail-to-rail"), ("opamp", r".", "amplifier", "analog"),
# --- izolace
("izolatory", r"gate driver", "driver isolated", "gate-driver"), ("izolatory", r"digital isol|isol 2ch|robust emc|dgt isol", "isolator digital", "isolated"),
("izolatory", r".", "optocoupler isolator", "isolated"),
# --- paměti
("pameti", r"security|secure", "security", "crypto secure"), ("pameti", r"eeprom", "eeprom memory", "serial"), ("pameti", r"flash", "flash memory", "spi nor"),
("pameti", r"sdram|sync", "memory ram", "sdram"), ("pameti", r"fram", "memory", "i2c"),
# --- komunikace
("komunikatory", r"flexray|\blin\b.*transc|can\b.*transc|can-fd", "transceiver", "automotive bus"),
("komunikatory", r"rs-?485|#485|#rs485", "rs485 transceiver", "bus"), ("komunikatory", r"rs-?422|#422|line receiver, vcc", "rs422 transceiver", "receiver"),
("komunikatory", r"rs232", "rs232 transceiver", "uart"), ("komunikatory", r"arinc|1553", "transceiver", "avionics bus"),
("komunikatory", r"usb hub|hub controller|usb usb.*4-port|2-port usb|4-port ic|port usb1.1 hub", "usb hub", "controller"),
("komunikatory", r"usb to uart|usb uart", "usb uart", "bridge"), ("komunikatory", r"usb-pd|usb pd|#usbpd|pd controller|type-c pd", "usb usb-pd", "usb-c"),
("komunikatory", r"type-c", "usb usb-c", "controller"), ("komunikatory", r"fsusb42", "usb mux", "switch"), ("komunikatory", r"redriver|repeater", "redriver", "high-speed buffer"),
("komunikatory", r"ethernet|tcp/ip|#eth\b", "ethernet", "phy lan"), ("komunikatory", r"ir receiver", "ir receiver", "remote"),
("komunikatory", r"hdmi", "hdmi", "video level"), ("komunikatory", r"esp32", "esp32 wifi ble", "module"), ("komunikatory", r"\besim\b|sim chip|embedded sim", "sim", "cellular"), ("komunikatory", r"\blte\b|cellular|sim7070", "lte module", "cellular gsm"),
("komunikatory", r"iridium_9602_ant", "connector coaxial", "iridium"), ("komunikatory", r"iridium_9602_socket", "connector", "iridium"),
("komunikatory", r"iridium", "satellite module", ""), ("komunikatory", r"gnss|#gps", "gps gnss", "module"), ("komunikatory", r"mikrobus", "connector", "mikrobus module"),
("komunikatory", r"i2c-bus ext", "i2c buffer", "extender"), ("komunikatory", r"iqrf", "rf module", "transceiver"), ("komunikatory", r"nfc", "nfc rf", "tag"),
("komunikatory", r"da14|nrf5|nrf52840|\bble\b", "ble rf", "bluetooth module"), ("komunikatory", r"433 mhz|868|2.4ghz|#rf\b", "rf", "transmitter module radio"),
# --- logika
("logika", r"fpga", "fpga logic", "programmable"), ("logika", r"translat|level.?shift|#trans|#level|level transl", "level translator", "shifter"),
("logika", r"analog (switch|mult)|fet mux|precision ?an", "mux analog", "switch multiplexer"), ("logika", r"bus switch", "switch", "bus fet"),
("logika", r"i/o expan", "expander gpio", "spi"), ("logika", r"demux|decoder|bcd-to-7", "decoder", "logic demux"), ("logika", r"shift register|latch", "logic register", "shift latch"),
("logika", r"counter", "counter logic", "cmos"), ("logika", r"flip|d-type|dual d", "flip-flop logic", ""), ("logika", r"monostab", "timer", "logic"), ("logika", r"hot-swap", "i2c buffer", ""),
("logika", r"lvds", "lvds driver", "differential"), ("logika", r"quad driver", "driver", "relay"), ("logika", r"inver|not gate|sko", "inverter", "gate logic"),
("logika", r"bus transc", "buffer transceiver", "level"), ("logika", r"buffer|bus driver", "buffer", "logic driver"), ("logika", r"nand|nor\b|and\b|\bor\b", "gate", "logic"), ("logika", r"74hc", "nand gate", "logic"),
# --- MCU
("mcu", r"^jtag", "programmer debugger", "jtag"), ("mcu", r"raspberry|#rpi", "rpi module", "raspberry"), ("mcu", r"stm32mp", "mcu mpu stm32", ""), ("mcu", r"stm32", "mcu stm32", "arm"),
("mcu", r"esp32", "mcu wifi", "ble"), ("mcu", r"cc2640|nrf52", "mcu ble", "rf"), ("mcu", r"at89", "mcu", "8051"), ("mcu", r"atmega", "mcu avr", ""),
("mcu", r"pic18", "mcu", "microchip"), ("mcu", r"arm", "mcu", "arm"),
# --- zdroje
("zdroje", r"cr2032|cr2477", "battery holder", "coin"), ("zdroje", r"#supervisor", "supervisor", "reset monitor"), ("zdroje", r"#reference|shunt regulator|^lm385", "reference voltage", "vref"),
("zdroje", r"wireless|#qi\b", "wireless charger", "qi"), ("zdroje", r"batter.{0,14}charg|charg.*li-ion|charge management|#charger", "charger battery", "liion"),
("zdroje", r"battery|gas gauge|li-ion|#bms", "bms battery", "liion"), ("zdroje", r"discar", "discharger", "x2 safety"),
("zdroje", r"efuse", "efuse protection", "current-limit switch"), ("zdroje", r"^rt9742|^tps2552", "switch protection", "current-limit"), ("zdroje", r"load switch", "load-switch switch", "power"),
("zdroje", r"\bpoe\b|#poe", "poe supply", "ethernet"), ("zdroje", r"usb.?pd|usb type-c|#usb\b|#usb-pd", "usb usb-pd", "usb-c"), 
("zdroje", r"emi filter", "filter emi", "module"), ("zdroje", r"transient prot", "protection", "transient module"), ("zdroje", r"hold-up", "supply", "module"),
("zdroje", r"transformer driver", "driver transformer", "isolated"), ("zdroje", r"led|dimmable|ripple|linear erp", "led driver", "current"),
("zdroje", r"#pmic|multirail", "supply pmic", "buck ldo"), ("zdroje", r"ac-?/?dc|irm-|off-?line|#offline|linkswitch|switcher, 5w", "supply acdc", "smps offline"),
("zdroje", r"charge pump", "supply charge-pump", "negative"), ("zdroje", r"flyback", "supply flyback", "isolated dcdc"),
("zdroje", r"#sepic", "supply dcdc", "smps"), ("zdroje", r"buck-?boost", "supply buck-boost", "dcdc"), ("zdroje", r"^mc34063|^tl494", "supply dcdc", "smps controller"),
("zdroje", r"#boost|step.up", "supply boost", "dcdc step-up"), ("zdroje", r"#buck|buck |step.?down|simo|^lm2595", "supply buck", "dcdc step-down"),
("zdroje", r"negative.*(ldo|linear)|-1.8v|(linear|ldo).*negative|^lt3094", "supply ldo negative", "linear"), ("zdroje", r"ldo|linear reg", "supply ldo", "linear regulator"),
("zdroje", r"dcdc|dc/dc|dc dc|series", "supply dcdc", "module isolated"),
# --- ostatní
("ostatni", r"antenna_nfc|loop antenna", "antenna nfc", "rf coil"), ("ostatni", r"433 mhz", "antenna rf", "433"), ("ostatni", r"gps, galileo", "antenna gps", "rf"), ("ostatni", r"antenna|rf ant", "antenna rf", "2.4ghz"),
("ostatni", r"balun", "balun rf", "transformer"), ("ostatni", r"attenuator", "attenuator rf", ""), ("ostatni", r"saw", "filter rf", "saw"), ("ostatni", r"#lna", "amplifier rf", ""),
("ostatni", r"rf transf", "transformer rf", ""), ("ostatni", r"synthes|clock generator", "rf pll", "vco clock"),
("ostatni", r"\btact|_tact|microminiature|#micro\b|#tactile", "switch button", "tactile"), ("ostatni", r"analog switch", "switch analog", "mux"), ("ostatni", r"dip switch|dip smd switch|dip_x", "switch dip", "config"),
("ostatni", r"switch slide", "switch slide", ""), ("ostatni", r"#cherry", "switch button", "keyboard"), ("ostatni", r"relay|contactor", "relay switch", "coil"),
("ostatni", r"holder|#bat\b", "battery holder", "cell"), ("ostatni", r"buzzer", "buzzer audio", "piezo"), ("ostatni", r"rtc", "rtc clock", "time"), ("ostatni", r"555", "timer", "555 oscillator"), ("ostatni", r"timer", "timer", ""), ("ostatni", r"demodulator", "rf", "receiver"),
("ostatni", r"spacer|stand.?off", "spacer standoff", "mechanical"), ("ostatni", r"\bnut\b|screw", "mechanical", "hardware m3"), ("ostatni", r"heatsink", "heatsink", "cooling thermal"),
("ostatni", r"light pipe", "light-pipe led", "mechanical"), ("ostatni", r"foot", "feet mechanical", ""), ("ostatni", r"stepper|motor driver", "motor driver", "stepper"),
("ostatni", r"vibr", "motor haptic", "vibration"), ("ostatni", r"net tie", "nettie net-tie", "short"), ("ostatni", r"pajeci propojka|solder jumper", "jumper solder", "nettie"),
("ostatni", r"oled", "display oled", "i2c"), ("ostatni", r"osd", "osd video", "display"), ("ostatni", r"triac", "optocoupler triac", "isolator"), ("ostatni", r"antialias|emi filter", "filter", "analog emi"),
("ostatni", r"mult/div", "analog multiplier", "math"), ("ostatni", r"dummy|generic", "dummy package", "generic"), ("ostatni", r"fiducial", "fiducial marker", "pcb"), ("ostatni", r"coil pad", "coil wireless", "pad"),
("ostatni", r"notecard", "module lte", "cellular"), ("ostatni", r"pitaya|stepnet", "module", "board"), ("ostatni", r"resonator", "resonator", ""),
# --- diskrétní polovodiče
("diody", r"photodiode|quadrant", "photodiode sensor", "optical"), ("diody", r"ideal.?diode", "ideal-diode protection", "or-ing"), ("diody", r"address|integrated controller", "led rgb addressable", ""),
("diody", r"rgb", "led rgb", "color"), ("diody", r"infrared|940 nm", "led ir", "infrared"), ("diody", r"\buv\b", "led uv", ""), ("diody", r"diac", "diac", "trigger diode"),
("diody", r"green/yellow|green/orange|red/blue|grn/red", "led dual", "bicolor"), ("diody", r"led_white|led white|white led|_white", "led white", "light"), ("diody", r"led_blue|led blue|^plcc4_blue", "led blue", "indicator"),
("diody", r"green", "led green", "indicator"), ("diody", r"led.?red|^plcc4_red|_red", "led red", "indicator"), ("diody", r"yellow", "led yellow", "indicator"), ("diody", r"orange", "led orange", "indicator"),
("diody", r"#led", "led", "light power"), ("diody", r"bridge", "bridge rectifier", "diode"), ("diody", r"schottky|pmeg|^rb168mm|^ss14", "schottky diode", "rectifier"), ("diody", r"zener|^zpy", "zener diode", "clamp"),
("diody", r"#esd|esd prot", "esd tvs", "protection"), ("diody", r"transil|tvs|vrwm", "tvs transil", "protection"), ("diody", r"4148|bav|bas16", "diode", "switching signal"), ("diody", r".", "diode", "rectifier standard"),
("tranzistory", r"dual p-ch|dual.*pmos", "pmos mosfet dual", ""), ("tranzistory", r"2n-ch|#nmos.*#dual|#dual.*#nmos", "nmos mosfet", "dual"), ("tranzistory", r"sicmos", "mosfet nmos", "sic"),
("tranzistory", r"load ?switch|distribution switch|high-side|#switch", "switch load-switch", "power"), ("tranzistory", r"motor driver", "motor driver", ""), ("tranzistory", r"mosfet driver", "driver gate-driver", "mosfet"), ("tranzistory", r"power stage", "driver half-bridge", "mosfet power-stage"),
("tranzistory", r"darl", "transistor darlington", "driver array"),
("tranzistory", r"#nmos", "mosfet", "transistor"), ("tranzistory", r"#pmos|p-channel", "pmos mosfet", "transistor"), ("tranzistory", r"bias resistor|digital npn", "transistor", "digital bjt"), ("tranzistory", r"#npn|#pnp", "transistor", "bjt"),
# --- časování, ochrana, L, bead
("krystaly", r"oscil|#oscil", "oscillator clock", "crystal"), ("krystaly", r"32.768", "crystal", "32khz rtc"), ("krystaly", r".", "crystal", "quartz clock"),
("pojistky", r"holder|patice", "fuse holder", "socket"), ("pojistky", r"#polyfuse|ptc", "fuse", "ptc resettable"), ("pojistky", r"tco_", "fuse thermal", "protection"), ("pojistky", r".", "fuse", "protection overcurrent"),
("potenciometry", r"digi", "potentiometer digital", ""), ("potenciometry", r".", "trimmer potentiometer", "resistor"), ("varistory", r".", "varistor", "protection surge"),
("tlumivky", r"magnetics", "ethernet transformer", "magnetics"), ("tlumivky", r"transform|#trafo", "transformer", "power isolated"), ("tlumivky", r"cmc|common.mode|#common|^20mh|cmbh", "common-mode choke", "emi filter"),
("tlumivky", r"coupled|dual ind", "inductor coupled", "choke"), ("tlumivky", r"ceramic core|\bair\b|_0201|_0402", "inductor", "rf coil"), ("tlumivky", r".", "inductor", "choke power"),
("beady", r".", "bead", "ferrite emi"),
# --- pasivní
("rezistory", r"inrush", "ntc thermistor", "inrush"), ("rezistory", r"#ntc|\bntc\b|_ntc", "ntc thermistor", "temperature"), ("rezistory", r"shunt|#shunt", "resistor shunt", "current-sense"),
("rezistory", r"wirewound", "resistor wirewound", "power"), ("rezistory_THT", r".", "resistor", "tht axial"), ("rezistory", r"#array|4x", "resistor array", "network"), ("rezistory", r".", "resistor", "smd chip"),
("kondenz", r"supercap|_0?\.?\d*f_", "capacitor supercap", "backup"), ("kondenz", r"feedthrough", "capacitor", "filter emi"), ("kondenz", r"tantal|_tan", "capacitor tantalum", "polarized"), ("kondenz", r"#x2|#x1|#y2|_x1|_x2", "capacitor safety", "emi film"),
("kondenz", r"film", "capacitor film", "tht"), ("kondenz", r"#electrolytic|8\.3x8\.3|22u_450v|3u3_450v", "capacitor electrolytic", "polarized"), ("kondenz", r".", "capacitor", "ceramic mlcc"),
# --- mechanika, značky
("mounting", r"oval_2.2", "hole mounting", "slot"), ("mounting", r"oval", "mounting hole", "slot"), ("mounting", r".", "mounting hole", "screw"), ("testpointy", r".", "testpoint", "test probe"),
("krabicky", r".", "box", "enclosure case"), ("loga", r"qr", "qr", "logo silkscreen"), ("loga", r".", "logo", "silkscreen graphic"), ("instalace", r".", "outlet", "socket mains"),
("pwr_symbols", r"gnd", "power gnd", "ground"), ("pwr_symbols", r".", "power supply", "rail"), ("emi_filter", r"common", "emi filter", "common-mode"), ("emi_filter", r".", "emi filter", "inductor"),
# --- konektory
("konektory", r"^seaf|^seam", "connector", "mezzanine board-to-board"), ("konektory", r"^ghsm", "connector", "micro-d dsub"),
("konektory", r"^solder_cable", "solder pad", "cable wire"), ("konektory", r"^bod_|^pcb_|m39029", "", "mechanical pin"),
("konektory", r"^usb_c", "connector usb usb-c", ""), ("konektory", r"^usb_b_micro", "connector usb", "micro-usb"), ("konektory", r"^usb_b_mini", "connector usb", "mini-usb"), ("konektory", r"^usb_b", "connector usb", "usb-b"), ("konektory", r"^usb3", "connector usb", "usb3"), ("konektory", r"^usb", "connector usb", "usb-a"),
("konektory", r"magjack", "connector ethernet", "magjack"), ("konektory", r"rj45", "connector ethernet", ""), ("konektory", r"rj1[12]", "connector", "phone modular"), ("konektory", r"hdmi", "connector hdmi", "video"), ("konektory", r"displayport|#dp\b", "connector displayport", "video"),
("konektory", r"^m\.2", "connector", "ssd edge"), ("konektory", r"^msata", "connector msata", "ssd"), ("konektory", r"sata", "connector sata", "ssd hdd"), ("konektory", r"mxm|#pcie|pci exp", "connector", "mini-pcie card"),
("konektory", r"micro ?sd", "connector microsd", "card"), ("konektory", r"sim", "connector sim", "card"), ("konektory", r"coaxial|optical jack", "connector coaxial", "rf"), ("konektory", r"d-?sub|d-type|#db15|combo d", "connector dsub", "d-sub"),
("konektory", r"banana", "connector banana", "jack"), ("konektory", r"^barrel", "connector barrel", "power jack"), ("konektory", r"audio|^trs", "connector audio", "jack"), ("konektory", r"din connector", "connector din", "audio"),
("konektory", r"din41612|connector europe", "connector din41612", "eurocard"), ("konektory", r"pluggable|rozpsvork|^ctbp9[0-9]|euro block|^cui_", "connector terminal", "pluggable"), ("konektory", r"svork|term|#terminal|^282811", "connector terminal", "screw"),
("konektory", r"fmc|vita", "connector fmc", "mezzanine"), ("konektory", r"adf6|adm6|arf6|440pos|erf8|erm8|hirose|high-density", "connector", "mezzanine board-to-board high-speed"), ("konektory", r"ump[st]", "connector power", "board-to-board"),
("konektory", r"ffc|fpc", "connector fpc", "ffc flat"), ("konektory", r"^s1g35_01x01|^s1g20_01x01", "connector pin", "pad"), ("konektory", r"tagconnect|tc20", "connector programming", "tagconnect debug"), ("konektory", r"pogo", "connector pogo", "pin spring"), ("konektory", r"^jumper", "jumper", "shunt header"),
("konektory", r"micro-?fit", "connector molex", "header power"), ("konektory", r"idc|#pfl|wr-bhd|^te-10p|shrouded", "connector header", "idc shrouded"), ("konektory", r"jst", "connector jst", "wire-to-board"), ("konektory", r"molex|kk ?\d{3}", "connector molex", "header wire-to-board"),
("konektory", r"m12|38999|glenair|ghsm|#38999|metallic shell", "connector circular", "industrial"), ("konektory", r"^fx30", "connector power", "hirose"), ("konektory", r"cmc header", "connector header", "automotive"),
("konektory", r"socket|_h_2x|^bd080|receptacle|rcpt", "connector socket", "female"), ("konektory", r"^s[12]g|header|^tsm|^\d+x\d+|^90311|^63\.|pitch|\dx\d", "connector header", "pin-header"), ("konektory", r".", "connector", "header"),
]
OK = {}  # ok1hra: cizí/stará knihovna bez popisů, slova podle názvu dílu
for s in """7-segment:led display 7-segment|74AHC1G09:gate and logic|74AHC1G125:buffer tristate logic|74HC2G86:gate xor logic|74HC4514:decoder demux logic|74HC595:shift register logic|74LVC1G:gate logic|7805:ldo linear supply|78L05:ldo linear supply|LM78:ldo linear supply|A498:motor driver stepper|ACS712:sensor current hall|AD8302:rf detector phase|AD9851:dds synthesizer clock|ADNS:sensor optical mouse|PAT9125:sensor optical motion|ADS1256:adc converter spi|ADUM4160:isolator usb digital|ADuM742:isolator digital|ARDUINO:arduino module mcu|AS5048:sensor magnetic angle|ATMEGA:mcu atmega avr|BBB:module beaglebone board|Balun:balun rf transformer|CD4021:shift register logic|CD74ACT08:gate and logic|CINCH:connector cinch audio|CON:connector header|DB:connector dsub d-sub|DC-DC:supply dcdc module|DIN_8:connector din audio|MINI-DIN:connector mini-din|ENCODER:encoder rotary switch|FCI15:connector|FT231:usb uart ftdi|Graetz:bridge rectifier diode|HC-05:bluetooth module rf|IP4233:esd tvs protection|JACK-DC:connector power jack|JACK:connector audio jack|KS01:switch button tactile|TACT:switch button tactile|SWITCH:switch|LCD:display lcd module|Nokia:display lcd module|TFT:display lcd tft|LED-RGB:led rgb|LM25011:supply buck dcdc|LM2576:supply buck dcdc|LM2577:supply boost dcdc|LM2705:supply boost dcdc|LM567:decoder tone pll|LSF0102:level translator shifter|LTV:optocoupler isolator|OPTO:optocoupler isolator|opto:optocoupler isolator|MAX14850:isolator digital|MCP23017:expander gpio i2c|MCP73832:charger battery liion|MOSFET-N:nmos mosfet transistor|MOSFET-P:pmos mosfet transistor|MSP430:mcu ti|NC7SB3157:switch analog spdt|NPN:npn transistor bjt|NUP4202:esd tvs protection|USBUF:esd usb filter|Omega2:module linux wifi|PA6H:gps gnss module|PCM2904:audio codec usb|PEM:mechanical nut|PIEZO:buzzer piezo audio|Preamp:amplifier rf|QUARTZ:crystal quartz clock|REL:relay switch|Realy:relay switch|RFID:rfid rf module|RJ45:connector rj45 ethernet|TCM2130:motor driver stepper|TCP232:ethernet uart module|USR-K3:ethernet uart module|TPS23750:poe supply controller|TRANSIL:transil tvs protection|TUSB2046:usb hub controller|ULN2803:transistor darlington driver|USB-micro:connector usb micro-usb|VARISTOR:varistor protection|W5500:ethernet spi controller|w5500:ethernet spi controller|ZXCT1022:amplifier current sense|max485:rs485 transceiver bus|mbed:mcu arm module|transformer-eth:transformer ethernet magnetics""".split("|"):
    k, v = s.split(":"); OK[k] = v.split()

REMOVE = {  # symbol: chybné slovo
 "ADP7118AUJZ-5.0-R7": "!reference", "BA8391G-TR": "!opamp", "74HC04": "!schmitt", "CYT1000D": "!ldo", "CYT1000D_FlexPCB": "!ldo", "CYT1000D_Dual_FlexPCB": "!ldo",
 "RF4432PRO": "!868", "NRF24L01P": "!bluetooth", "TUSB319IDRFR": "!usd", "MCP73831-2-OT": "!lion", "DS18B20+": "!-wire", "DS18B20U": "!-wire"}

def expand(lib, name, kw, desc):
    """vrací (stávající, přidaná) - dva seznamy"""
    old = [t for t in (kw or "").split() if lib == "ok1hra" or t != REMOVE.get(name)]; low = {t.lower() for t in old}; add = []; done = False
    def put(t):
        t = "!" + t
        if t not in low and t not in add: add.append(t)
    def count(): return sum(1 for t in old + add if t.startswith("!") and not NOCOUNT.match(t))
    b = lib.lstrip("!")
    if b == "ok1hra":
        for k in sorted(OK, key=len, reverse=True):
            if name.startswith(k):
                for t in OK[k]: put(t)
                break
        return old, add
    text = (name + " | " + " ".join("#" + t.lstrip("!") for t in old) + " | " + (desc or "")).lower()
    must, opt = [], []
    for l, r, m, o in R:
        if re.match(l, b) and re.search(r, text):
            must, opt = m.split(), o.split()
            break
    for t in must: put(t)
    for t in opt:
        if count() >= TARGET: break
        put(t)
    return old, add
