# Missing Manufacturer Product Photos TODO

Only genuine **manufacturer product photos** (`.jpg`, `.jpeg`, `.png`, `.webp`) are stored in this repository. No AI-generated or placeholder SVG photos are used.

- **Total Catalogue SKUs:** 164
- **Verified Manufacturer Photos:** 70
- **Missing (TODO):** 94

## How to add a missing manufacturer photo

1. Open the official manufacturer product page linked below and download the official press/product photo.
2. Save it to `apps/av_rental/av_rental/public/images/products/<SKU>.jpg` (or `.png` / `.webp`), **or** upload it directly via the **Product Photo** field on the `Gear Product Reference` record in ERPNext.
3. Re-run `python3 scripts/sync-manufacturer-photos.py --audit` to validate magic bytes, update `apps/av_rental/av_rental/product_photos_manifest.json`, and remove completed items from this TODO list.

## Camera Bodies (8 missing)

- [ ] **CAM-ARRI-ALEXA265** — ARRI ALEXA 265 65mm Cinema Camera (ARRI, MPN `K1.0052000`) — [Official Product Page](https://www.arri.com/en/camera-systems/cameras/alexa-265) — Target: `apps/av_rental/av_rental/public/images/products/CAM-ARRI-ALEXA265.jpg` — _HTTP 404_
- [ ] **CAM-CAN-C400** — Canon EOS C400 6K Full-Frame (Canon, MPN `6576C002`) — [Official Product Page](https://www.canon.co.uk/video-cameras/eos-c400/) — Target: `apps/av_rental/av_rental/public/images/products/CAM-CAN-C400.jpg` — _HTTP 403_
- [ ] **CAM-PAN-BS1H** — Panasonic LUMIX BS1H Full-Frame Box Camera (Panasonic, MPN `DC-BS1H`) — [Official Product Page](https://pro-av.panasonic.net/en/products/dc-bs1h/) — Target: `apps/av_rental/av_rental/public/images/products/CAM-PAN-BS1H.jpg` — _HTTP 404_
- [ ] **CAM-SONY-BURANO** — Sony BURANO 8.6K Full-Frame Cinema Camera (Sony, MPN `MPC-2610`) — [Official Product Page](https://pro.sony/en_GB/products/digital-cinema-cameras/burano) — Target: `apps/av_rental/av_rental/public/images/products/CAM-SONY-BURANO.jpg` — _HTTP 403_
- [ ] **CAM-SONY-FX3** — Sony FX3 Full-Frame Cinema Camera (Sony, MPN `ILME-FX3`) — [Official Product Page](https://pro.sony/en_GB/products/handheld-camcorders/ilme-fx3) — Target: `apps/av_rental/av_rental/public/images/products/CAM-SONY-FX3.jpg` — _HTTP 403_
- [ ] **CAM-SONY-FX6** — Sony FX6 Full-Frame Cinema Camera (Sony, MPN `ILME-FX6V`) — [Official Product Page](https://pro.sony/en_GB/products/handheld-camcorders/ilme-fx6) — Target: `apps/av_rental/av_rental/public/images/products/CAM-SONY-FX6.jpg` — _HTTP 403_
- [ ] **CAM-SONY-FX9** — Sony PXW-FX9 6K Full-Frame Camera (Sony, MPN `PXW-FX9V`) — [Official Product Page](https://pro.sony/en_GB/products/handheld-camcorders/pxw-fx9) — Target: `apps/av_rental/av_rental/public/images/products/CAM-SONY-FX9.jpg` — _HTTP 403_
- [ ] **CAM-SONY-VENICE2-8K** — Sony VENICE 2 8K Full-Frame Camera (Sony, MPN `MPC-3628`) — [Official Product Page](https://pro.sony/en_GB/products/digital-cinema-cameras/venice2) — Target: `apps/av_rental/av_rental/public/images/products/CAM-SONY-VENICE2-8K.jpg` — _HTTP 403_

## Cinema Lenses (10 missing)

- [ ] **LNS-ANG-EZ1-3090** — Angénieux EZ-1 30-90mm T2.0 / 45-135mm T3.0 (Angénieux, MPN `EZ-1-PL-FF`) — [Official Product Page](https://www.angenieux.com/lenses/ez-series/) — Target: `apps/av_rental/av_rental/public/images/products/LNS-ANG-EZ1-3090.jpg` — _error: URLError_
- [ ] **LNS-ANG-OPT56152** — Angénieux Optimo 56-152mm T4.0 A2S 2x Anamorphic (Angénieux, MPN `OPT-56-152-A2S`) — [Official Product Page](https://www.angenieux.com/lenses/optimo-anamorphic/) — Target: `apps/av_rental/av_rental/public/images/products/LNS-ANG-OPT56152.jpg` — _error: URLError_
- [ ] **LNS-ARRI-LPL-PL** — ARRI PL-to-LPL Lens Mount Adapter (ARRI, MPN `K2.0016936`) — [Official Product Page](https://www.arri.com/en/camera-systems/cine-lenses/lpl-mount) — Target: `apps/av_rental/av_rental/public/images/products/LNS-ARRI-LPL-PL.jpg` — _HTTP 404_
- [ ] **LNS-ATLAS-ORION-SET3** — Atlas Orion 2x Anamorphic 3-Lens Set (40/65/100mm) (Atlas Lens Co., MPN `ALC-ORION-A3`) — [Official Product Page](https://atlaslensco.com/orion/) — Target: `apps/av_rental/av_rental/public/images/products/LNS-ATLAS-ORION-SET3.jpg` — _HTTP 404_
- [ ] **LNS-DZO-VESPID-90MAC** — DZOFilm Vespid 90mm T2.8 Macro Cine Lens (DZOFilm, MPN `DZO-VV90T28M-PL`) — [Official Product Page](https://www.dzofilm.com/product/vespid-macro) — Target: `apps/av_rental/av_rental/public/images/products/LNS-DZO-VESPID-90MAC.jpg` — _HTTP 404_
- [ ] **LNS-DZO-VESPID-SET6** — DZOFilm Vespid Prime 6-Lens Set (25-125mm) (DZOFilm, MPN `DZO-VV-SET6-PL`) — [Official Product Page](https://www.dzofilm.com/product/vespid) — Target: `apps/av_rental/av_rental/public/images/products/LNS-DZO-VESPID-SET6.jpg` — _HTTP 404_
- [ ] **LNS-FUJI-PREM28100** — Fujinon Premista 28-100mm T2.9 Large Format (Fujinon, MPN `PREMISTA28-100T2.9`) — [Official Product Page](https://www.fujifilm.com/us/en/business/cine-and-broadcast/cine-lenses/premista) — Target: `apps/av_rental/av_rental/public/images/products/LNS-FUJI-PREM28100.jpg` — _HTTP 404_
- [ ] **LNS-KIP-REVOLVA-RF** — KipperTie Revolva PL-to-RF Internal ND Adapter (KipperTie, MPN `KT-REV-RF`) — [Official Product Page](https://kippertie.com/product/revolva-rf-to-pl/) — Target: `apps/av_rental/av_rental/public/images/products/LNS-KIP-REVOLVA-RF.jpg` — _HTTP 404_
- [ ] **LNS-LAOWA-24PROBE** — Laowa 24mm T14 2x Periprobe Cine Lens (Laowa, MPN `VE2414PL`) — [Official Product Page](https://www.venuslens.net/product/laowa-24mm-t14-2x-periprobe/) — Target: `apps/av_rental/av_rental/public/images/products/LNS-LAOWA-24PROBE.jpg` — _HTTP 520_
- [ ] **LNS-ZEISS-CP3-SET5** — ZEISS Compact Prime CP.3 XD 5-Lens Set (ZEISS, MPN `2220-001`) — [Official Product Page](https://www.zeiss.com/consumer-products/int/cinematography/compact-prime-cp3-lenses.html) — Target: `apps/av_rental/av_rental/public/images/products/LNS-ZEISS-CP3-SET5.jpg` — _HTTP 404_

## Camera Rigging & Cages (8 missing)

- [ ] **RIG-ARRI-BP8** — ARRI BP-8 19mm Studio Bridge Plate Set (ARRI, MPN `K2.47090.0`) — [Official Product Page](https://www.arri.com/en/camera-systems/pro-camera-accessories/support-systems/bridge-plates) — Target: `apps/av_rental/av_rental/public/images/products/RIG-ARRI-BP8.jpg` — _HTTP 404_
- [ ] **RIG-ARRI-CSP1** — ARRI CSP-1 Compact Shoulder Pad (ARRI, MPN `K2.0006346`) — [Official Product Page](https://www.arri.com/en/camera-systems/pro-camera-accessories/support-systems/shoulder-pads) — Target: `apps/av_rental/av_rental/public/images/products/RIG-ARRI-CSP1.jpg` — _HTTP 404_
- [ ] **RIG-ARRI-DOVETAIL12** — ARRI Bottom Dovetail Plate 12" (ARRI, MPN `K2.0001053`) — [Official Product Page](https://www.arri.com/en/camera-systems/pro-camera-accessories/support-systems/balance-dovetails) — Target: `apps/av_rental/av_rental/public/images/products/RIG-ARRI-DOVETAIL12.jpg` — _HTTP 404_
- [ ] **RIG-ARRI-RMB3** — ARRI RMB-3 Rod Mounting Bracket (ARRI, MPN `K2.66255.0`) — [Official Product Page](https://www.arri.com/en/camera-systems/pro-camera-accessories/support-systems/rod-mounting-brackets) — Target: `apps/av_rental/av_rental/public/images/products/RIG-ARRI-RMB3.jpg` — _HTTP 404_
- [ ] **RIG-BT-LEFTFIELD3** — Bright Tangerine LeftField 3 Expert Cage Kit (Bright Tangerine, MPN `B4003.0055`) — [Official Product Page](https://www.brighttangerine.com/product/leftfield-3-expert-kit/) — Target: `apps/av_rental/av_rental/public/images/products/RIG-BT-LEFTFIELD3.jpg` — _HTTP 404_
- [ ] **RIG-NAU-NAFX6** — Nauticam NA-FX6 Underwater Cinema Housing (Nauticam, MPN `17425`) — [Official Product Page](https://www.nauticam.com/products/na-fx6-housing-for-sony-fx6-camera) — Target: `apps/av_rental/av_rental/public/images/products/RIG-NAU-NAFX6.jpg` — _HTTP 429_
- [ ] **RIG-WC-ELITE-BURANO** — Wooden Camera Elite Cage System (BURANO) (Wooden Camera, MPN `A00626`) — [Official Product Page](https://woodencamera.com/collections/sony-burano) — Target: `apps/av_rental/av_rental/public/images/products/RIG-WC-ELITE-BURANO.jpg` — _HTTP 429_
- [ ] **RIG-WC-ULTRAARM5** — Wooden Camera Ultra Arm Monitor Mount 5" (Wooden Camera, MPN `214700`) — [Official Product Page](https://woodencamera.com/products/ultra-arm-monitor-mount-3-8-16-to-3-8-16) — Target: `apps/av_rental/av_rental/public/images/products/RIG-WC-ULTRAARM5.jpg` — _HTTP 429_

## Viewfinders & Eyepieces (2 missing)

- [ ] **EVF-SONY-DVFEL200** — Sony DVF-EL200 Full HD OLED Viewfinder (Sony, MPN `DVF-EL200`) — [Official Product Page](https://pro.sony/en_GB/products/viewfinders/dvf-el200) — Target: `apps/av_rental/av_rental/public/images/products/EVF-SONY-DVFEL200.jpg` — _HTTP 403_
- [ ] **EVF-ZAC-GRATICAL** — Zacuto Gratical Eye Micro-OLED EVF (Zacuto, MPN `Z-GEYE`) — [Official Product Page](https://www.zacuto.com/products/gratical-eye) — Target: `apps/av_rental/av_rental/public/images/products/EVF-ZAC-GRATICAL.jpg` — _HTTP 429_

## Camera Support & Movement (9 missing)

- [ ] **SUP-FRF-MOVIPRO** — Freefly MōVI Pro Handheld Stabilizer (Freefly, MPN `950-00060`) — [Official Product Page](https://freeflysystems.com/movi-pro) — Target: `apps/av_rental/av_rental/public/images/products/SUP-FRF-MOVIPRO.jpg` — _no og:image or Product JSON-LD image_
- [ ] **SUP-FRF-MOVIXL** — Freefly MōVI XL Remote Stabilized Head (Freefly, MPN `950-00083`) — [Official Product Page](https://freeflysystems.com/movi-xl) — Target: `apps/av_rental/av_rental/public/images/products/SUP-FRF-MOVIXL.jpg` — _image HTTP 404_
- [ ] **SUP-FSH-10DOLLY** — J.L. Fisher Model 10 Hydraulic Studio Dolly (J.L. Fisher, MPN `JLF-MODEL10`) — [Official Product Page](https://www.jlfisher.com/dollies/model_10/) — Target: `apps/av_rental/av_rental/public/images/products/SUP-FSH-10DOLLY.jpg` — _challenge/bot-gate skipped_
- [ ] **SUP-MSE-MINIJIB** — Matthews Intel-A-Jib Compact Camera Arm (Matthews, MPN `MSE-855010`) — [Official Product Page](https://www.msegrip.com/products/intel-a-jib) — Target: `apps/av_rental/av_rental/public/images/products/SUP-MSE-MINIJIB.jpg` — _HTTP 429_
- [ ] **SUP-OCON-1030D** — OConnor Ultimate 1030D Fluid Head (OConnor, MPN `C1232-0001`) — [Official Product Page](https://www.ocon.com/products/fluid-heads/ultimate-1030d/) — Target: `apps/av_rental/av_rental/public/images/products/SUP-OCON-1030D.jpg` — _HTTP 404_
- [ ] **SUP-OCON-2575D** — OConnor Ultimate 2575D Fluid Head (OConnor, MPN `C1234-0001`) — [Official Product Page](https://www.ocon.com/products/fluid-heads/ultimate-2575d/) — Target: `apps/av_rental/av_rental/public/images/products/SUP-OCON-2575D.jpg` — _HTTP 404_
- [ ] **SUP-RB-STD-LEGS** — Ronford-Baker Standard Cine Tripod Legs (Ronford-Baker, MPN `RB-1002`) — [Official Product Page](https://www.ronfordbaker.co.uk/product/standard-tripods/) — Target: `apps/av_rental/av_rental/public/images/products/SUP-RB-STD-LEGS.jpg` — _error: URLError_
- [ ] **SUP-SACH-FLOWTECH100** — Sachtler flowtech 100 MS Carbon Legs (Sachtler, MPN `5585`) — [Official Product Page](https://www.sachtler.com/en/product/flowtech100-ms/) — Target: `apps/av_rental/av_rental/public/images/products/SUP-SACH-FLOWTECH100.jpg` — _HTTP 404_
- [ ] **SUP-STDC-M2VOLT** — Steadicam M-2 w/ Volt Stabilization Package (Steadicam, MPN `810-7910-VOLT`) — [Official Product Page](https://tiffen.com/pages/steadicam-m-2) — Target: `apps/av_rental/av_rental/public/images/products/SUP-STDC-M2VOLT.jpg` — _HTTP 404_

## Camera Control & FIZ (1 missing)

- [ ] **FIZ-TILTA-NUCLEUSM** — Tilta Nucleus-M Wireless FIZ Kit (Tilta, MPN `WLC-T03`) — [Official Product Page](https://tilta.com/shop/nucleus-m-wireless-follow-focus/) — Target: `apps/av_rental/av_rental/public/images/products/FIZ-TILTA-NUCLEUSM.jpg` — _HTTP 403_

## Matte Boxes & Filtration (3 missing)

- [ ] **FLT-ARRI-LMB4X5** — ARRI LMB 4x5 Pro Matte Box Set (ARRI, MPN `KK.0014830`) — [Official Product Page](https://www.arri.com/en/camera-systems/pro-camera-accessories/matte-boxes/lmb-4x5) — Target: `apps/av_rental/av_rental/public/images/products/FLT-ARRI-LMB4X5.jpg` — _HTTP 404_
- [ ] **FLT-BT-MISFITKICK** — Bright Tangerine Misfit Kick 3-Stage (Bright Tangerine, MPN `B1235.0001`) — [Official Product Page](https://www.brighttangerine.com/product/misfit-kick/) — Target: `apps/av_rental/av_rental/public/images/products/FLT-BT-MISFITKICK.jpg` — _HTTP 404_
- [ ] **FLT-TIF-BMIST-SET4** — Tiffen 4x5.65 Black Pro-Mist Set (1/8-1) (Tiffen, MPN `4565BPMSET4`) — [Official Product Page](https://tiffen.com/products/black-pro-mist-filter) — Target: `apps/av_rental/av_rental/public/images/products/FLT-TIF-BMIST-SET4.jpg` — _HTTP 429_

## Camera Media & Power (3 missing)

- [ ] **MED-CODEX-2TB** — Codex Compact Drive 2TB (Codex, MPN `CX.0001007`) — [Official Product Page](https://codex.online/products/capture-drives) — Target: `apps/av_rental/av_rental/public/images/products/MED-CODEX-2TB.jpg` — _HTTP 404_
- [ ] **PW-AB-DIONICXT-KIT** — Anton/Bauer Dionic XT 150Wh V-Mount 4-Kit (Anton/Bauer, MPN `8675-0136-KIT4`) — [Official Product Page](https://www.antonbauer.com/en/product/dionic-xt-150-vm/) — Target: `apps/av_rental/av_rental/public/images/products/PW-AB-DIONICXT-KIT.jpg` — _HTTP 404_
- [ ] **PW-COR-HELIXMAX** — Core SWX Helix Max 150Wh Dual-Voltage 4-Kit (Core SWX, MPN `HLX-MAX150V-KIT4`) — [Official Product Page](https://coreswx.com/product/helix-max-150/) — Target: `apps/av_rental/av_rental/public/images/products/PW-COR-HELIXMAX.jpg` — _HTTP 404_

## DIT, Timecode & Comms (3 missing)

- [ ] **DIT-AMB-NANOLOCKIT** — Ambient NanoLockit Timecode Sync Box (Ambient, MPN `ACN-NL`) — [Official Product Page](https://ambient.de/en/product/nanolockit) — Target: `apps/av_rental/av_rental/public/images/products/DIT-AMB-NANOLOCKIT.jpg` — _HTTP 429_
- [ ] **DIT-AUT-EXP17** — Autocue Explorer 17" Teleprompter Package (Autocue, MPN `AUT-EXP-17`) — [Official Product Page](https://www.autocue.com/products/explorer-teleprompter) — Target: `apps/av_rental/av_rental/public/images/products/DIT-AUT-EXP17.jpg` — _HTTP 404_
- [ ] **DIT-CLR-FREESPEAK2** — Clear-Com FreeSpeak II 5-Beltpack Wireless Kit (Clear-Com, MPN `FSII-BASE-II`) — [Official Product Page](https://www.clearcom.com/product/freespeak-ii/) — Target: `apps/av_rental/av_rental/public/images/products/DIT-CLR-FREESPEAK2.jpg` — _no og:image or Product JSON-LD image_

## Drones & Aerial Systems (3 missing)

- [ ] **DRN-DJI-M350RTK** — DJI Matrice 350 RTK Heavy Enterprise Drone (DJI, MPN `CP.EN.00000478.01`) — [Official Product Page](https://enterprise.dji.com/matrice-350-rtk) — Target: `apps/av_rental/av_rental/public/images/products/DRN-DJI-M350RTK.jpg` — _challenge/bot-gate skipped_
- [ ] **DRN-GRM-PIXYLR** — Gremsy Pixy LR Quick-Release Payload Gimbal (Gremsy, MPN `GRM-PIXY-LR`) — [Official Product Page](https://gremsy.com/pixy-lr) — Target: `apps/av_rental/av_rental/public/images/products/DRN-GRM-PIXYLR.jpg` — _HTTP 404_
- [ ] **DRN-IFL-TAURUSX8** — iFlight Taurus X8 Pro Cinelifter Drone (iFlight, MPN `IFL-TAURUS-X8PRO`) — [Official Product Page](https://shop.iflight.com/taurus-x8-pro-bnf-pro1919) — Target: `apps/av_rental/av_rental/public/images/products/DRN-IFL-TAURUSX8.jpg` — _HTTP 404_

## Video & Monitoring (6 missing)

- [ ] **VD-ATM-SHOGUNULTRA** — Atomos Shogun Ultra 7" HDR Monitor-Recorder (Atomos, MPN `ATOMSHG002`) — [Official Product Page](https://www.atomos.com/explore/shogun-ultra/) — Target: `apps/av_rental/av_rental/public/images/products/VD-ATM-SHOGUNULTRA.jpg` — _HTTP 403_
- [ ] **VD-FSI-DM241** — Flanders Scientific DM241 24" Reference Monitor (Flanders Scientific, MPN `DM241`) — [Official Product Page](https://www.flandersscientific.com/DM241/) — Target: `apps/av_rental/av_rental/public/images/products/VD-FSI-DM241.jpg` — _HTTP 404_
- [ ] **VD-PK-BM7II** — Portkeys BM7 II DS 7" 2200-nit Monitor (Portkeys, MPN `BM7-II-DS`) — [Official Product Page](https://www.portkeys.com/bm7-ii-ds/) — Target: `apps/av_rental/av_rental/public/images/products/VD-PK-BM7II.jpg` — _error: RemoteDisconnected_
- [ ] **VD-SHD-CINE13** — SmallHD Cine 13 4K High-Bright Monitor (SmallHD, MPN `MON-CINE-13`) — [Official Product Page](https://smallhd.com/products/cine-13) — Target: `apps/av_rental/av_rental/public/images/products/VD-SHD-CINE13.jpg` — _HTTP 429_
- [ ] **VD-SHD-CINE18** — SmallHD Cine 18 4K High-Bright Monitor (SmallHD, MPN `MON-CINE-18`) — [Official Product Page](https://smallhd.com/products/cine-18) — Target: `apps/av_rental/av_rental/public/images/products/VD-SHD-CINE18.jpg` — _HTTP 429_
- [ ] **VD-SHD-CINE7** — SmallHD Cine 7 On-Camera Monitor (SmallHD, MPN `MON-CINE-7`) — [Official Product Page](https://smallhd.com/products/cine-7) — Target: `apps/av_rental/av_rental/public/images/products/VD-SHD-CINE7.jpg` — _HTTP 429_

## Lighting (12 missing)

- [ ] **LT-APU-100D** — Aputure Amaran 100d S Small COB (Aputure, MPN `APA0230A10`) — [Official Product Page](https://www.aputure.com/products/amaran-100d-s/) — Target: `apps/av_rental/av_rental/public/images/products/LT-APU-100D.jpg` — _HTTP 429_
- [ ] **LT-APU-F21C** — Aputure Amaran F21c RGBWW Flex Mat (30x60) (Aputure, MPN `APA0216A10`) — [Official Product Page](https://www.aputure.com/products/amaran-f21c/) — Target: `apps/av_rental/av_rental/public/images/products/LT-APU-F21C.jpg` — _HTTP 429_
- [ ] **LT-APU-F22C** — Aputure Amaran F22c RGBWW Flex Mat (60x60) (Aputure, MPN `APA0218A10`) — [Official Product Page](https://www.aputure.com/products/amaran-f22c/) — Target: `apps/av_rental/av_rental/public/images/products/LT-APU-F22C.jpg` — _HTTP 429_
- [ ] **LT-APU-LS1200DPRO** — Aputure LS 1200d Pro Daylight COB (Aputure, MPN `APU-LS1200DPRO`) — [Official Product Page](https://www.aputure.com/products/ls-1200d-pro/) — Target: `apps/av_rental/av_rental/public/images/products/LT-APU-LS1200DPRO.jpg` — _HTTP 429_
- [ ] **LT-APU-LS300X** — Aputure LS 300x Bi-Color COB (Aputure, MPN `APU-LS300X`) — [Official Product Page](https://www.aputure.com/products/ls-300x/) — Target: `apps/av_rental/av_rental/public/images/products/LT-APU-LS300X.jpg` — _HTTP 429_
- [ ] **LT-APU-LS600DPRO** — Aputure LS 600d Pro Daylight COB (Aputure, MPN `APU-LS600DPRO`) — [Official Product Page](https://www.aputure.com/products/ls-600d-pro/) — Target: `apps/av_rental/av_rental/public/images/products/LT-APU-LS600DPRO.jpg` — _HTTP 429_
- [ ] **LT-ARRI-S60C** — ARRI SkyPanel S60-C 2x1 Soft LED (ARRI, MPN `L0.0007067`) — [Official Product Page](https://www.arri.com/en/lighting/led/skypanel/s60-c) — Target: `apps/av_rental/av_rental/public/images/products/LT-ARRI-S60C.jpg` — _HTTP 404_
- [ ] **LT-ARRI-SKYPANELX21** — ARRI SkyPanel X21 IP66 Modular LED (ARRI, MPN `L0.0046250`) — [Official Product Page](https://www.arri.com/en/lighting/led/skypanel-x) — Target: `apps/av_rental/av_rental/public/images/products/LT-ARRI-SKYPANELX21.jpg` — _HTTP 404_
- [ ] **LT-CRS-VORTEX8** — Creamsource Vortex8 IP65 2x1 Soft LED (Creamsource, MPN `K-CSV8-001`) — [Official Product Page](https://creamsource.com/product/vortex8/) — Target: `apps/av_rental/av_rental/public/images/products/LT-CRS-VORTEX8.jpg` — _HTTP 520_
- [ ] **LT-ETC-S4LED3** — ETC Source Four LED Series 3 Lustr X8 (ETC, MPN `S4LED3-LUSTRX8`) — [Official Product Page](https://www.etcconnect.com/Products/Lighting-Fixtures/Source-Four-LED-Series-3/) — Target: `apps/av_rental/av_rental/public/images/products/LT-ETC-S4LED3.jpg` — _HTTP 404_
- [ ] **LT-NAN-FORZA500B2** — Nanlite Forza 500B II Bi-Color COB (Nanlite, MPN `FORZA500BII`) — [Official Product Page](https://www.nanlite.com/product/forza-500b-ii) — Target: `apps/av_rental/av_rental/public/images/products/LT-NAN-FORZA500B2.jpg` — _no og:image or Product JSON-LD image_
- [ ] **LT-ROBE-SPIIDER** — Robe Spiider LED WashBeam (Robe, MPN `10010530`) — [Official Product Page](https://www.robe.cz/spiider) — Target: `apps/av_rental/av_rental/public/images/products/LT-ROBE-SPIIDER.jpg` — _generic og-image logo skipped (JS-rendered page)_

## Grip & Support (10 missing)

- [ ] **GR-AVG-A1035CS** — Avenger A1035CS Steel Combo Stand (3.5m) (Avenger, MPN `A1035CS`) — [Official Product Page](https://www.manfrotto.com/global/avenger-combo-steel-stand-35-a1035cs/) — Target: `apps/av_rental/av_rental/public/images/products/GR-AVG-A1035CS.jpg` — _HTTP 404_
- [ ] **GR-AVG-A2030D** — Avenger A2030DKIT 40" C-Stand Kit (Avenger, MPN `A2030DKIT`) — [Official Product Page](https://www.manfrotto.com/global/avenger-c-stand-kit-30-with-detachable-base-a2030dkit/) — Target: `apps/av_rental/av_rental/public/images/products/GR-AVG-A2030D.jpg` — _HTTP 404_
- [ ] **GR-AVG-B7038-LJ** — Avenger B7038 Long John Silver Junior Stand (Avenger, MPN `B7038`) — [Official Product Page](https://www.manfrotto.com/global/avenger/) — Target: `apps/av_rental/av_rental/public/images/products/GR-AVG-B7038-LJ.jpg` — _HTTP 404_
- [ ] **GR-INOV-ECHO36** — Inovativ Echo 36 Camera / DIT Cart (Inovativ, MPN `501-636`) — [Official Product Page](https://www.inovativ.com/products/echo-36) — Target: `apps/av_rental/av_rental/public/images/products/GR-INOV-ECHO36.jpg` — _HTTP 429_
- [ ] **GR-KPO-SW10B** — Kupo SW-10B 10kg Saddle Sandbag (Kupo, MPN `SW-10B`) — [Official Product Page](https://kupogrip.com/products/sandbag/) — Target: `apps/av_rental/av_rental/public/images/products/GR-KPO-SW10B.jpg` — _HTTP 404_
- [ ] **GR-MAN-007BSU** — Manfrotto 007BSU Cine Steel Stand (Manfrotto, MPN `007BSU`) — [Official Product Page](https://www.manfrotto.com/global/black-chrome-plated-3-section-steel-stand-007bsu/) — Target: `apps/av_rental/av_rental/public/images/products/GR-MAN-007BSU.jpg` — _no og:image or Product JSON-LD image_
- [ ] **GR-MAN-035** — Manfrotto 035 Super Clamp w/ 036 Stud (Manfrotto, MPN `035RL`) — [Official Product Page](https://www.manfrotto.com/global/035-super-clamp-without-stud-includes-035wdg-wedge-035/) — Target: `apps/av_rental/av_rental/public/images/products/GR-MAN-035.jpg` — _HTTP 404_
- [ ] **GR-MSE-8X8-FRAME** — Matthews 8x8 Overhead Frame & Rag Kit (Matthews, MPN `MSE-8X8-KIT`) — [Official Product Page](https://www.msegrip.com/collections/overhead-frames-and-rags) — Target: `apps/av_rental/av_rental/public/images/products/GR-MSE-8X8-FRAME.jpg` — _HTTP 404_
- [ ] **GR-MSE-APBX-FAM** — Matthews Apple Box Family Set (4-Piece) (Matthews, MPN `MSE-389000`) — [Official Product Page](https://www.msegrip.com/products/apple-boxes) — Target: `apps/av_rental/av_rental/public/images/products/GR-MSE-APBX-FAM.jpg` — _HTTP 404_
- [ ] **GRP-AVN-A5036CS** — Avenger A5036CS Heavy Roller Stand (Avenger, MPN `A5036CS`) — [Official Product Page](https://www.manfrotto.com/global/avenger-36-roller-stand-with-folding-base-a5036cs/) — Target: `apps/av_rental/av_rental/public/images/products/GRP-AVN-A5036CS.jpg` — _HTTP 404_

## Audio (1 missing)

- [ ] **AU-LEC-DSQD** — Lectrosonics DSQD 4-Channel Digital Receiver (Lectrosonics, MPN `DSQD`) — [Official Product Page](https://www.lectrosonics.com/dsqd-digital-slot-receiver.html) — Target: `apps/av_rental/av_rental/public/images/products/AU-LEC-DSQD.jpg` — _error: RemoteDisconnected_

## Atmospherics & FX (1 missing)

- [ ] **FX-MDG-ATME** — MDG ATMe Atmospheric Haze Generator (MDG, MPN `MDG-ATME`) — [Official Product Page](https://www.mdgfog.com/products/atme) — Target: `apps/av_rental/av_rental/public/images/products/FX-MDG-ATME.jpg` — _HTTP 404_

## Catering & Craft Services (9 missing)

- [ ] **CAT-BUNN-AXIOM** — Bunn AXIOM Commercial Batch Coffee Brewer (Bunn, MPN `38700.0001`) — [Official Product Page](https://commercial.bunn.com/38700.0001) — Target: `apps/av_rental/av_rental/public/images/products/CAT-BUNN-AXIOM.jpg` — _no og:image or Product JSON-LD image_
- [ ] **CAT-CCF-PRO90X** — Camp Chef Pro 90X 3-Burner Field Stove (Camp Chef, MPN `TB90LW`) — [Official Product Page](https://www.campchef.com/pro-90x-three-burner-stove/CC-TB90LW.html) — Target: `apps/av_rental/av_rental/public/images/products/CAT-CCF-PRO90X.jpg` — _HTTP 404_
- [ ] **CAT-EZUP-END10X10** — E-Z UP Endeavor 10x10 Commercial Canopy (E-Z UP, MPN `EC1010BK`) — [Official Product Page](https://www.ezup.com/endeavor.html) — Target: `apps/av_rental/av_rental/public/images/products/CAT-EZUP-END10X10.jpg` — _HTTP 404_
- [ ] **CAT-EZUP-END10X20** — E-Z UP Endeavor 10x20 Catering Canopy (E-Z UP, MPN `EC1020BK`) — [Official Product Page](https://www.ezup.com/endeavor-10x20.html) — Target: `apps/av_rental/av_rental/public/images/products/CAT-EZUP-END10X20.jpg` — _HTTP 404_
- [ ] **CAT-HND-EU2200I** — Honda EU2200i Quiet Inverter Generator (Honda Power, MPN `EU2200ITAN`) — [Official Product Page](https://powerequipment.honda.com/generators/models/eu2200i) — Target: `apps/av_rental/av_rental/public/images/products/CAT-HND-EU2200I.jpg` — _HTTP 403_
- [ ] **CAT-HND-EU7000IS** — Honda EU7000is 7kW Super-Quiet Generator (Honda Power, MPN `EU7000ISNAN`) — [Official Product Page](https://powerequipment.honda.com/generators/models/eu7000is) — Target: `apps/av_rental/av_rental/public/images/products/CAT-HND-EU7000IS.jpg` — _HTTP 403_
- [ ] **CAT-VOL-CHAFER4** — Vollrath Full-Size Stainless Chafer 4-Pack (Vollrath, MPN `46121-4PK`) — [Official Product Page](https://www.vollrathfoodservice.com/products/buffet-and-serving/chafers) — Target: `apps/av_rental/av_rental/public/images/products/CAT-VOL-CHAFER4.jpg` — _HTTP 404_
- [ ] **CAT-VOL-MIRAGEPRO** — Vollrath Mirage Pro 1800W Induction Range (Vollrath, MPN `59500P`) — [Official Product Page](https://www.vollrathfoodservice.com/products/countertop-equipment/induction-ranges/mirage-pro-countertop-induction-ranges) — Target: `apps/av_rental/av_rental/public/images/products/CAT-VOL-MIRAGEPRO.jpg` — _HTTP 404_
- [ ] **CAT-YETI-SILO6G** — YETI Silo 6G Insulated Water Cooler (YETI, MPN `YS6GW`) — [Official Product Page](https://www.yeti.com/coolers/hard-coolers/silo-6g.html) — Target: `apps/av_rental/av_rental/public/images/products/CAT-YETI-SILO6G.jpg` — _HTTP 404_

## Location & Production Support (5 missing)

- [ ] **LOC-FLM-DIRCHAIR6** — Filmcraft Tall Director's Chair 6-Pack (Filmcraft, MPN `FC-TALL-6PK`) — [Official Product Page](https://filmcraftla.com/collections/directors-chairs) — Target: `apps/av_rental/av_rental/public/images/products/LOC-FLM-DIRCHAIR6.jpg` — _HTTP 429_
- [ ] **LOC-JIF-J4000** — Jiffy Steamer J-4000 Commercial Wardrobe Steamer (Jiffy Steamer, MPN `J-4000`) — [Official Product Page](https://jiffysteamer.com/product/j-4000-garment-steamer/) — Target: `apps/av_rental/av_rental/public/images/products/LOC-JIF-J4000.jpg` — _HTTP 404_
- [ ] **LOC-LFT-TABLE6PACK** — Lifetime 6ft Commercial Folding Table 6-Pack (Lifetime, MPN `80160-6PK`) — [Official Product Page](https://www.lifetime.com/lifetime-80160-6-foot-commercial-folding-table) — Target: `apps/av_rental/av_rental/public/images/products/LOC-LFT-TABLE6PACK.jpg` — _no og:image or Product JSON-LD image_
- [ ] **LOC-MOT-CP200D12** — Motorola CP200d 12-Radio Production Kit (Motorola Solutions, MPN `AAH01QDC9JC2AN-12`) — [Official Product Page](https://www.motorolasolutions.com/en_us/products/two-way-radios/commercial-business-radios/on-site-business-radios/cp200d.html) — Target: `apps/av_rental/av_rental/public/images/products/LOC-MOT-CP200D12.jpg` — _HTTP 404_
- [ ] **LOC-PEP-BR1PRO5G** — Peplink MAX BR1 Pro 5G Production Router (Peplink, MPN `MAX-BR1-PRO-5GN-T-PRM`) — [Official Product Page](https://www.peplink.com/products/max-single-cellular-br1-pro-5g/) — Target: `apps/av_rental/av_rental/public/images/products/LOC-PEP-BR1PRO5G.jpg` — _HTTP 404_
