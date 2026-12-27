# Gear Catalog Reference (Camera, Drones, Lighting, Grip, Audio, DIT & Catering)

Generated directly from `apps/av_rental/av_rental/catalog.py` and `apps/av_rental/av_rental/catalog_products.py`.

- **Departments:** 20
- **Gear Item Types:** 154
- **Brand Templates:** 97
- **Product References (SKUs):** 164
- **Atomized Composite SKUs (Hidden Sub-Components):** 141 (see [composite-items-and-frankenstein-strategy.md](./composite-items-and-frankenstein-strategy.md))
- **Verified Manufacturer Photos:** 70 (stored under `apps/av_rental/av_rental/public/images/products/`)
- **Missing Manufacturer Photos (TODO):** 94 — tracked in [missing-product-photos-todo.md](./missing-product-photos-todo.md)

> **Photo policy:** No AI-generated or placeholder SVG product photos are used. Every SKU either links to a verified raster manufacturer photo (`.jpg`, `.png`, `.webp`) or is marked `TODO - Missing Manufacturer Photo`.

## Seed & Sync Commands

```bash
# Sync genuine manufacturer photos & regenerate docs/missing-product-photos-todo.md
python3 scripts/sync-manufacturer-photos.py --audit
python3 scripts/sync-manufacturer-photos.py --fetch

# Seed taxonomy, brand templates, and product references into ERPNext
./scripts/seed-catalog.sh
```

## Departments & Product References

### Camera Bodies (9 types, 15 SKUs)

