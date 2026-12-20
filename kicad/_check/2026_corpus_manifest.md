# 2026 customer corpus manifest

Source material for mining Petr's schematic-drawing conventions (see `STYLE_MINING_REPORT.md` once
Track A/B run). Built once, by hand-checked script, from Fakturoid's 2026 invoices → `Data/Design`
customer folders → lowest/first revision per product family. Not meant to be re-run automatically;
if the corpus needs to grow (next year's invoices, more customers), redo this derivation, don't
edit this file's selections directly.

## How it was built

1. `list_invoices` (Fakturoid, account `petrdvorak3`, `document_type=invoice`, `issued_from
   2026-01-01` to `2026-12-20`) → 68 invoices, 27 distinct clients.
2. Matched each client name to a `Data/Design` folder by name/alias (e.g. "Label Mill Systems LLC"
   → `LMS/`, "Edelman" → `Texas Instruments/`, "Profiled Group Limited" → `Profiled/`). 13 clients had
   no matching KiCad project folder (0 `.kicad_pro` found) — review-only, webinar, or consulting work
   with no schematic: Edelman/Texas Instruments, Red Pitaya, Neto, Petr Beneš, Lukas Vinter, Tomachie,
   HiSense, TLTech, Crocus Techworks, BitBeam, Digital Properties Leasing, NMRobotics, Jan Rychter.
   **Youcef Souda** has projects but is excluded on purpose — that client contractually forbids any
   AI involvement (see `project_youcef_pip_no_ai` memory).
3. Within each matched folder, grouped `.kicad_pro` files into "product families" by stripping a
   trailing revision suffix (`_V\d+`, `_R\d+`, or a bare trailing 2-digit number) and kept the lowest
   revision per family — "V01, ostatní jsou opravy" per Petr's instruction.
4. Dropped by hand: customer-supplied reference/input files that are not Petr's drawing
   (`LMS/CM5 + PoE carrier/00_zadani/...` — Chris Rattray's rev0.1 input; `LMS/HDMI_to_USB/docs/melonHD*`
   — vendor reference), empty project shells (`Fedevel/Interview_Robert/.../default.kicad_pro`,
   `CERN/Template/CERN_template`, `Elektor/.../WEBINAR.kicad_pro`), one literal duplicate
   (`Fedevel/COURSE00` duplicates `Fedevel/COURSE01`), and `Celus/Blues_agriculture_switch/Original/...`
   (Celus's own un-reviewed output, not Petr's edit of it — the sibling folder without `Original/` is
   Petr's touched copy and was kept).

## Result: 192 projects, 604 `.kicad_sch` sheets, 13 customer folders

| Folder | kept |
|---|---|
| Mouser | 81 |
| Profiled | 86 |
| LMS | 8 |
| Kruu | 5 |
| SPKTRL | 2 |
| Celus | 2 |
| Fedevel | 2 |
| Aisler, CERN, Elektor, Envisions, Rallcont, Toolsquare | 1 each |

Full list, by folder (paths relative to `Data/Design/`):

### Aisler (1)

- `Aisler/Aisler_MCP/demo/rev5_gnd_zone/BQ41Z50_V03.kicad_pro`

### CERN (1)

- `CERN/Projects/EDA-03613-V5-0_project/EDA-03613-V5-0.kicad_pro`

### Celus (2)

- `Celus/Blues_agriculture_switch/Agriculture_smart_switch/Agriculture_smart_switch.kicad_pro`
- `Celus/Smart_home_device/Smart_home_device.kicad_pro`

### Elektor (1)

- `Elektor/Webinar_2026-12/WEBINAR/CM4S_CORE_V01.kicad_pro`

### Envisions (1)

- `Envisions/LAN_LOCK_V2.0/LAN_LOCK_V2.0.kicad_pro`

### Fedevel (2)

- `Fedevel/COURSE01/COURSE01.kicad_pro`
- `Fedevel/KiCad_for_Makers/SMARTIO_V01/SMARTIO_V01.kicad_pro`

### Kruu (5)

- `Kruu/KRUU_FB_I2CFIX_V01/KRUU_FB_I2CFIX_V01.kicad_pro`
- `Kruu/KRUU_FB_MK5_V01/KRUU_FB_MK5_V01.kicad_pro`
- `Kruu/iPad_dongle/KRUU_RPIPAD_USBC_V01/KRUU_RPIPAD_USBC_V01.kicad_pro`
- `Kruu/iPad_dongle/KRUU_RPIPAD_V01/KRUU_RPIPAD_V01.kicad_pro`
- `Kruu/iPad_dongle/USBC20_BREAKOUT_V01/USBC20_BREAKOUT_V01.kicad_pro`

### LMS (8)

- `LMS/CM5 + PoE carrier/03_redesign/LMS_CM5POE_MB_V01/LMS_CM5POE_MB_V01.kicad_pro`
- `LMS/Electric tamp/LM_ELECTRIC_TAMP_IF_E1010_V01/LM_ELECTRIC_TAMP_IF_E1010_V01.kicad_pro`
- `LMS/GB-B-E1010_V01/GB-B-E1010_V01.kicad_pro`
- `LMS/GB-B-E1020_V01/GB-B-E1020_V01.kicad_pro`
- `LMS/GB-B-E1030_V01/GB-B-E1030_V01.kicad_pro`
- `LMS/GB-B-E1040_V01/GB-B-E1040_V01.kicad_pro`
- `LMS/GB-B-STM32CM5_GEN1_V01/GB-B-STM32CM5_GEN1_V01.kicad_pro`
- `LMS/HDMI_to_USB/LMS_HDMI_V01/LMS_HDMI_V01.kicad_pro`

### Mouser (81)

- `Mouser/4-20MA_RECEIVER_V01/4-20MA_RECEIVER_V01.kicad_pro`
- `Mouser/AC7343_V01/AC7343_V01.kicad_pro`
- `Mouser/ACT_PROBE_2GHZ_V01/ACT_PROBE_2GHZ_V01.kicad_pro`
- `Mouser/AD5160_V01/AD5160_V01.kicad_pro`
- `Mouser/AD5512A_V01/AD5512A_V01.kicad_pro`
- `Mouser/ADP5587_V01/ADP5587_V01.kicad_pro`
- `Mouser/AH4930Q_V01/AH4930Q_V01.kicad_pro`
- `Mouser/AM6442_V01/AM6442_V01.kicad_pro`
- `Mouser/AMA01/AMA01.kicad_pro`
- `Mouser/AP33771C_V01/AP33771C_V01.kicad_pro`
- `Mouser/BADGE_V01/BADGE_V01.kicad_pro`
- `Mouser/BME690_V01/BME690_V01.kicad_pro`
- `Mouser/BMI423_V01/BMI423_V01.kicad_pro`
- `Mouser/BQ24650_V01/BQ24650_V01.kicad_pro`
- `Mouser/BQ25186_V01/BQ25186_V01.kicad_pro`
- `Mouser/BQ25886_V01/BQ25886_V01.kicad_pro`
- `Mouser/BQ28Z610_V01/BQ28Z610_V01.kicad_pro`
- `Mouser/BQ296216_V01/BQ296216_V01.kicad_pro`
- `Mouser/BQ41Z50_V02/BQ41Z50_V02.kicad_pro`
- `Mouser/DRV8311H_V01/DRV8311H_V01.kicad_pro`
- `Mouser/FPGA_Arduino/ARCTICDUINO32_V01/ARCTICDUINO32_V01.kicad_pro`
- `Mouser/FTM_V01/FTM_V01.kicad_pro`
- `Mouser/IN100_V01/IN100_V01.kicad_pro`
- `Mouser/INA214_V01/INA214_V01.kicad_pro`
- `Mouser/INA2227_V01/INA2227_V01.kicad_pro`
- `Mouser/IQ211B_V01/IQ211B_V01.kicad_pro`
- `Mouser/IQS227D_V01/IQS227D_V01.kicad_pro`
- `Mouser/IQS390_V01/IQS390_V01.kicad_pro`
- `Mouser/IQS7221E_V01/IQS7221E_V01.kicad_pro`
- `Mouser/IQS7222A_V01/IQS7222A_V01.kicad_pro`
- `Mouser/IQS9150_V01/IQS9150_V01.kicad_pro`
- `Mouser/KTS1900_V01/KTS1900_V01.kicad_pro`
- `Mouser/LDC0851_V01/LDC0851_V01.kicad_pro`
- `Mouser/LM3645_V01/LM3645_V01.kicad_pro`
- `Mouser/LM61440_V01/LM61440_V01.kicad_pro`
- `Mouser/LMR50410_V01/LMR50410_V01.kicad_pro`
- `Mouser/LP5816_V01/LP5816_V01.kicad_pro`
- `Mouser/LT4423_V01/LT4423_V01.kicad_pro`
- `Mouser/LTM4644EY_V01/LTM4644EY_V01.kicad_pro`
- `Mouser/LTM8045EY_V01/LTM8045EY_V01.kicad_pro`
- `Mouser/MAQ473_V01/MAQ473_V01.kicad_pro`
- `Mouser/MAX77655_V01/MAX77655_V01.kicad_pro`
- `Mouser/MAX97220B_V01/MAX97220B_V01.kicad_pro`
- `Mouser/MIC155x_V01/MIC155x_V01.kicad_pro`
- `Mouser/MLX90394_V01/MLX90394_V01.kicad_pro`
- `Mouser/MLX91231_V01/MLX91231_V01.kicad_pro`
- `Mouser/MTCH9010_V01/MTCH9010_V01.kicad_pro`
- `Mouser/MXC4005XC_V01/MXC4005XC_V01.kicad_pro`
- `Mouser/NMH1000_V01/NMH1000_V01.kicad_pro`
- `Mouser/NT3H2111_V01/NT3H2111_V01.kicad_pro`
- `Mouser/PAC1811_V01/PAC1811_V01.kicad_pro`
- `Mouser/RPI CM4S/CM4S_CORE_V01/CM4S_CORE_V01.kicad_pro`
- `Mouser/RV-8263-C8_V01/RV-8263-C8_V01.kicad_pro`
- `Mouser/S-5792AN_V01/S-5792AN_V01.kicad_pro`
- `Mouser/SLG59M_V01/SLG59M_V01.kicad_pro`
- `Mouser/SO-8ADAPT_V01/SO-8ADAPT_V01.kicad_pro`
- `Mouser/ST25TN01K_V01/ST25TN01K_V01.kicad_pro`
- `Mouser/STM32C011_V01/STM32C011_V01.kicad_pro`
- `Mouser/STM32MP215F_V01/STM32MP215F_V01.kicad_pro`
- `Mouser/TCS3530_V01/TCS3530_V01.kicad_pro`
- `Mouser/TMC2130_V01/TMC2130_V01.kicad_pro`
- `Mouser/TMF8806_V01/TMF8806_V01.kicad_pro`
- `Mouser/TMP118_V01/TMP118_V01.kicad_pro`
- `Mouser/TORCH/TORCH_B01/TORCH_B01.kicad_pro`
- `Mouser/TORCH/TORCH_L01/TORCH_L01.kicad_pro`
- `Mouser/TPS25200_V01/TPS25200_V01.kicad_pro`
- `Mouser/TPS25730S_V01/TPS25730S_V01.kicad_pro`
- `Mouser/TPS25983_V01/TPS25983_V01.kicad_pro`
- `Mouser/TPS61099_V01/TPS61099_V01.kicad_pro`
- `Mouser/TSHA2101CQ_V01/TSHA2101CQ_V01.kicad_pro`
- `Mouser/TUSB2036_V01/TUSB2036_V01.kicad_pro`
- `Mouser/TUSB319_V01/TUSB319_V01.kicad_pro`
- `Mouser/UCC33420_V01/UCC33420_V01.kicad_pro`
- `Mouser/USB2422_V01/USB2422_V01.kicad_pro`
- `Mouser/USBC_UPGR01/USBC_UPGR01.kicad_pro`
- `Mouser/VCNL36758_V01/VCNL36758_V01.kicad_pro`
- `Mouser/VCNL36828P_V01/VCNL36828P_V01.kicad_pro`
- `Mouser/VEMD4210_V01/VEMD4210_V01.kicad_pro`
- `Mouser/VEML3328_V01/VEML3328_V01.kicad_pro`
- `Mouser/VN7004CH_V01/VN7004CH_V01.kicad_pro`
- `Mouser/WSEN_ISDS_V01/WSEN_ISDS_V01.kicad_pro`

### Profiled (86)

- `Profiled/! 2-phase dimmer/PLG_2FD_A01/PLG_2FD_A01.kicad_pro`
- `Profiled/! Chicken farm/PLG_CHF_A01/PLG_CHF_A01.kicad_pro`
- `Profiled/! Dimmer/DIMBASE01/DIMBASE01.kicad_pro`
- `Profiled/! Dimmer/MOSBLADE01/MOSBLADE01.kicad_pro`
- `Profiled/! Dimmer/SICBLADE01/SICBLADE01.kicad_pro`
- `Profiled/! Dual-color linear strips/PLG_DUALA01/PLG_DUALA01.kicad_pro`
- `Profiled/! Dual-color linear strips/PLG_DUALA01_panel/PLG_DUALA01_panel.kicad_pro`
- `Profiled/! Dual-color linear strips/PLG_QCLED_A01/PLG_QCLED_A01.kicad_pro`
- `Profiled/! Dual-color linear strips/PLG_QCLED_B01 4x diodes/PLG_QCLED_B01.kicad_pro`
- `Profiled/! Flicker-free linear strips/120V US docs/PLG_BP5176KIT01+BP5358/PLG_BP5176KIT01_BP5358.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_BP5176KIT01 for US/PLG_FFDKIT01.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_BP5176UNI_CAPSA01/PLG_CAPSA01.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_BP5218KIT01/PLG_BP5218KIT01.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_BP5218RKIT01/PLG_BP5218RKIT01.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_BP5358KIT01/PLG_BP5358KIT01.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_CYT1000KIT01/PLG_CYT1000KIT01.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_EG1000D/PLG_EG1000D.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFBP5176GB/PLG_FFBP5176GB.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFBP5176GC/PLG_FFBP5176GC.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFBP5176LEDS/PLG_FFBP5176LEDS.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFD01-125/PLG_FFD01.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFD02-166/PLG_FFD02_166.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFD03-166_panel/PLG_FFD03_166.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFD04-166_panel/PLG_FFD04_166.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFD05-166_panel/PLG_FFD05_166.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFD06-125_panel/PLG_FFD06-125_panel.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFD06-166/PLG_FFD06_166.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFD06-166_panel/PLG_FFD06_166_panel.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFDF720V01-125/PLG_FFDF720V01.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFDU01-625/PLG_FFDU01-625.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFDU01-625_panel/PLG_FFDU01-625_panel.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFDU01-71/PLG_FFDU01.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFE01_125MM_protostrip/PLG_FFE01_125MM.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFE01_166MM_protostrip/PLG_FFE01KIT01.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFE01_166MM_protostrip/PLG_FFE01_166MM.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFG01_125MM_protostrip/PLG_FFG01_125MM.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFG01_166MM_protostrip/PLG_FFG01_166MM.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFH01_125MM_protostrip/PLG_FFH01_125MM.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFH01_166MM_protostrip/PLG_FFH01_166MM.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFKKIT01/PLG_FFKKIT01.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFLJA2/PLG_FFLJA2.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFLJB2/PLG_FFLJB2.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFLJWA1-obsolete/PLG_FFLJWA1.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFLJWA2-obsolete/PLG_FFLJWA2.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFLJWB1-obsolete/PLG_FFLJWB1.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFLJWB2_panel-obsolete/PLG_FFLJWB2.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFLKIT01/PLG_FFLKIT01.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFLR01/PLG_FFLR01.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFLS01/PLG_FFLS01.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFMKIT01/PLG_FFMKIT01.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFU01-125/PLG_FFU01.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_FFV01-100_120LED-meter/PLG_FFV01.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_JW19813KIT01/PLG_JW19813KIT01.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_RM9003CJAKIT02/PLG_RM9003CJAKIT02.kicad_pro`
- `Profiled/! Flicker-free linear strips/PLG_SM2018EKIT01/PLG_SM2018EKIT01.kicad_pro`
- `Profiled/! Flicker-free linear strips/USB control for BP5176x prototypes/PLG_FFDKIT_AUTO_AIN01/PLG_FFDKIT_AUTO_AIN01.kicad_pro`
- `Profiled/! Flicker-free linear strips/USB control for BP5176x prototypes/PLG_FFDKIT_AUTO_C01/PLG_FFDKIT_AUTO_C01.kicad_pro`
- `Profiled/! Flicker-free linear strips/USB control for BP5176x prototypes/PLG_FFDKIT_AUTO_LED01/PLG_FFDKIT_AUTO_LED01.kicad_pro`
- `Profiled/! Flicker-free linear strips/USB control for BP5176x prototypes/PLG_FFDKIT_AUTO_R01/PLG_FFDKIT_AUTO_R01.kicad_pro`
- `Profiled/! Flicker-free linear strips/USB control for BP5176x prototypes/PLG_FFDKIT_AUTO_SIDE01/PLG_FFDKIT_AUTO_SIDE01.kicad_pro`
- `Profiled/! Flicker-free linear strips/Universal USB tester HW/! PLG_TESTER_BASE_initial_template/PLG_TESTER_BASE_V01.kicad_pro`
- `Profiled/! Flicker-free linear strips/Universal USB tester HW/PLG_AUTO_CAP_V01/PLG_AUTO_CAP_V01.kicad_pro`
- `Profiled/! Flicker-free linear strips/Universal USB tester HW/PLG_AUTO_DRV_FFD_V01/PLG_AUTO_DRV_FFD_V01.kicad_pro`
- `Profiled/! Flicker-free linear strips/Universal USB tester HW/PLG_AUTO_DRV_template_V01/PLG_AUTO_DRV_template_V01.kicad_pro`
- `Profiled/! Flicker-free linear strips/Universal USB tester HW/PLG_AUTO_LED_MCH_V01/PLG_AUTO_LED_MCH_V01.kicad_pro`
- `Profiled/! Flicker-free linear strips/Universal USB tester HW/PLG_AUTO_RES_V01/PLG_AUTO_RES_V01.kicad_pro`
- `Profiled/! Flicker-free linear strips/Universal USB tester HW/obsolete_PLG_AUTO_LED_1CH_V01/PLG_AUTO_LED_1CH_V01.kicad_pro`
- `Profiled/! Flicker-free switching strips/PLG_FFA01/PLG_FFA01.kicad_pro`
- `Profiled/! Flicker-free switching strips/PLG_FFA011/PLG_FFA011.kicad_pro`
- `Profiled/! Flicker-free switching strips/PLG_FFA04A/PLG_FFA04A.kicad_pro`
- `Profiled/! Flicker-free switching strips/PLG_FFA04B/PLG_FFA04B.kicad_pro`
- `Profiled/! Flicker-free switching strips/PLG_FFB01/PLG_FFB01.kicad_pro`
- `Profiled/! Flicker-free switching strips/PLG_FFC01/PLG_FFC01.kicad_pro`
- `Profiled/! Flicker-free switching strips/PLG_RIPPLE01/PLG_RIPPLE01.kicad_pro`
- `Profiled/! Flickering strips/! Infinity 14/INFINITY14_01/INFINITY14_01.kicad_pro`
- `Profiled/! Flickering strips/! Pogo-pins/PLG_GSF120_01/PLG_GSF120_01.kicad_pro`
- `Profiled/! Flickering strips/! Pogo-pins/PLG_GSF56_01/PLG_GSF56_01.kicad_pro`
- `Profiled/! Flickering strips/! Pogo-pins/PLG_striptool/PLG_striptool.kicad_pro`
- `Profiled/! NCSP LEDs/PLG_NCSPUPDN_F840_01/PLG_NCSPUPDN_F840_01.kicad_pro`
- `Profiled/! NCSP LEDs/PLG_NCSP_F840_01/PLG_NCSP_F840_01.kicad_pro`
- `Profiled/! Power controllers/PLG_CB01/PLG_CB01.kicad_pro`
- `Profiled/! Power controllers/PLG_CBS01/PLG_CBS01.kicad_pro`
- `Profiled/! R2R strip/PLG_ESF120_01/PLG_ESF120_01.kicad_pro`
- `Profiled/! RGB LED strip/PLG_RGB_5V01/PLG_RGB_5V01.kicad_pro`
- `Profiled/! RGB LED strip/PLG_RGB_FB01/PLG_RGB_FB01.kicad_pro`
- `Profiled/! RGB LED strip/PLG_RGB_S01/PLG_RGB_S01.kicad_pro`

### Rallcont (1)

- `Rallcont/SBGMB/01-00-00/SBGMB-01-00-00.kicad_pro`

### SPKTRL (2)

- `SPKTRL/Dock/DOCKPROTO_V01/DOCKPROTO_V01.kicad_pro`
- `SPKTRL/Ring/v2/SPKTRL_R02/SPKTRL_R02.kicad_pro`

### Toolsquare (1)

- `Toolsquare/Power PCB/Toolsquare Power PCB/PCB-Power.kicad_pro`

## Known rough edges (accepted, not reasons to stop)

- **Profiled's naming has no single convention** (`A01`, `B01`, `S01`, `F840_01`, `KIT01`…) — the
  family-grouping heuristic (strip trailing 2 digits) mostly worked but can't tell a true revision
  chain from two genuinely different products that happen to both end in `01` (e.g. the different
  LED-strip length/voltage variants `PLG_FFD01`…`PLG_FFD06`, `_125`/`_166` mm — these are different
  products, not revisions, and are all correctly kept as separate entries above). Track A/B results
  from Profiled should weight by "number of *distinct* projects agreeing", not raw sheet count, since
  many PLG projects share near-identical sub-blocks on purpose (same functional block reused).
- **Several 2026 Mouser/Kruu projects were drawn with my (Claude's) help**, per the existing hybrid
  workflow — their V01 reflects Petr's edits of my draft, not pure from-scratch hand drawing. Kept
  anyway (it is still his final say on the style), but expect Track A/B to re-confirm rules #1–12
  heavily from this subset and find the *new* signal mostly in Profiled/Celus/SPKTRL/Rallcont/CERN,
  where my involvement is minimal or none.
- `PLG_striptool`, `PLG_TESTER_BASE_V01`, `PLG_AUTO_*` (Profiled) are internal test-jig boards, not
  customer products — still Petr's own drawing, kept.