**Item Types:** `CAM-CINE-LF` (Large Format Cinema Camera), `CAM-CINE-S35` (Super 35 Cinema Camera), `CAM-COMPACT-CINE` (Compact / Mid-Size Cinema Camera), `CAM-HYBRID-MIRRORLESS` (Full-Frame Hybrid / B-Cam), `CAM-BROADCAST-ENG` (Broadcast / Studio Camera), `CAM-HIGH-SPEED` (High-Speed Camera), `CAM-ACTION-POV` (Crash / POV / Action Camera), `CAM-MEDIUM-FMT` (Medium Format Cinema Camera), `CAM-BOX-CRASH` (Box / Crash Cinema Camera)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Spec Link |
| --- | --- | --- | --- | --- | ---: | ---: | --- | --- |
| `CAM-ARRI-ALEXA265` | ARRI ALEXA 265 65mm Cinema Camera | ARRI | `K1.0052000` | XPL (65mm) | 1150 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/camera-systems/cameras/alexa-265) |
| `CAM-ARRI-ALEXA35` | ARRI ALEXA 35 Production Body | ARRI | `K1.0040000` | LPL (PL via adapter) | 650 | 4 roles | `CAM-ARRI-ALEXA35.jpg` | [Spec](https://www.arri.com/en/camera-systems/cameras/alexa-35) |
| `CAM-ARRI-MINILF` | ARRI ALEXA Mini LF Camera Body | ARRI | `K1.0024074` | LPL (PL via adapter) | 720 | 4 roles | `CAM-ARRI-MINILF.jpg` | [Spec](https://www.arri.com/en/camera-systems/cameras/alexa-mini-lf) |
| `CAM-BMD-PYXIS6K` | Blackmagic PYXIS 6K (L-Mount / PL) | Blackmagic Design | `CINEURSAMWPYX6KLF` | L-Mount / EF / PL | 125 | 3 roles | `CAM-BMD-PYXIS6K.jpg` | [Spec](https://www.blackmagicdesign.com/products/blackmagicpyxis) |
| `CAM-BMD-URSACINE12K` | Blackmagic URSA Cine 12K LF Body | Blackmagic Design | `CINEURSAMWC12KLF` | PL / LPL / EF interchangeable | 390 | 3 roles | `CAM-BMD-URSACINE12K.jpg` | [Spec](https://www.blackmagicdesign.com/products/blackmagicursacine) |
| `CAM-CAN-C400` | Canon EOS C400 6K Full-Frame | Canon | `6576C002` | RF (PL adapter included option) | 185 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.canon.co.uk/video-cameras/eos-c400/) |
| `CAM-DJI-RONIN4D8K` | DJI Ronin 4D-8K 4-Axis Cinema System | DJI | `CP.RN.00000334.01` | DL / E / M / PL | 295 | 4 roles | `CAM-DJI-RONIN4D8K.png` | [Spec](https://www.dji.com/ronin-4d) |
| `CAM-PAN-BS1H` | Panasonic LUMIX BS1H Full-Frame Box Camera | Panasonic | `DC-BS1H` | L-Mount | 85 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://pro-av.panasonic.net/en/products/dc-bs1h/) |
| `CAM-RED-KOMODOX` | RED KOMODO-X 6K Cinema Camera | RED | `710-0386` | Locking RF (PL adapter ready) | 210 | 3 roles | `CAM-RED-KOMODOX.jpg` | [Spec](https://www.red.com/komodo-x) |
| `CAM-RED-VRAPTOR-X` | RED V-RAPTOR [X] 8K VV | RED | `710-0393` | Locking RF (PL adapter ready) | 520 | 3 roles | `CAM-RED-VRAPTOR-X.jpg` | [Spec](https://www.red.com/v-raptor-x) |
| `CAM-SONY-BURANO` | Sony BURANO 8.6K Full-Frame Cinema Camera | Sony | `MPC-2610` | PL / Lever-Lock E-Mount | 380 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://pro.sony/en_GB/products/digital-cinema-cameras/burano) |
| `CAM-SONY-FX3` | Sony FX3 Full-Frame Cinema Camera | Sony | `ILME-FX3` | E-Mount | 95 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://pro.sony/en_GB/products/handheld-camcorders/ilme-fx3) |
| `CAM-SONY-FX6` | Sony FX6 Full-Frame Cinema Camera | Sony | `ILME-FX6V` | E-Mount | 155 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://pro.sony/en_GB/products/handheld-camcorders/ilme-fx6) |
| `CAM-SONY-FX9` | Sony PXW-FX9 6K Full-Frame Camera | Sony | `PXW-FX9V` | Lever-Lock E-Mount | 195 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://pro.sony/en_GB/products/handheld-camcorders/pxw-fx9) |
| `CAM-SONY-VENICE2-8K` | Sony VENICE 2 8K Full-Frame Camera | Sony | `MPC-3628` | PL / Lever-Lock E-Mount | 680 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://pro.sony/en_GB/products/digital-cinema-cameras/venice2) |

### Cinema Lenses (13 types, 16 SKUs)

**Item Types:** `LNS-PRIME-FF-SET` (Full-Frame Cinema Prime Set), `LNS-PRIME-S35-SET` (Super 35 Cinema Prime Set), `LNS-ANAMORPHIC-SET` (Anamorphic Prime Set), `LNS-VINTAGE-SET` (Vintage / Character Prime Set), `LNS-ZOOM-CINE-STD` (Standard Cinema Zoom), `LNS-ZOOM-CINE-WIDE` (Wide Cinema Zoom), `LNS-ZOOM-CINE-TELE` (Telephoto Cinema Zoom), `LNS-MACRO-PROBE` (Macro / Probe Lens), `LNS-STILLS-AF` (Autofocus Photo / Hybrid Lens), `LNS-ADAPTER` (Lens Mount Adapter), `LNS-ANAMORPHIC-ZOOM` (Anamorphic Zoom Lens), `LNS-EXTENDER` (Optical Teleconverter / Expander), `LNS-CINE-TILT-SHIFT` (Cine Tilt-Shift / Specialty Optics)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Spec Link |
| --- | --- | --- | --- | --- | ---: | ---: | --- | --- |
| `LNS-ANG-EZ1-3090` | Angénieux EZ-1 30-90mm T2.0 / 45-135mm T3.0 | Angénieux | `EZ-1-PL-FF` | PL / EF (S35 & FF rear groups) | 195 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.angenieux.com/lenses/ez-series/) |
| `LNS-ANG-OPT56152` | Angénieux Optimo 56-152mm T4.0 A2S 2x Anamorphic | Angénieux | `OPT-56-152-A2S` | PL | 380 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.angenieux.com/lenses/optimo-anamorphic/) |
| `LNS-ARRI-LPL-PL` | ARRI PL-to-LPL Lens Mount Adapter | ARRI | `K2.0016936` | LPL body to PL lens | 28 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/camera-systems/cine-lenses/lpl-mount) |
| `LNS-ARRI-SIGP-SET6` | ARRI Signature Prime 6-Lens Set (18-125mm) | ARRI | `KK.0020165` | LPL (LDS-2) | 950 | 7 roles | `LNS-ARRI-SIGP-SET6.jpg` | [Spec](https://www.arri.com/en/camera-systems/cine-lenses/signature-lenses) |
| `LNS-ATLAS-ORION-SET3` | Atlas Orion 2x Anamorphic 3-Lens Set (40/65/100mm) | Atlas Lens Co. | `ALC-ORION-A3` | PL / EF | 420 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://atlaslensco.com/orion/) |
| `LNS-COOKE-ANA-SET5` | Cooke Anamorphic/i SF 2x 5-Lens Set | Cooke | `CANA-SF-SET5` | PL (/i Technology) | 920 | 6 roles | `LNS-COOKE-ANA-SET5.webp` | [Spec](https://cookeoptics.com/lens/anamorphic-i-full-frame-plus/) |
| `LNS-COOKE-S4I-SET6` | Cooke S4/i Classic 6-Lens Set (18-100mm) | Cooke | `CS4I-SET6` | PL (/i Technology) | 720 | 7 roles | `LNS-COOKE-S4I-SET6.jpg` | [Spec](https://cookeoptics.com/lens/s4-i/) |
| `LNS-DZO-VESPID-90MAC` | DZOFilm Vespid 90mm T2.8 Macro Cine Lens | DZOFilm | `DZO-VV90T28M-PL` | PL / EF | 65 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.dzofilm.com/product/vespid-macro) |
| `LNS-DZO-VESPID-SET6` | DZOFilm Vespid Prime 6-Lens Set (25-125mm) | DZOFilm | `DZO-VV-SET6-PL` | PL / EF interchangeable | 260 | 6 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.dzofilm.com/product/vespid) |
| `LNS-FUJI-PREM28100` | Fujinon Premista 28-100mm T2.9 Large Format | Fujinon | `PREMISTA28-100T2.9` | PL (ZEISS eXtended Data) | 295 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.fujifilm.com/us/en/business/cine-and-broadcast/cine-lenses/premista) |
| `LNS-KIP-REVOLVA-RF` | KipperTie Revolva PL-to-RF Internal ND Adapter | KipperTie | `KT-REV-RF` | RF body to PL lens | 45 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://kippertie.com/product/revolva-rf-to-pl/) |
| `LNS-LAOWA-24PROBE` | Laowa 24mm T14 2x Periprobe Cine Lens | Laowa | `VE2414PL` | PL / EF / E / RF | 95 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.venuslens.net/product/laowa-24mm-t14-2x-periprobe/) |
| `LNS-LEITZ-PRIME-SET6` | Leitz Prime T1.8 6-Lens Set (21-100mm) | Leitz | `LC-PRIME-SET6` | LPL / PL (Cooke /i) | 1050 | 7 roles | `LNS-LEITZ-PRIME-SET6.webp` | [Spec](https://www.leitz-cine.com/product/leitz-prime) |
| `LNS-SIGMA-FF-SET5` | Sigma FF High Speed Prime 5-Lens Set (20-85mm) | Sigma | `SIG-FFHSP-SET5` | PL / EF / E-Mount | 380 | 5 roles | `LNS-SIGMA-FF-SET5.jpg` | [Spec](https://www.sigma-global.com/en/cine-lenses/ff-high-speed-prime/) |
| `LNS-ZEISS-CP3-SET5` | ZEISS Compact Prime CP.3 XD 5-Lens Set | ZEISS | `2220-001` | PL / EF / E (eXtended Data) | 310 | 5 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.zeiss.com/consumer-products/int/cinematography/compact-prime-cp3-lenses.html) |
| `LNS-ZEISS-SUPREME-SET6` | ZEISS Supreme Prime 6-Lens Set (21-100mm) | ZEISS | `2240-001` | PL / LPL (eXtended Data) | 850 | 7 roles | `LNS-ZEISS-SUPREME-SET6.png` | [Spec](https://www.zeiss.com/consumer-products/int/cinematography/supreme-prime-lenses.html) |

### Camera Rigging & Cages (7 types, 8 SKUs)

**Item Types:** `RIG-BRIDGE-PLATE` (15mm / 19mm Studio Bridge Plate), `RIG-CAGE-TOP` (Camera Cage & Top Plate), `RIG-DOVETAIL` (Balance Dovetail Plate), `RIG-MONITOR-ARM` (Articulating Monitor Arm), `RIG-SHOULDER-GRIP` (Shoulder Rig & Handgrips), `RIG-ROD-SUPPORT` (15mm / 19mm Rod Support System), `RIG-UNDERWATER` (Underwater Cinema Housing)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Spec Link |
| --- | --- | --- | --- | --- | ---: | ---: | --- | --- |
| `RIG-ARRI-BP8` | ARRI BP-8 19mm Studio Bridge Plate Set | ARRI | `K2.47090.0` | ARRI Dovetail / 19mm Studio | 18 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/camera-systems/pro-camera-accessories/support-systems/bridge-plates) |
| `RIG-ARRI-CSP1` | ARRI CSP-1 Compact Shoulder Pad | ARRI | `K2.0006346` | ARRI Rosette / VCT | 24 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/camera-systems/pro-camera-accessories/support-systems/shoulder-pads) |
| `RIG-ARRI-DOVETAIL12` | ARRI Bottom Dovetail Plate 12" | ARRI | `K2.0001053` | ARRI Standard Dovetail | 14 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/camera-systems/pro-camera-accessories/support-systems/balance-dovetails) |
| `RIG-ARRI-RMB3` | ARRI RMB-3 Rod Mounting Bracket | ARRI | `K2.66255.0` | 19mm (15mm via bushing) | 10 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/camera-systems/pro-camera-accessories/support-systems/rod-mounting-brackets) |
| `RIG-BT-LEFTFIELD3` | Bright Tangerine LeftField 3 Expert Cage Kit | Bright Tangerine | `B4003.0055` | ARRI Pin-Lock / NATO / 15mm LWS | 28 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.brighttangerine.com/product/leftfield-3-expert-kit/) |
| `RIG-NAU-NAFX6` | Nauticam NA-FX6 Underwater Cinema Housing | Nauticam | `17425` | N120 Optical Port System | 295 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.nauticam.com/products/na-fx6-housing-for-sony-fx6-camera) |
| `RIG-WC-ELITE-BURANO` | Wooden Camera Elite Cage System (BURANO) | Wooden Camera | `A00626` | ARRI Pin-Lock / 15mm LWS | 26 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://woodencamera.com/collections/sony-burano) |
| `RIG-WC-ULTRAARM5` | Wooden Camera Ultra Arm Monitor Mount 5" | Wooden Camera | `214700` | 3/8" ARRI Pin-Lock | 10 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://woodencamera.com/products/ultra-arm-monitor-mount-3-8-16-to-3-8-16) |

### Viewfinders & Eyepieces (3 types, 5 SKUs)

**Item Types:** `EVF-ELECTRONIC` (Electronic Viewfinder (EVF)), `EVF-DIRECTORS` (Optical Director's Viewfinder), `EVF-EYEPIECE-EXT` (Eyepiece Leveler & Extension)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Spec Link |
| --- | --- | --- | --- | --- | ---: | ---: | --- | --- |
| `EVF-AG-MARKVB` | Alan Gordon Mark Vb Director's Viewfinder | Alan Gordon | `AG-MVB` | Handheld Optical | 38 | Atomic | `EVF-AG-MARKVB.jpg` | [Spec](https://www.alangordon.com/product/mark-vb-directors-viewfinder/) |
| `EVF-ARRI-EXT1` | ARRI Eyepiece Extension / Leveler Kit | ARRI | `K2.0022988` | MVF-2 / EVF Bracket | 22 | 2 roles | `EVF-ARRI-EXT1.png` | [Spec](https://www.arri.com/en/camera-systems/pro-camera-accessories) |
| `EVF-ARRI-MVF2` | ARRI MVF-2 OLED Electronic Viewfinder | ARRI | `K2.0020916` | ARRI EVF Bracket (CoaXPress) | 75 | 4 roles | `EVF-ARRI-MVF2.jpg` | [Spec](https://www.arri.com/en/camera-systems/cameras/alexa-mini-lf) |
| `EVF-SONY-DVFEL200` | Sony DVF-EL200 Full HD OLED Viewfinder | Sony | `DVF-EL200` | Sony VENICE EVF Clamp | 65 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://pro.sony/en_GB/products/viewfinders/dvf-el200) |
| `EVF-ZAC-GRATICAL` | Zacuto Gratical Eye Micro-OLED EVF | Zacuto | `Z-GEYE` | 15mm Rod / ARRI Rosette | 55 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.zacuto.com/products/gratical-eye) |

### Camera Support & Movement (16 types, 15 SKUs)

**Item Types:** `SUP-HEAD-HEAVY` (Heavy Fluid Head (Mitchell / 150mm)), `SUP-HEAD-MID` (Mid-Size Fluid Head (100mm)), `SUP-HEAD-LIGHT` (Lightweight Fluid Head (75mm)), `SUP-LEGS-CARBON` (Carbon Tripod Legs), `SUP-LEGS-HEAVY` (Heavy Cine Tripod Legs (Std / Baby)), `SUP-HIHAT` (Hi-Hat / Low-Hat), `SUP-SLIDER-DOLLY` (Slider / Dana Dolly Kit), `SUP-GIMBAL` (3-Axis Motorized Gimbal), `SUP-HANDHELD-RIG` (Shoulder Rig / Easyrig), `SUP-CAR-MOUNT` (Vehicle Suction / Hostess Tray Rig), `SUP-STEADICAM` (Steadicam / Body-Mounted Stabilizer), `SUP-STUDIO-DOLLY` (Studio Dolly & Track), `SUP-DOORWAY-DOLLY` (Doorway / Western Dolly), `SUP-JIB-ARM` (Jib / Mini-Jib Arm), `SUP-DRONE-CINE` (Cine Drone Platform), `SUP-REMOTE-HEAD` (Remote Stabilized Head)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Spec Link |
| --- | --- | --- | --- | --- | ---: | ---: | --- | --- |
| `SUP-DANA-DOLLY` | Dana Dolly Universal Speedrail Kit | Dana Dolly | `DD-UNIV-KIT` | Mitchell / 100mm / 75mm | 95 | 4 roles | `SUP-DANA-DOLLY.jpg` | [Spec](https://www.danadolly.com/products/dana-dolly-universal-kit) |
| `SUP-DJI-INSPIRE3` | DJI Inspire 3 8K Cinema Drone Package | DJI | `CP.BX.00000188.01` | DL-Mount (18/24/35/50mm) | 490 | 4 roles | `SUP-DJI-INSPIRE3.png` | [Spec](https://www.dji.com/inspire-3) |
| `SUP-DJI-RONIN2` | DJI Ronin 2 Professional Combo | DJI | `CP.ZM.00000024.02` | Universal Grip / Mitchell | 165 | 4 roles | `SUP-DJI-RONIN2.png` | [Spec](https://www.dji.com/ronin-2) |
| `SUP-EASY-VARIO5` | Easyrig Vario 5 w/ STABIL G3 Arm | Easyrig | `ER-VARIO5-G3` | Quick-Lock Handle Hook | 95 | 2 roles | `SUP-EASY-VARIO5.png` | [Spec](https://easyrig.se/products/vario-5/) |
| `SUP-FRF-MOVIPRO` | Freefly MōVI Pro Handheld Stabilizer | Freefly | `950-00060` | Toad in the Hole / Ring | 145 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://freeflysystems.com/movi-pro) |
| `SUP-FRF-MOVIXL` | Freefly MōVI XL Remote Stabilized Head | Freefly | `950-00083` | Mitchell Quick Release | 320 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://freeflysystems.com/movi-xl) |
| `SUP-FSH-10DOLLY` | J.L. Fisher Model 10 Hydraulic Studio Dolly | J.L. Fisher | `JLF-MODEL10` | Mitchell Base | 380 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.jlfisher.com/dollies/model_10/) |
| `SUP-MSE-DOORWAY` | Matthews Doorway Dolly w/ Track Wheels | Matthews | `MSE-395200` | Mitchell / Pneumatic / Track | 85 | 4 roles | `SUP-MSE-DOORWAY.webp` | [Spec](https://www.msegrip.com/products/doorway-dolly) |
| `SUP-MSE-MINIJIB` | Matthews Intel-A-Jib Compact Camera Arm | Matthews | `MSE-855010` | Mitchell / 100mm Bowl | 150 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.msegrip.com/products/intel-a-jib) |
| `SUP-OCON-1030D` | OConnor Ultimate 1030D Fluid Head | OConnor | `C1232-0001` | 100mm Bowl | 85 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.ocon.com/products/fluid-heads/ultimate-1030d/) |
| `SUP-OCON-2575D` | OConnor Ultimate 2575D Fluid Head | OConnor | `C1234-0001` | Mitchell / 150mm Bowl | 140 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.ocon.com/products/fluid-heads/ultimate-2575d/) |
| `SUP-RB-STD-LEGS` | Ronford-Baker Standard Cine Tripod Legs | Ronford-Baker | `RB-1002` | Mitchell / 150mm | 45 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.ronfordbaker.co.uk/product/standard-tripods/) |
| `SUP-SACH-AKTIV8` | Sachtler aktiv8 75mm Fluid Head | Sachtler | `S2068-0001` | 75mm aktiv Bowl | 42 | 4 roles | `SUP-SACH-AKTIV8.jpg` | [Spec](https://www.sachtler.com/en/product/aktiv8/) |
| `SUP-SACH-FLOWTECH100` | Sachtler flowtech 100 MS Carbon Legs | Sachtler | `5585` | 100mm Bowl | 38 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.sachtler.com/en/product/flowtech100-ms/) |
| `SUP-STDC-M2VOLT` | Steadicam M-2 w/ Volt Stabilization Package | Steadicam | `810-7910-VOLT` | Sled Dovetail / Exovest / G-70x2 | 450 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://tiffen.com/pages/steadicam-m-2) |

### Camera Control & FIZ (5 types, 3 SKUs)

**Item Types:** `FIZ-3CH-SYSTEM` (3-Channel Wireless FIZ System), `FIZ-1CH-FOCUS` (Single-Channel Wireless Follow Focus), `FIZ-MOTOR` (Digital Lens Motor), `FIZ-RANGEFINDER` (Ultrasonic / LiDAR Rangefinder), `FIZ-MANUAL-FF` (Manual Follow Focus)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Spec Link |
| --- | --- | --- | --- | --- | ---: | ---: | --- | --- |
| `FIZ-ARRI-HI5` | ARRI Hi-5 3-Channel Wireless FIZ Kit | ARRI | `KK.0040998` | 15mm / 19mm Rod | 210 | 3 roles | `FIZ-ARRI-HI5.jpg` | [Spec](https://www.arri.com/en/camera-systems/electronic-control-system/hi-5) |
| `FIZ-PRESTON-HU4` | Preston FI+Z HU4 3-Channel Kit | Preston | `4400-KIT` | 15mm / 19mm Rod | 215 | 3 roles | `FIZ-PRESTON-HU4.png` | [Spec](https://www.prestoncinema.com/products) |
| `FIZ-TILTA-NUCLEUSM` | Tilta Nucleus-M Wireless FIZ Kit | Tilta | `WLC-T03` | 15mm / 19mm Rod | 55 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://tilta.com/shop/nucleus-m-wireless-follow-focus/) |

### Matte Boxes & Filtration (5 types, 4 SKUs)

**Item Types:** `FLT-MATTEBOX-CLIP` (Clip-On Matte Box (4x5.65)), `FLT-MATTEBOX-SWING` (Swing-Away Studio Matte Box), `FLT-ND-SET` (4x5.65 IRND / FSND Filter Set), `FLT-DIFFUSION-SET` (4x5.65 Diffusion Filter Set), `FLT-POLA-DIOPTER` (Polarizer / Clear / Diopter Set)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Spec Link |
| --- | --- | --- | --- | --- | ---: | ---: | --- | --- |
| `FLT-ARRI-LMB4X5` | ARRI LMB 4x5 Pro Matte Box Set | ARRI | `KK.0014830` | 114mm / 110mm / 95mm / 80mm | 48 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/camera-systems/pro-camera-accessories/matte-boxes/lmb-4x5) |
| `FLT-BT-MISFITKICK` | Bright Tangerine Misfit Kick 3-Stage | Bright Tangerine | `B1235.0001` | 114mm / 110mm / 95mm / 80mm | 45 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.brighttangerine.com/product/misfit-kick/) |
| `FLT-TIF-BMIST-SET4` | Tiffen 4x5.65 Black Pro-Mist Set (1/8-1) | Tiffen | `4565BPMSET4` | 4x5.65" PV | 48 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://tiffen.com/products/black-pro-mist-filter) |
| `FLT-TIF-IRND-SET6` | Tiffen 4x5.65 Full Spectrum IRND Set (0.3-1.8) | Tiffen | `4565FSNDSET6` | 4x5.65" PV | 55 | 6 roles | `FLT-TIF-IRND-SET6.webp` | [Spec](https://tiffen.com/collections/neutral-density) |

### Camera Media & Power (5 types, 4 SKUs)

**Item Types:** `MED-CODEX-MAG` (Cinema Recording Media / Mag), `MED-READER-DIT` (Media Card Reader / DIT Dock), `PW-CAM-BMOUNT` (24V B-Mount Battery & Charger Kit), `PW-CAM-VMOUNT` (14.4V V-Mount / Gold Mount Kit), `PW-CAM-BLOCK` (Heavy Block Battery / Floor Power)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Spec Link |
| --- | --- | --- | --- | --- | ---: | ---: | --- | --- |
| `MED-CODEX-2TB` | Codex Compact Drive 2TB | Codex | `CX.0001007` | ARRI Compact Drive | 55 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://codex.online/products/capture-drives) |
| `PW-AB-DIONICXT-KIT` | Anton/Bauer Dionic XT 150Wh V-Mount 4-Kit | Anton/Bauer | `8675-0136-KIT4` | V-Lock | 60 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.antonbauer.com/en/product/dionic-xt-150-vm/) |
| `PW-BEB-B290-KIT` | Bebob B290cine 24V B-Mount 4-Battery Kit | Bebob | `B290CINE-KIT4` | B-Mount (24V / 12V dual) | 78 | 2 roles | `PW-BEB-B290-KIT.jpg` | [Spec](https://bebob.de/en/b-mount.html) |
| `PW-COR-HELIXMAX` | Core SWX Helix Max 150Wh Dual-Voltage 4-Kit | Core SWX | `HLX-MAX150V-KIT4` | V-Lock (14V / 28V Dual) | 68 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://coreswx.com/product/helix-max-150/) |

### DIT, Timecode & Comms (5 types, 6 SKUs)

**Item Types:** `DIT-TIMECODE-BOX` (Timecode Sync Generator), `DIT-LUT-BOX` (LUT Box & Color Calibration), `DIT-WIRELESS-COMMS` (Wireless Production Intercom), `DIT-WORKSTATION-UPS` (DIT Workstation & Smart UPS), `DIT-TELEPROMPTER` (Teleprompter System)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Spec Link |
| --- | --- | --- | --- | --- | ---: | ---: | --- | --- |
| `DIT-AJA-COLORBOX` | AJA ColorBox 12G-SDI LUT & Color Processor | AJA | `COLORBOX` | 12G-SDI / HDMI 2.0 / 1/4"-20 | 55 | 3 roles | `DIT-AJA-COLORBOX.png` | [Spec](https://www.aja.com/products/colorbox) |
| `DIT-AMB-NANOLOCKIT` | Ambient NanoLockit Timecode Sync Box | Ambient | `ACN-NL` | 5-pin LEMO / Cold Shoe | 22 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://ambient.de/en/product/nanolockit) |
| `DIT-AUT-EXP17` | Autocue Explorer 17" Teleprompter Package | Autocue | `AUT-EXP-17` | 15mm / 19mm Rod / Tripod Plate | 85 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.autocue.com/products/explorer-teleprompter) |
| `DIT-CLR-FREESPEAK2` | Clear-Com FreeSpeak II 5-Beltpack Wireless Kit | Clear-Com | `FSII-BASE-II` | 19" Rack + IP Transceivers | 240 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.clearcom.com/product/freespeak-ii/) |
| `DIT-HOL-SOLIDCOMC1P` | Hollyland Solidcom C1 Pro 8-Headset Hub Kit | Hollyland | `HL-SC1P-8S` | Full-Duplex 1.9GHz DECT | 95 | 3 roles | `DIT-HOL-SOLIDCOMC1P.png` | [Spec](https://www.hollyland.com/product/solidcom-c1-pro) |
| `DIT-TENT-SYNCE2` | Tentacle Sync SYNC E mkII Dual Set | Tentacle Sync | `TE2-MK2` | Cold Shoe / Velcro / 3.5mm / BNC | 24 | 2 roles | `DIT-TENT-SYNCE2.png` | [Spec](https://tentaclesync.com/sync-e) |

### Drones & Aerial Systems (6 types, 11 SKUs)

**Item Types:** `DRN-HEAVY-LIFT` (Heavy-Lift Cinema Drone), `DRN-CINE-PRO` (Mid-Size Cinema Drone), `DRN-FPV-CINE` (Cinewhoop / FPV Cinema Drone), `DRN-PAYLOAD-GIMBAL` (Aerial Gimbal & Camera Payload), `DRN-BATT-STATION` (Aerial Battery & Field Charging Station), `DRN-GROUND-CTRL` (Dual-Operator Aerial Control & Monitor Kit)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Spec Link |
| --- | --- | --- | --- | --- | ---: | ---: | --- | --- |
| `DRN-AUT-EVOMAX4T` | Autel EVO Max 4T Scout & Thermal Drone | Autel Robotics | `102001362` | Integrated 4-Sensor Gimbal | 185 | 3 roles | `DRN-AUT-EVOMAX4T.png` | [Spec](https://www.autelrobotics.com/productdetail/evo-max-4t/) |
| `DRN-DJI-AVATA2` | DJI Avata 2 Pro-View FPV Cinewhoop Kit | DJI | `CP.FP.00000151.01` | Ducted Prop Guards | 85 | 3 roles | `DRN-DJI-AVATA2.png` | [Spec](https://www.dji.com/avata-2) |
| `DRN-DJI-M350RTK` | DJI Matrice 350 RTK Heavy Enterprise Drone | DJI | `CP.EN.00000478.01` | Dual/Single SkyPort Payload | 295 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://enterprise.dji.com/matrice-350-rtk) |
| `DRN-DJI-MAVIC3PCINE` | DJI Mavic 3 Pro Cine Premium Combo | DJI | `CP.MA.00000656.01` | Integrated Tri-Camera Gimbal | 165 | 3 roles | `DRN-DJI-MAVIC3PCINE.png` | [Spec](https://www.dji.com/mavic-3-pro) |
| `DRN-DJI-RCPLUS` | DJI RC Plus Dual-Operator Controller Kit | DJI | `CP.IN.00000037.01` | Tripod 1/4" / Neck Strap / HDMI | 75 | 3 roles | `DRN-DJI-RCPLUS.png` | [Spec](https://www.dji.com/inspire-3) |
| `DRN-DJI-TB51HUB` | DJI TB51 Intelligent Flight Battery Case (8x) | DJI | `CP.IN.00000043.01` | Rolling Charging Case / AC | 65 | 2 roles | `DRN-DJI-TB51HUB.png` | [Spec](https://www.dji.com/inspire-3) |
| `DRN-DJI-X9AIR` | DJI Zenmuse X9-8K Air Gimbal Camera | DJI | `CP.BX.00000190.01` | Inspire 3 Quick Release / DL-Mount | 240 | 3 roles | `DRN-DJI-X9AIR.png` | [Spec](https://www.dji.com/inspire-3) |
| `DRN-FRF-ALTAX` | Freefly Alta X Heavy-Lift Cinema Drone | Freefly | `910-00142` | Toad in the Hole / Top or Bottom | 650 | 3 roles | `DRN-FRF-ALTAX.jpg` | [Spec](https://freeflysystems.com/alta-x) |
| `DRN-FRF-ASTRO` | Freefly Astro NDAA Commercial Drone | Freefly | `910-00161` | Smart Dovetail / Vibration Mount | 340 | 3 roles | `DRN-FRF-ASTRO.png` | [Spec](https://freeflysystems.com/astro) |
| `DRN-GRM-PIXYLR` | Gremsy Pixy LR Quick-Release Payload Gimbal | Gremsy | `GRM-PIXY-LR` | Hyper Quick Release | 95 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://gremsy.com/pixy-lr) |
| `DRN-IFL-TAURUSX8` | iFlight Taurus X8 Pro Cinelifter Drone | iFlight | `IFL-TAURUS-X8PRO` | Vibration-Isolated Cinema Plate | 320 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://shop.iflight.com/taurus-x8-pro-bnf-pro1919) |

### Video & Monitoring (5 types, 7 SKUs)

**Item Types:** `VD-ONCAM-MON` (On-Camera Monitor (5"-7")), `VD-MONITOR` (Production / Director Monitor), `VD-VILLAGE-MON` (Video Village / Grading Monitor (24"-32")), `VD-WIRELESS-TX` (Wireless Video Transmitter / Receiver), `VD-RECORDER-SWITCH` (Video Assist Recorder / Switcher)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Spec Link |
| --- | --- | --- | --- | --- | ---: | ---: | --- | --- |
| `VD-ATM-SHOGUNULTRA` | Atomos Shogun Ultra 7" HDR Monitor-Recorder | Atomos | `ATOMSHG002` | 1/4"-20 / 3/8" ARRI | 52 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.atomos.com/explore/shogun-ultra/) |
| `VD-FSI-DM241` | Flanders Scientific DM241 24" Reference Monitor | Flanders Scientific | `DM241` | VESA / Yoke / Baby 16mm | 175 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.flandersscientific.com/DM241/) |
| `VD-PK-BM7II` | Portkeys BM7 II DS 7" 2200-nit Monitor | Portkeys | `BM7-II-DS` | 1/4"-20 | 42 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.portkeys.com/bm7-ii-ds/) |
| `VD-SHD-CINE13` | SmallHD Cine 13 4K High-Bright Monitor | SmallHD | `MON-CINE-13` | Baby 16mm / VESA | 100 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://smallhd.com/products/cine-13) |
| `VD-SHD-CINE18` | SmallHD Cine 18 4K High-Bright Monitor | SmallHD | `MON-CINE-18` | Baby 16mm / VESA | 125 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://smallhd.com/products/cine-18) |
| `VD-SHD-CINE7` | SmallHD Cine 7 On-Camera Monitor | SmallHD | `MON-CINE-7` | 1/4"-20 | 55 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://smallhd.com/products/cine-7) |
| `VD-TER-BOLT6-XT1500` | Teradek Bolt 6 XT 1500 Tx/Rx Kit | Teradek | `10-2222` | 1/4"-20 / V-Lock pass-through | 115 | 3 roles | `VD-TER-BOLT6-XT1500.jpg` | [Spec](https://teradek.com/pages/bolt-6) |

### Lighting (23 types, 24 SKUs)

**Item Types:** `LT-COB-SM` (Small COB), `LT-COB-MD` (Medium COB), `LT-COB-LG` (Large COB), `LT-COB-XL` (Extra-Large COB (2000W+)), `LT-FLEX-30X30` (Flex Panel 30x30), `LT-FLEX-30X60` (Flex Panel 30x60), `LT-FLEX-60X60` (Flex Panel 60x60), `LT-FLEX-120X60` (Flex Panel 120x60 (4x2)), `LT-PANEL-1X1` (LED Panel 1x1), `LT-PANEL-2X1` (Soft LED Panel 2x1), `LT-PANEL-4X1` (Extended LED Panel 4x1), `LT-TUBE-SHORT` (LED Tube Short), `LT-TUBE-LONG` (LED Tube Long), `LT-TUBE-XL` (LED Tube Extra-Long), `LT-FRESNEL-HMI` (HMI Fresnel / PAR), `LT-FRESNEL-LED` (LED Fresnel), `LT-TUNGSTEN-FRESNEL` (Tungsten Fresnel / Open Face), `LT-MOVING-WASH` (Moving Head Wash), `LT-MOVING-SPOT` (Moving Head Spot / Profile), `LT-PRACTICAL-BULB` (Wireless Practical Bulb), `LT-ELLIPSOIDAL` (LED Ellipsoidal / Leko), `LT-SPACE-LIGHT` (LED Space Light), `LT-TUBE-KIT8` (Multi-Tube Battery Kit (8x))

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Spec Link |
| --- | --- | --- | --- | --- | ---: | ---: | --- | --- |
| `LT-APU-100D` | Aputure Amaran 100d S Small COB | Aputure | `APA0230A10` | Bowens | 25 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.aputure.com/products/amaran-100d-s/) |
| `LT-APU-F21C` | Aputure Amaran F21c RGBWW Flex Mat (30x60) | Aputure | `APA0216A10` | Baby 16mm X-Frame / Velcro | 42 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.aputure.com/products/amaran-f21c/) |
| `LT-APU-F22C` | Aputure Amaran F22c RGBWW Flex Mat (60x60) | Aputure | `APA0218A10` | Baby 16mm X-Frame / Velcro | 65 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.aputure.com/products/amaran-f22c/) |
| `LT-APU-LS1200DPRO` | Aputure LS 1200d Pro Daylight COB | Aputure | `APU-LS1200DPRO` | Bowens / Junior 28mm | 145 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.aputure.com/products/ls-1200d-pro/) |
| `LT-APU-LS300X` | Aputure LS 300x Bi-Color COB | Aputure | `APU-LS300X` | Bowens | 48 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.aputure.com/products/ls-300x/) |
| `LT-APU-LS600DPRO` | Aputure LS 600d Pro Daylight COB | Aputure | `APU-LS600DPRO` | Bowens / Junior 28mm | 95 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.aputure.com/products/ls-600d-pro/) |
| `LT-APU-STORM1200X` | Aputure STORM 1200x Bi-Color BLAIR COB | Aputure | `APU-STORM1200X` | ProLock Bowens / Junior 28mm | 155 | 3 roles | `LT-APU-STORM1200X.webp` | [Spec](https://www.aputure.com/products/storm-1200x/) |
| `LT-APU-XT26` | Aputure Electro Storm XT26 (2600W) | Aputure | `APU-XT26` | Electronic A-Mount / Junior 28mm | 250 | 3 roles | `LT-APU-XT26.webp` | [Spec](https://www.aputure.com/products/electro-storm-xt26/) |
| `LT-ARRI-M18` | ARRI M18 HMI Lamphead w/ EB MAX 1.8 Ballast | ARRI | `L0.0014843` | Junior 28mm Spigot | 165 | 4 roles | `LT-ARRI-M18.jpg` | [Spec](https://www.arri.com/en/lighting/daylight/m-series/m18) |
| `LT-ARRI-ORBITER` | ARRI Orbiter LED Fixture | ARRI | `L0.0033560` | Junior 28mm / QLM Optics | 115 | 3 roles | `LT-ARRI-ORBITER.jpg` | [Spec](https://www.arri.com/en/lighting/led/orbiter) |
| `LT-ARRI-S60C` | ARRI SkyPanel S60-C 2x1 Soft LED | ARRI | `L0.0007067` | Junior 28mm Spigot | 120 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/lighting/led/skypanel/s60-c) |
| `LT-ARRI-SKYPANELX21` | ARRI SkyPanel X21 IP66 Modular LED | ARRI | `L0.0046250` | Junior 28mm / Quicklock | 165 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/lighting/led/skypanel-x) |
| `LT-AST-HELIOS-FP2` | Astera Helios Tube FP2 (Short 0.5m) | Astera | `FP2` | 3/8" / Tube Holder | 28 | 3 roles | `LT-AST-HELIOS-FP2.webp` | [Spec](https://astera-led.com/helios/) |
| `LT-AST-HYPERION-FP3` | Astera Hyperion Tube FP3 (Extra-Long 2m) | Astera | `FP3` | 3/8" / Dual Holders | 58 | 3 roles | `LT-AST-HYPERION-FP3.webp` | [Spec](https://astera-led.com/hyperion/) |
| `LT-AST-TITAN-FP1` | Astera Titan Tube FP1 (Long 1m) | Astera | `FP1` | 3/8" / Tube Holder | 35 | 3 roles | `LT-AST-TITAN-FP1.webp` | [Spec](https://astera-led.com/titan/) |
| `LT-AST-TITAN-KIT8` | Astera Titan Tube FP1 8-Tube Charging Kit | Astera | `FP1-SET` | Charging Flightcase (8x FP1) | 210 | 3 roles | `LT-AST-TITAN-KIT8.webp` | [Spec](https://astera-led.com/titan/) |
| `LT-CRS-VORTEX8` | Creamsource Vortex8 IP65 2x1 Soft LED | Creamsource | `K-CSV8-001` | Junior 28mm Spigot | 135 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://creamsource.com/product/vortex8/) |
| `LT-ETC-S4LED3` | ETC Source Four LED Series 3 Lustr X8 | ETC | `S4LED3-LUSTRX8` | C-Clamp / Junior 28mm | 52 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.etcconnect.com/Products/Lighting-Fixtures/Source-Four-LED-Series-3/) |
| `LT-KINO-FREESTYLE31` | Kino Flo FreeStyle 31 LED DMX Kit | Kino Flo | `SYS-F31-120` | Baby 16mm Center Mount | 75 | 3 roles | `LT-KINO-FREESTYLE31.jpg` | [Spec](https://kinoflo.com/freestyle-31/) |
| `LT-LP-GEMINI2X1HARD` | Litepanels Gemini 2x1 Hard RGBWW LED | Litepanels | `945-2301` | Junior 28mm Spigot | 115 | 3 roles | `LT-LP-GEMINI2X1HARD.jpg` | [Spec](https://www.litepanels.com/en/products/gemini-2x1-hard/) |
| `LT-LTG-LM2L` | LiteGear LiteMat Spectrum 2L | LiteGear | `LM-SPEC-2L` | Baby 16mm / Snapbag | 58 | 4 roles | `LT-LTG-LM2L.jpg` | [Spec](https://www.litegear.com/product/litemat-spectrum/) |
| `LT-MART-MACAURAPXL` | Martin MAC Aura PXL Wash Fixture | Martin | `90231500` | Omega Clamp / Truss | 48 | 3 roles | `LT-MART-MACAURAPXL.webp` | [Spec](https://www.martin.com/en/products/mac-aura-pxl) |
| `LT-NAN-FORZA500B2` | Nanlite Forza 500B II Bi-Color COB | Nanlite | `FORZA500BII` | Bowens | 110 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.nanlite.com/product/forza-500b-ii) |
| `LT-ROBE-SPIIDER` | Robe Spiider LED WashBeam | Robe | `10010530` | Omega Clamp / Truss | 52 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.robe.cz/spiider) |

### Lighting Control & Modifiers (5 types, 2 SKUs)

**Item Types:** `LC-CONSOLE` (Lighting Console), `LC-WIRELESS-DMX` (Wireless DMX / CRMX Transceiver), `LC-MOD-SOFTBOX` (Softbox / Lantern / Snapbag), `LC-MOD-LANTERN` (Lantern / China Ball / Space Light), `LC-MOD-SPOTLIGHT` (Projection / Fresnel Lens Attachment)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Spec Link |
| --- | --- | --- | --- | --- | ---: | ---: | --- | --- |
| `LC-LUM-STARDUST` | LumenRadio Stardust 8-Universe CRMX | LumenRadio | `800-8108` | Baby 16mm / Truss Clamp | 45 | 3 roles | `LC-LUM-STARDUST.jpg` | [Spec](https://lumenradio.com/products/stardust/) |
| `LC-MA-GMA3-LIGHT` | MA Lighting grandMA3 Light Console | MA Lighting | `4010506` | Touring Flightcase | 450 | 3 roles | `LC-MA-GMA3-LIGHT.png` | [Spec](https://www.malighting.com/product/grandma3-light-4010506/) |

### Grip & Support (18 types, 14 SKUs)

**Item Types:** `GR-STD-LW` (Lightweight Light Stand), `GR-STD-STEEL` (Steel Light Stand), `GR-STD-COMBO` (Combo Stand), `GR-STD-LOWBOY` (Low Boy Combo Stand), `GR-STD-ROLLER` (Heavy Roller Stand), `GR-STD-CSTAND` (C-Stand & Grip Arm), `GR-STD-CRANK` (Crank Wind-Up Stand), `GR-STD-LONGJOHN` (Long-John / High-Reach Crank), `GR-AUTOPOLE` (Autopole / Tension Pole), `GR-SPEEDRAIL` (Speedrail Pipe & Wall Spreader Kit), `GR-CLAMP-SUPER` (Super / Mafer / Cardellini Clamp), `GR-CLAMP-TRUSS` (Trigger Clamp & Safety Bond), `GR-BOOM` (Boom / Menace Arm), `GR-SANDBAG` (Sandbag / Shotbag), `GR-APPLEBOX` (Apple Box Family Set), `GR-FRAME-TEXTILE` (Overhead / Butterfly Frame & Rag), `GR-FLAG-KIT` (Flag / Floppy / Cutter Set), `GR-CART-MAGLINER` (Production / Magliner / DIT Cart)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Spec Link |
| --- | --- | --- | --- | --- | ---: | ---: | --- | --- |
| `GR-AVG-A1035CS` | Avenger A1035CS Steel Combo Stand (3.5m) | Avenger | `A1035CS` | Junior 28mm + Baby 16mm | 15 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.manfrotto.com/global/avenger-combo-steel-stand-35-a1035cs/) |
| `GR-AVG-A2030D` | Avenger A2030DKIT 40" C-Stand Kit | Avenger | `A2030DKIT` | Baby 16mm + D200 Grip Head | 10 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.manfrotto.com/global/avenger-c-stand-kit-30-with-detachable-base-a2030dkit/) |
| `GR-AVG-B7038-LJ` | Avenger B7038 Long John Silver Junior Stand | Avenger | `B7038` | Junior 28mm Receiver | 60 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.manfrotto.com/global/avenger/) |
| `GR-INOV-ECHO36` | Inovativ Echo 36 Camera / DIT Cart | Inovativ | `501-636` | Rolling Cart (10" pneumatic) | 70 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.inovativ.com/products/echo-36) |
| `GR-KPO-SW10B` | Kupo SW-10B 10kg Saddle Sandbag | Kupo | `SW-10B` | Saddlebag | 3 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://kupogrip.com/products/sandbag/) |
| `GR-MAN-007BSU` | Manfrotto 007BSU Cine Steel Stand | Manfrotto | `007BSU` | Baby 16mm Stud (5/8") | 9 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.manfrotto.com/global/black-chrome-plated-3-section-steel-stand-007bsu/) |
| `GR-MAN-032B` | Manfrotto 032B Autopole (2.1m-3.7m) | Manfrotto | `032B` | Friction Tension Pole | 8 | Atomic | `GR-MAN-032B.jpg` | [Spec](https://www.manfrotto.com/global/autopole-black-extends-from-210cm-to-370cm-032b/) |
| `GR-MAN-035` | Manfrotto 035 Super Clamp w/ 036 Stud | Manfrotto | `035RL` | 16mm Hex Receiver + Stud | 4 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.manfrotto.com/global/035-super-clamp-without-stud-includes-035wdg-wedge-035/) |
| `GR-MAN-087NW` | Manfrotto 087NW Crank Wind-Up Stand | Manfrotto | `087NW` | Junior 28mm + Baby 16mm | 28 | Atomic | `GR-MAN-087NW.jpg` | [Spec](https://www.manfrotto.com/global/steel-wind-up-stand-w-safety-release-cable-087nw/) |
| `GR-MAN-1004BAC` | Manfrotto 1004BAC Master Stand (LW) | Manfrotto | `1004BAC` | Baby 16mm Stud (5/8") | 6 | Atomic | `GR-MAN-1004BAC.jpg` | [Spec](https://www.manfrotto.com/global/photo-master-stand-air-cushioned-1004bac/) |
| `GR-MSE-8X8-FRAME` | Matthews 8x8 Overhead Frame & Rag Kit | Matthews | `MSE-8X8-KIT` | Junior 28mm Ears | 48 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.msegrip.com/collections/overhead-frames-and-rags) |
| `GR-MSE-APBX-FAM` | Matthews Apple Box Family Set (4-Piece) | Matthews | `MSE-389000` | Wood Box Set | 12 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.msegrip.com/products/apple-boxes) |
| `GRP-AVN-A5036CS` | Avenger A5036CS Heavy Roller Stand | Avenger | `A5036CS` | Junior 28mm + Braking Casters | 20 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.manfrotto.com/global/avenger-36-roller-stand-with-folding-base-a5036cs/) |
| `GRP-MAN-420B` | Manfrotto 420B Combi Boom Stand | Manfrotto | `420B` | Baby 16mm Stud | 12 | 3 roles | `GRP-MAN-420B.jpg` | [Spec](https://www.manfrotto.com/global/combi-boom-stand-black-aluminium-with-sandbag-420b/) |

### Power & Distribution (5 types, 0 SKUs)

**Item Types:** `PW-DIMMER` (Dimmer / Switch Rack), `PW-DISTRO` (Power Distro Box), `PW-SOCA` (Socapex Multicore Cable), `PW-BATTERY-V` (V-Mount / Block Battery), `PW-GEN-STATION` (Silent Power Station / Inverter)

_No standalone SKUs in this category yet._

### Audio (7 types, 6 SKUs)

**Item Types:** `AU-MIXER` (Digital Audio Mixer), `AU-RECORDER` (Field Sound Recorder / Timecode Mixer), `AU-BOOM-MIC` (Boom Shotgun Microphone Kit), `AU-WIRELESS-MIC` (Wireless Microphone Kit), `AU-SPEAKER` (Active PA Speaker), `AU-LAV-KIT` (Lavalier Microphone Kit), `AU-RF-BAG` (Wireless Receiver Slot / Bag)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Spec Link |
| --- | --- | --- | --- | --- | ---: | ---: | --- | --- |
| `AU-DPA-4060KIT` | DPA 4060 CORE Subminiature Lavalier Kit | DPA | `4060-OC-C-B00` | MicroDot (TA5/LEMO adapters) | 24 | 3 roles | `AU-DPA-4060KIT.jpg` | [Spec](https://www.dpamicrophones.com/lavalier/4060-series-miniature-omnidirectional-microphone) |
| `AU-LEC-DSQD` | Lectrosonics DSQD 4-Channel Digital Receiver | Lectrosonics | `DSQD` | Superslot / Sound Bag | 115 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.lectrosonics.com/dsqd-digital-slot-receiver.html) |
| `AU-SD-833` | Sound Devices 833 Mixer-Recorder | Sound Devices | `SD-833` | Sound Bag (TA3/XLR) | 125 | 2 roles | `AU-SD-833.png` | [Spec](https://www.sounddevices.com/product/833/) |
| `AU-SD-888` | Sound Devices 888 Portable Mixer-Recorder | Sound Devices | `SD-888` | Sound Bag / Cart (Dante) | 165 | 2 roles | `AU-SD-888.png` | [Spec](https://www.sounddevices.com/product/888/) |
| `AU-SEN-MKH416` | Sennheiser MKH 416 Boom Shotgun Kit | Sennheiser | `001511` | XLR / Blimp / Pole | 38 | 3 roles | `AU-SEN-MKH416.png` | [Spec](https://www.sennheiser.com/en-us/catalog/products/microphones/mkh-416-p48u3/mkh-416-p48u3-001511) |
| `AU-SHU-AD4D` | Shure Axient Digital AD4D Dual Receiver Kit | Shure | `AD4D` | 19" Rack (1U) | 65 | 3 roles | `AU-SHU-AD4D.webp` | [Spec](https://www.shure.com/en-US/products/wireless-systems/axient_digital/ad4d) |

### Atmospherics & FX (2 types, 1 SKUs)

**Item Types:** `FX-HAZER` (Touring Hazer), `FX-HAZE-PRO` (Oil-Based / Atmospheric Haze Machine)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Spec Link |
| --- | --- | --- | --- | --- | ---: | ---: | --- | --- |
| `FX-MDG-ATME` | MDG ATMe Atmospheric Haze Generator | MDG | `MDG-ATME` | Floor / Touring Flightcase | 135 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.mdgfog.com/products/atme) |

### Catering & Craft Services (9 types, 16 SKUs)

**Item Types:** `CAT-ESPRESSO-PRO` (Commercial Espresso & Coffee Machine), `CAT-COFFEE-URN` (Insulated Coffee Urn & Beverage Dispenser), `CAT-CHAFING-HOT` (Chafing Dish & Insulated Hot Food Carrier), `CAT-COOLER-ICE` (Expedition Cooler & Portable Fridge/Freezer), `CAT-COOK-INDUCTION` (Portable Induction Burner & Griddle Station), `CAT-PREP-CART` (Mobile Catering Prep & Service Cart), `CAT-POPUP-CANOPY` (Catering & Craft Services Canopy Tent), `CAT-WATER-HYDRATION` (Insulated Hydration & Water Refill Station), `CAT-GENERATOR-QUIET` (Whisper Catering / Set Power Generator)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Spec Link |
| --- | --- | --- | --- | --- | ---: | ---: | --- | --- |
| `CAT-BUNN-AXIOM` | Bunn AXIOM Commercial Batch Coffee Brewer | Bunn | `38700.0001` | Tabletop / Airpot or Carafe | 65 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://commercial.bunn.com/38700.0001) |
| `CAT-CCF-PRO90X` | Camp Chef Pro 90X 3-Burner Field Stove | Camp Chef | `TB90LW` | Freestanding Folding Legs (LPG) | 38 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.campchef.com/pro-90x-three-burner-stove/CC-TB90LW.html) |
| `CAT-CMB-CAMTAINER5` | Cambro 500LCD 5-Gallon Insulated Camtainer | Cambro | `500LCD110` | Tabletop / Drip-Proof Spigot | 18 | Atomic | `CAT-CMB-CAMTAINER5.webp` | [Spec](https://www.cambro.com/Products/insulated-food-transport/beverage-carriers/camtainers/) |
| `CAT-CMB-PREPCART` | Cambro BC340KD Heavy-Duty Service Cart | Cambro | `BC340KD110` | 3-Shelf Rolling Cart (5" Casters) | 35 | Atomic | `CAT-CMB-PREPCART.webp` | [Spec](https://www.cambro.com/Products/shelving-and-carts/utility-carts/) |
| `CAT-CMB-UPC400` | Cambro UPC400 Ultra Pan Hot Food Carrier | Cambro | `UPC400110` | GN 1/1 (Holds 6 Full Pans) | 32 | Atomic | `CAT-CMB-UPC400.webp` | [Spec](https://www.cambro.com/Products/insulated-food-transport/front-loading-food-pan-carriers/ultra-pan-carriers-s-series/) |
| `CAT-DOM-CFX375DZ` | Dometic CFX3 75DZ Dual-Zone Fridge/Freezer | Dometic | `9600025329` | Truck / Craft Tent (12V/24V/AC) | 48 | 4 roles | `CAT-DOM-CFX375DZ.png` | [Spec](https://www.dometic.com/en-us/outdoor/coolers/electric-coolers/dometic-cfx3-75dz-220588) |
| `CAT-ECF-DELTAPROU` | EcoFlow DELTA Pro Ultra 6kWh Battery Station | EcoFlow | `EFDPU-6KWH` | Rolling Modular Trolley | 135 | 3 roles | `CAT-ECF-DELTAPROU.png` | [Spec](https://www.ecoflow.com/us/delta-pro-ultra) |
| `CAT-EZUP-END10X10` | E-Z UP Endeavor 10x10 Commercial Canopy | E-Z UP | `EC1010BK` | Freestanding + Sandbag Weights | 48 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.ezup.com/endeavor.html) |
| `CAT-EZUP-END10X20` | E-Z UP Endeavor 10x20 Catering Canopy | E-Z UP | `EC1020BK` | Freestanding + Sandbag Weights | 85 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.ezup.com/endeavor-10x20.html) |
| `CAT-HND-EU2200I` | Honda EU2200i Quiet Inverter Generator | Honda Power | `EU2200ITAN` | Portable Carry Handle | 75 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://powerequipment.honda.com/generators/models/eu2200i) |
| `CAT-HND-EU7000IS` | Honda EU7000is 7kW Super-Quiet Generator | Honda Power | `EU7000ISNAN` | Wheeled Folding Handles | 165 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://powerequipment.honda.com/generators/models/eu7000is) |
| `CAT-LMZ-LINEAMINI` | La Marzocco Linea Mini R Espresso Station | La Marzocco | `LM-LINEAMINI-R` | Tabletop (Plumbed or Tank) | 145 | 3 roles | `CAT-LMZ-LINEAMINI.png` | [Spec](https://www.lamarzoccousa.com/product/linea-mini/) |
| `CAT-VOL-CHAFER4` | Vollrath Full-Size Stainless Chafer 4-Pack | Vollrath | `46121-4PK` | Tabletop / Fuel or Electric | 42 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.vollrathfoodservice.com/products/buffet-and-serving/chafers) |
| `CAT-VOL-MIRAGEPRO` | Vollrath Mirage Pro 1800W Induction Range | Vollrath | `59500P` | Tabletop Stainless / Ceramic | 32 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.vollrathfoodservice.com/products/countertop-equipment/induction-ranges/mirage-pro-countertop-induction-ranges) |
| `CAT-YETI-SILO6G` | YETI Silo 6G Insulated Water Cooler | YETI | `YS6GW` | Tabletop / High-Flow Spigot | 20 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.yeti.com/coolers/hard-coolers/silo-6g.html) |
| `CAT-YETI-TUNDRA110` | YETI Tundra 110 Expedition Cooler | YETI | `YT110W` | Floor / Tie-Down Slots | 24 | Atomic | `CAT-YETI-TUNDRA110.webp` | [Spec](https://www.yeti.com/coolers/hard-coolers/tundra/10110020000.html) |

### Location & Production Support (5 types, 7 SKUs)

**Item Types:** `LOC-WALKIE-KIT` (Production Walkie-Talkie Radio Kit), `LOC-STARLINK-NET` (Mobile Satellite & 5G Production Internet), `LOC-WARDROBE-HMU` (Wardrobe Steamer & HMU Support), `LOC-TABLES-CHAIRS` (Production Folding Tables & Director's Chairs), `LOC-CABLE-RAMPS` (Heavy-Duty Cable Protection Ramp Kit)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Spec Link |
| --- | --- | --- | --- | --- | ---: | ---: | --- | --- |
| `LOC-FLM-DIRCHAIR6` | Filmcraft Tall Director's Chair 6-Pack | Filmcraft | `FC-TALL-6PK` | Folding Beechwood Frame | 54 | 1 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://filmcraftla.com/collections/directors-chairs) |
| `LOC-JIF-J4000` | Jiffy Steamer J-4000 Commercial Wardrobe Steamer | Jiffy Steamer | `J-4000` | Rolling Die-Cast Base | 28 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://jiffysteamer.com/product/j-4000-garment-steamer/) |
| `LOC-LFT-TABLE6PACK` | Lifetime 6ft Commercial Folding Table 6-Pack | Lifetime | `80160-6PK` | Rolling Cart / Stackable | 42 | 1 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.lifetime.com/lifetime-80160-6-foot-commercial-folding-table) |
| `LOC-MOT-CP200D12` | Motorola CP200d 12-Radio Production Kit | Motorola Solutions | `AAH01QDC9JC2AN-12` | 12-Bay Flightcase Charger | 95 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.motorolasolutions.com/en_us/products/two-way-radios/commercial-business-radios/on-site-business-radios/cp200d.html) |
| `LOC-PEP-BR1PRO5G` | Peplink MAX BR1 Pro 5G Production Router | Peplink | `MAX-BR1-PRO-5GN-T-PRM` | Rugged Case / 2.5GbE | 65 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.peplink.com/products/max-single-cellular-br1-pro-5g/) |
| `LOC-SLK-FLATHP` | Starlink Flat High Performance Roam Kit | Starlink | `02535001` | Flightcase / Tripod / Roof | 95 | 3 roles | `LOC-SLK-FLATHP.webp` | [Spec](https://www.starlink.com/business) |
| `LOC-YJK-RAMP5CH` | Yellow Jacket 5-Channel Cable Ramp 4-Pack | Yellow Jacket | `YJ5-125-4PK` | Dog-Bone Interlocking | 38 | 1 roles | `LOC-YJK-RAMP5CH.jpg` | [Spec](https://www.checkers-safety.com/yellow-jacket-heavy-duty-5-channel-cable-protector) |

### Consumables (1 types, 0 SKUs)

**Item Types:** `CS-GAFF` (Gaffer Tape / Expendables)

_No standalone SKUs in this category yet._
