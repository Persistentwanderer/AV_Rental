# AV Rental Gear Catalog Reference

- **Departments:** 20
- **Item Types:** 174
- **Manufacturer Brands:** 130
- **Catalog SKUs:** 569
- **Composite Sub-Assembly SKUs:** 322
- **Atomised combination / kit SKUs:** 20
- **Verified Manufacturer Photos:** 132

Combination SKUs now carry Rentman-style `set_contents` rows (component catalogue item + qty). Every SKU also carries `spare_parts` with manufacturer part numbers where verified, otherwise `part_number_unverified`. See [catalogue-data-model.md](./catalogue-data-model.md).

> Only genuine manufacturer raster photos (`.jpg`, `.png`, `.webp`) are included. Missing photos are tracked in [missing-product-photos-todo.md](./missing-product-photos-todo.md).

## Camera Bodies (24 SKUs)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Link |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `CAM-ARRI-ALEXA265` | ARRI ALEXA 265 65mm Cinema Camera | ARRI | `K1.0052000` | XPL (65mm) | 1150 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/camera-systems/cameras/alexa-265) |
| `CAM-ARRI-ALEXA35` | ARRI ALEXA 35 Production Body | ARRI | `K1.0040000` | LPL (PL via adapter) | 650 | 4 roles | Verified | [Spec](https://www.arri.com/en/camera-systems/cameras/alexa-35) |
| `CAM-ARRI-AMIRA` | ARRI AMIRA Live / Documentary Camera Body | ARRI | `K1.71700.0` | PL / B4 | 380 | 3 roles | Verified | [Spec](https://www.arri.com/en/camera-systems/cameras/amira-live) |
| `CAM-ARRI-MINILF` | ARRI ALEXA Mini LF Camera Body | ARRI | `K1.0024074` | LPL (PL via adapter) | 720 | 4 roles | Verified | [Spec](https://www.arri.com/en/camera-systems/cameras/alexa-mini-lf) |
| `CAM-BMD-PYXIS6K` | Blackmagic PYXIS 6K (L-Mount / PL) | Blackmagic Design | `CINEURSAMWPYX6KLF` | L-Mount / EF / PL | 125 | 3 roles | Verified | [Spec](https://www.blackmagicdesign.com/products/blackmagicpyxis) |
| `CAM-BMD-URSABG2` | Blackmagic URSA Broadcast G2 Camera | Blackmagic Design | `CINEURSAMWC6K` | B4 / EF / PL | 145 | Atomic | Verified | [Spec](https://www.blackmagicdesign.com/products/blackmagicursabroadcast) |
| `CAM-BMD-URSACINE12K` | Blackmagic URSA Cine 12K LF Body | Blackmagic Design | `CINEURSAMWC12KLF` | PL / LPL / EF interchangeable | 390 | 3 roles | Verified | [Spec](https://www.blackmagicdesign.com/products/blackmagicursacine) |
| `CAM-CAN-C400` | Canon EOS C400 6K Full-Frame | Canon | `6576C002` | RF (PL adapter included option) | 185 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.canon.co.uk/video-cameras/eos-c400/) |
| `CAM-CAN-C80` | Canon EOS C80 6K Full-Frame RF Cinema Camera | Canon | `6885C002` | RF-Mount | 145 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.canon.co.uk/video-cameras/eos-c80/) |
| `CAM-CAN-R5C` | Canon EOS R5 C Hybrid Full-Frame Cinema B-Cam | Canon | `5077C002` | RF-Mount | 95 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.canon.co.uk/cameras/eos-r5-c/) |
| `CAM-DJI-RONIN4D8K` | DJI Ronin 4D-8K 4-Axis Cinema System | DJI | `CP.RN.00000334.01` | DL / E / M / PL | 295 | 4 roles | Verified | [Spec](https://www.dji.com/ronin-4d) |
| `CAM-KIN-MAVOEDGE8K` | Kinefinity MAVO Edge 8K Full-Frame Cinema Camera | Kinefinity | `KIN-EDGE-8K` | KineMount (PL/LPL/EF) | 320 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.kinefinity.com/mavo-edge-8k/) |
| `CAM-KIN-MAVOMK2LF` | Kinefinity MAVO mark2 LF 6K Cinema Body | Kinefinity | `KIN-M2-LF` | KineMount (PL/LPL/EF) | 240 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.kinefinity.com/mavo-mark2-lf/) |
| `CAM-PAN-AWUE160` | Panasonic AW-UE160 4K 1in MOS PTZ Broadcast Camera | Panasonic | `AW-UE160KPJ` | 12G-SDI / SMPTE ST2110 | 165 | 2 roles | Verified | [Spec](https://pro-av.panasonic.net/en/products/aw-ue160/) |
| `CAM-PAN-BS1H` | Panasonic LUMIX BS1H Full-Frame Box Camera | Panasonic | `DC-BS1H` | L-Mount | 85 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://pro-av.panasonic.net/en/products/dc-bs1h/) |
| `CAM-RED-KOMODOX` | RED KOMODO-X 6K Cinema Camera | RED | `710-0386` | Locking RF (PL adapter ready) | 210 | 3 roles | Verified | [Spec](https://www.red.com/komodo-x) |
| `CAM-RED-VRAPTOR-X` | RED V-RAPTOR [X] 8K VV | RED | `710-0393` | Locking RF (PL adapter ready) | 520 | 3 roles | Verified | [Spec](https://www.red.com/v-raptor-x) |
| `CAM-RED-VRAPTORXL` | RED V-RAPTOR XL [X] 8K VV Production Camera | RED | `710-0396` | PL / Locking RF | 820 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.red.com/v-raptor-xl-x) |
| `CAM-SONY-BURANO` | Sony BURANO 8.6K Full-Frame Cinema Camera | Sony | `MPC-2610` | PL / Lever-Lock E-Mount | 380 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://pro.sony/en_GB/products/digital-cinema-cameras/burano) |
| `CAM-SONY-FR7` | Sony FR7 Full-Frame Cinema Line PTZ Camera | Sony | `ILME-FR7` | E-Mount / PTZ | 290 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://pro.sony/en_GB/products/ptz-network-cameras/ilme-fr7) |
| `CAM-SONY-FX3` | Sony FX3 Full-Frame Cinema Camera | Sony | `ILME-FX3` | E-Mount | 95 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://pro.sony/en_GB/products/handheld-camcorders/ilme-fx3) |
| `CAM-SONY-FX6` | Sony FX6 Full-Frame Cinema Camera | Sony | `ILME-FX6V` | E-Mount | 155 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://pro.sony/en_GB/products/handheld-camcorders/ilme-fx6) |
| `CAM-SONY-FX9` | Sony PXW-FX9 6K Full-Frame Camera | Sony | `PXW-FX9V` | Lever-Lock E-Mount | 195 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://pro.sony/en_GB/products/handheld-camcorders/pxw-fx9) |
| `CAM-SONY-VENICE2-8K` | Sony VENICE 2 8K Full-Frame Camera | Sony | `MPC-3628` | PL / Lever-Lock E-Mount | 680 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://pro.sony/en_GB/products/digital-cinema-cameras/venice2) |

## Cinema Lenses (37 SKUs)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Link |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `LNS-ANG-EZ1-3090` | Angénieux EZ-1 30-90mm T2.0 / 45-135mm T3.0 | Angénieux | `EZ-1-PL-FF` | PL / EF (S35 & FF rear groups) | 195 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.angenieux.com/lenses/ez-series/) |
| `LNS-ANG-OPT56152` | Angénieux Optimo 56-152mm T4.0 A2S 2x Anamorphic | Angénieux | `OPT-56-152-A2S` | PL | 380 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.angenieux.com/lenses/optimo-anamorphic/) |
| `LNS-ANG-OPTU12X` | Angenieux Optimo Ultra 12X Zoom (24-290mm) | Angénieux | `ANG-U12X-FF` | PL / LPL | 590 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.angenieux.com/lenses/optimo-ultra-12x/) |
| `LNS-ARRI-LPL-PL` | ARRI PL-to-LPL Lens Mount Adapter | ARRI | `K2.0016936` | LPL body to PL lens | 28 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/camera-systems/cine-lenses/lpl-mount) |
| `LNS-ARRI-MA-SET5` | ARRI Master Anamorphic 5-Lens Set (35-100mm) | ARRI | `KK.0005920` | PL | 1180 | 5 roles | Verified | [Spec](https://www.arri.com/en/camera-systems/cine-lenses/master-anamorphic-lenses) |
| `LNS-ARRI-SIGP-SET6` | ARRI Signature Prime 6-Lens Set (18-125mm) | ARRI | `KK.0020165` | LPL (LDS-2) | 950 | 7 roles | Verified | [Spec](https://www.arri.com/en/camera-systems/cine-lenses/signature-lenses) |
| `LNS-ARRI-SIGZ-45135` | ARRI Signature Zoom 45-135mm T2.8 LPL | ARRI | `KK.0040320` | LPL | 380 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/camera-systems/cine-lenses/signature-lenses) |
| `LNS-ARRI-SIGZ-65300` | ARRI Signature Zoom 65-300mm T2.8 LPL | ARRI | `KK.0040321` | LPL | 450 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/camera-systems/cine-lenses/signature-lenses) |
| `LNS-ATLAS-MERC-SET3` | Atlas Mercury 1.5x Full-Frame Anamorphic 3-Lens Set | Atlas Lens Co. | `ATLAS-MERC-A` | PL Mount (EF avail) | 420 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://atlaslensco.com/mercury/) |
| `LNS-ATLAS-ORION-SET3` | Atlas Orion 2x Anamorphic 3-Lens Set (40/65/100mm) | Atlas Lens Co. | `ALC-ORION-A3` | PL / EF | 420 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://atlaslensco.com/orion/) |
| `LNS-ATLAS-ORION-WT` | Atlas Orion 21mm & 100mm Wide/Tele Expansion Set | Atlas Lens Co. | `ATLAS-ORI-WT` | PL Mount | 310 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://atlaslensco.com/orion-series/) |
| `LNS-CAN-SUMIRE-SET5` | Canon CN-E Sumire Prime 5-Lens Set (PL) | Canon | `CAN-SUMIRE-5` | PL | 520 | 5 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.canon.co.uk/lenses/cinema-lenses/sumire-primes/) |
| `LNS-COOKE-ANA-SET5` | Cooke Anamorphic/i SF 2x 5-Lens Set | Cooke | `CANA-SF-SET5` | PL (/i Technology) | 920 | 6 roles | Verified | [Spec](https://cookeoptics.com/lens/anamorphic-i-full-frame-plus/) |
| `LNS-COOKE-PANCHRO-SET6` | Cooke Panchro/i Classic 6-Lens Set | Cooke | `CK-PANCHRO-6` | PL | 680 | 6 roles | Verified | [Spec](https://cookeoptics.com/lens/panchro-i-classic/) |
| `LNS-COOKE-S4I-SET6` | Cooke S4/i Classic 6-Lens Set (18-100mm) | Cooke | `CS4I-SET6` | PL (/i Technology) | 720 | 7 roles | Verified | [Spec](https://cookeoptics.com/lens/s4-i/) |
| `LNS-COOKE-S8I-SET5` | Cooke S8/i FF 5-Lens Prime Set (25-100mm) | Cooke | `CK-S8I-SET5` | PL | 920 | 5 roles | Verified | [Spec](https://cookeoptics.com/lens/s8-i-ff/) |
| `LNS-DZO-CATTAACE3580` | DZOFilm Catta Ace FF 35-80mm T2.9 Cine Zoom (PL/EF) | DZOFilm | `DZO-CA3580PL` | PL / EF Mount | 95 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.dzofilm.com/product/catta-ace) |
| `LNS-DZO-VESPID-90MAC` | DZOFilm Vespid 90mm T2.8 Macro Cine Lens | DZOFilm | `DZO-VV90T28M-PL` | PL / EF | 65 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.dzofilm.com/product/vespid-macro) |
| `LNS-DZO-VESPID-SET6` | DZOFilm Vespid Prime 6-Lens Set (25-125mm) | DZOFilm | `DZO-VV-SET6-PL` | PL / EF interchangeable | 260 | 6 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.dzofilm.com/product/vespid) |
| `LNS-FUJI-PREM1945` | Fujinon Premista 19-45mm T2.9 Large Format Wide Zoom | Fujinon | `PREMISTA1945` | PL Mount | 395 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.fujifilm.com/us/en/business/cine-and-broadcast/cinema-lenses/premista) |
| `LNS-FUJI-PREM28100` | Fujinon Premista 28-100mm T2.9 Large Format | Fujinon | `PREMISTA28-100T2.9` | PL (ZEISS eXtended Data) | 295 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.fujifilm.com/us/en/business/cine-and-broadcast/cine-lenses/premista) |
| `LNS-FUJI-ZK1990` | Fujinon Cabrio ZK19-90mm T2.9 PL Zoom | Fujinon | `ZK4.7X19-SAFB` | PL | 260 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.fujifilm.com/us/en/business/cine-and-broadcast/cine-lenses/cabrio) |
| `LNS-KIP-ADAPTA-PLE` | KipperTie Adapta PL-to-E-Mount Lens Adapter | KipperTie | `KT-AD-PLE` | PL to Sony E | 28 | Atomic | Verified | [Spec](https://www.kippertie.com/) |
| `LNS-KIP-REVOLVA-PLRF` | KipperTie Revolva PL-to-RF Internal ND Adapter | KipperTie | `KT-REV-PLRF` | PL to RF Mount | 55 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.kippertie.com/product/revolva/) |
| `LNS-KIP-REVOLVA-RF` | KipperTie Revolva PL-to-RF Internal ND Adapter | KipperTie | `KT-REV-RF` | RF body to PL lens | 45 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://kippertie.com/product/revolva-rf-to-pl/) |
| `LNS-LAOWA-12CINE` | Laowa 12mm T2.9 Zero-D Cine Lens (PL/EF) | Laowa | `VE1229PL` | PL / EF / E | 58 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.venuslens.net/product/laowa-12mm-t2-9-zero-d-cine/) |
| `LNS-LAOWA-24PROBE` | Laowa 24mm T14 2x Periprobe Cine Lens | Laowa | `VE2414PL` | PL / EF / E / RF | 95 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.venuslens.net/product/laowa-24mm-t14-2x-periprobe/) |
| `LNS-LAOWA-OOOM` | Laowa OOOM 25-100mm T2.9 Cine Zoom (S35/FF+) | Laowa | `VE25100T29` | PL / EF / E | 145 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.venuslens.net/product/ooom-25-100mm-t2-9-cine/) |
| `LNS-LEITZ-PRIME-SET6` | Leitz Prime T1.8 6-Lens Set (21-100mm) | Leitz | `LC-PRIME-SET6` | LPL / PL (Cooke /i) | 1050 | 7 roles | Verified | [Spec](https://www.leitz-cine.com/product/leitz-prime) |
| `LNS-LEITZ-SLUX-SET6` | Leitz Summilux-C 6-Lens Cine Prime Set (PL) | Leitz | `LEI-SLUXC-6` | PL Mount | 980 | 6 roles | Verified | [Spec](https://www.leitz-cine.com/product/summilux-c) |
| `LNS-LEITZ-THALIA-SET6` | Leitz Thalia 6-Lens Large Format Prime Set (PL/LPL) | Leitz | `LEI-THALIA-6` | PL / LPL Mount | 1120 | 6 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.leitz-cine.com/product/thalia) |
| `LNS-SIGMA-1835T2` | Sigma 18-35mm T2 High-Speed Cine Zoom (PL/EF) | Sigma | `210969` | PL / EF / E | 95 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.sigma-global.com/en/cine-lenses/line/high-speed-zoom/18-35/) |
| `LNS-SIGMA-50100T2` | Sigma 50-100mm T2 High-Speed Cine Zoom (PL/EF) | Sigma | `693969` | PL / EF / E | 95 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.sigma-global.com/en/cine-lenses/line/high-speed-zoom/50-100/) |
| `LNS-SIGMA-FF-SET5` | Sigma FF High Speed Prime 5-Lens Set (20-85mm) | Sigma | `SIG-FFHSP-SET5` | PL / EF / E-Mount | 380 | 5 roles | Verified | [Spec](https://www.sigma-global.com/en/cine-lenses/ff-high-speed-prime/) |
| `LNS-ZEISS-CP3-SET5` | ZEISS Compact Prime CP.3 XD 5-Lens Set | ZEISS | `2220-001` | PL / EF / E (eXtended Data) | 310 | 5 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.zeiss.com/consumer-products/int/cinematography/compact-prime-cp3-lenses.html) |
| `LNS-ZEISS-RADIANCE-SET6` | ZEISS Supreme Prime Radiance 6-Lens Set | ZEISS | `2385-001` | PL / LPL | 980 | 6 roles | Verified | [Spec](https://www.zeiss.com/consumer-products/int/cinematography/supreme-prime-radiance-lenses.html) |
| `LNS-ZEISS-SUPREME-SET6` | ZEISS Supreme Prime 6-Lens Set (21-100mm) | ZEISS | `2240-001` | PL / LPL (eXtended Data) | 850 | 7 roles | Verified | [Spec](https://www.zeiss.com/consumer-products/int/cinematography/supreme-prime-lenses.html) |

## Camera Rigging & Cages (13 SKUs)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Link |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `RIG-ARRI-BP8` | ARRI BP-8 19mm Studio Bridge Plate Set | ARRI | `K2.47090.0` | ARRI Dovetail / 19mm Studio | 18 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/camera-systems/pro-camera-accessories/support-systems/bridge-plates) |
| `RIG-ARRI-CSP1` | ARRI CSP-1 Compact Shoulder Pad | ARRI | `K2.0006346` | ARRI Rosette / VCT | 24 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/camera-systems/pro-camera-accessories/support-systems/shoulder-pads) |
| `RIG-ARRI-DOVETAIL12` | ARRI Bottom Dovetail Plate 12" | ARRI | `K2.0001053` | ARRI Standard Dovetail | 14 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/camera-systems/pro-camera-accessories/support-systems/balance-dovetails) |
| `RIG-ARRI-RMB3` | ARRI RMB-3 Rod Mounting Bracket | ARRI | `K2.66255.0` | 19mm (15mm via bushing) | 10 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/camera-systems/pro-camera-accessories/support-systems/rod-mounting-brackets) |
| `RIG-BT-LEFTFIELD3` | Bright Tangerine LeftField 3 Expert Cage Kit | Bright Tangerine | `B4003.0055` | ARRI Pin-Lock / NATO / 15mm LWS | 28 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.brighttangerine.com/product/leftfield-3-expert-kit/) |
| `RIG-CHR-401FX6` | Chrosziel LWS 401-FS7/FX6 Baseplate Kit | Chrosziel | `401-FS7` | 15mm LWS / VCT | 22 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.chrosziel.com/en/products/lightweight-supports/) |
| `RIG-NAU-NAFX6` | Nauticam NA-FX6 Underwater Cinema Housing | Nauticam | `17425` | N120 Optical Port System | 295 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.nauticam.com/products/na-fx6-housing-for-sony-fx6-camera) |
| `RIG-NAU-NAMLF` | Nauticam NA-ALEXA Mini LF Underwater Housing | Nauticam | `16305` | N200 Port System | 520 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.nauticam.com/products/na-alexa-mini-lf-housing) |
| `RIG-NAU-NAVRAPTOR` | Nauticam NA-V-RAPTOR Underwater Cinema Housing | Nauticam | `16117` | N200 Port System | 380 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.nauticam.com/products/na-v-raptor-housing-for-red-v-raptor) |
| `RIG-WC-ELITE-BURANO` | Wooden Camera Elite Cage System (BURANO) | Wooden Camera | `A00626` | ARRI Pin-Lock / 15mm LWS | 26 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://woodencamera.com/collections/sony-burano) |
| `RIG-WC-MASTERHANDLE` | Wooden Camera Master Top Handle | Wooden Camera | `262900` | 3/8in ARRI Pin-Lock | 12 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://woodencamera.com/products/master-top-handle) |
| `RIG-WC-ULTRAARM5` | Wooden Camera Ultra Arm Monitor Mount 5" | Wooden Camera | `214700` | 3/8" ARRI Pin-Lock | 10 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://woodencamera.com/products/ultra-arm-monitor-mount-3-8-16-to-3-8-16) |
| `RIG-ZAC-VCTPRO` | Zacuto VCT Pro Universal Camera Baseplate | Zacuto | `Z-VCT-P` | VCT-14 / 15mm | 20 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.zacuto.com/products/vct-pro-baseplate) |

## Viewfinders & Eyepieces (10 SKUs)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Link |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `EVF-AG-MARKIV` | Alan Gordon Mark IV 10:1 Director's Viewfinder | Alan Gordon | `1100-IV` | Hand Lanyard | 22 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.alangordon.com/directors-viewfinders/) |
| `EVF-AG-MARKVB` | Alan Gordon Mark Vb Director's Viewfinder | Alan Gordon | `AG-MVB` | Handheld Optical | 38 | Atomic | Verified | [Spec](https://www.alangordon.com/product/mark-vb-directors-viewfinder/) |
| `EVF-AG-MINIDIR` | Alan Gordon Mini Director's Viewfinder | Alan Gordon | `1101-M` | Hand Lanyard | 18 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.alangordon.com/directors-viewfinders/) |
| `EVF-ARRI-EXT1` | ARRI Eyepiece Extension / Leveler Kit | ARRI | `K2.0022988` | MVF-2 / EVF Bracket | 22 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/camera-systems/pro-camera-accessories) |
| `EVF-ARRI-MVF2` | ARRI MVF-2 OLED Electronic Viewfinder | ARRI | `K2.0020916` | ARRI EVF Bracket (CoaXPress) | 75 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/camera-systems/cameras/alexa-mini-lf) |
| `EVF-KIN-EAGLE` | Kinefinity EAGLE SDI Micro-OLED e-Viewfinder | Kinefinity | `KIN-EAGLE-SDI` | 1/4-20 / Rosette | 48 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.kinefinity.com/accessories/eagle/) |
| `EVF-PK-LEYE3` | Portkeys LEYE III 4K HDMI/SDI Viewfinder | Portkeys | `PK-LEYE-III` | 1/4-20 / NATO | 32 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.portkeys.com/leye-iii/) |
| `EVF-SONY-DVFEL200` | Sony DVF-EL200 Full HD OLED Viewfinder | Sony | `DVF-EL200` | Sony VENICE EVF Clamp | 65 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://pro.sony/en_GB/products/viewfinders/dvf-el200) |
| `EVF-ZAC-GRATICAL` | Zacuto Gratical Eye Micro-OLED EVF | Zacuto | `Z-GEYE` | 15mm Rod / ARRI Rosette | 55 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.zacuto.com/products/gratical-eye) |
| `EVF-ZAC-KAMELEON` | Zacuto Kameleon Pro Micro-OLED EVF | Zacuto | `Z-KAM-PRO` | SDI / HDMI / Axis | 58 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.zacuto.com/products/kameleon-evf-pro) |

## Camera Support & Movement (33 SKUs)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Link |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `SUP-CAR-FOCUS18` | Cartoni Focus 18 Fluid Head & Carbon Tripod System | Cartoni | `KF18-C` | 100mm Bowl | 52 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.cartoni.com/products/systems/focus-18/) |
| `SUP-CAR-MASTERMK2` | Cartoni Master MK2 Fluid Head (100/150mm) | Cartoni | `H540` | 150mm Bowl / Mitchell | 68 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.cartoni.com/products/fluid-heads/master-mk2/) |
| `SUP-CAR-MAXIMA30` | Cartoni Maxima 30 Cine Fluid Head | Cartoni | `H540` | Mitchell / 150mm | 125 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.cartoni.com/product/maxima-30/) |
| `SUP-DANA-DOLLY` | Dana Dolly Universal Speedrail Kit | Dana Dolly | `DD-UNIV-KIT` | Mitchell / 100mm / 75mm | 95 | 4 roles | Verified | [Spec](https://www.danadolly.com/products/dana-dolly-universal-kit) |
| `SUP-DANA-LOWBOY` | Dana Dolly Track & Low-Boy Stand Pair | Dana Dolly | `DD-TRK-LB2` | 1.25in Speedrail / Junior | 42 | 3 roles | Verified | [Spec](https://danadolly.com/) |
| `SUP-DANA-ORIGKIT` | Dana Dolly Original Universal Rental Kit w/ Track Ends | Dana Dolly | `DD-ORIG-RENT` | Mitchell / 100/150mm | 58 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://danadolly.com/shop/dana-dolly-original-rental-kit/) |
| `SUP-DJI-INSPIRE3` | DJI Inspire 3 8K Cinema Drone Package | DJI | `CP.BX.00000188.01` | DL-Mount (18/24/35/50mm) | 490 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.dji.com/inspire-3) |
| `SUP-DJI-RONIN2` | DJI Ronin 2 Professional Combo | DJI | `CP.ZM.00000024.02` | Universal Grip / Mitchell | 165 | 4 roles | Verified | [Spec](https://www.dji.com/ronin-2) |
| `SUP-DJI-RS4PRO` | DJI RS 4 Pro 3-Axis Gimbal Combo | DJI | `CP.RN.00000347.01` | Arca / NATO | 58 | 3 roles | Verified | [Spec](https://www.dji.com/rs-4-pro) |
| `SUP-EASY-MINIMAX` | Easyrig Minimax Stabil Body Support | Easyrig | `ER-MMX-STABIL` | Vest / Gimbal Hook | 75 | Atomic | Verified | [Spec](https://easyrig.se/products/minimax/) |
| `SUP-EASY-STABILG3` | Easyrig STABIL G3 Stabilizing Arm Upgrade | Easyrig | `ER-STABIL-G3` | Easyrig Rope Hook | 58 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://easyrig.se/products/stabil-g3/) |
| `SUP-EASY-VARIO5` | Easyrig Vario 5 w/ STABIL G3 Arm | Easyrig | `ER-VARIO5-G3` | Quick-Lock Handle Hook | 95 | 2 roles | Verified | [Spec](https://easyrig.se/products/vario-5/) |
| `SUP-FRF-MOVIPRO` | Freefly MōVI Pro Handheld Stabilizer | Freefly | `950-00060` | Toad in the Hole / Ring | 145 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://freeflysystems.com/movi-pro) |
| `SUP-FRF-MOVIXL` | Freefly MōVI XL Remote Stabilized Head | Freefly | `950-00083` | Mitchell Quick Release | 320 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://freeflysystems.com/movi-xl) |
| `SUP-FSH-10DOLLY` | J.L. Fisher Model 10 Hydraulic Studio Dolly | J.L. Fisher | `JLF-MODEL10` | Mitchell Base | 380 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.jlfisher.com/dollies/model_10/) |
| `SUP-FSH-11DOLLY` | J.L. Fisher Model 11 Compact Hydraulic Studio Dolly | J.L. Fisher | `JLF-11` | Mitchell Base | 340 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.jlfisher.com/dollies/model_11/) |
| `SUP-FSH-23JIB` | J.L. Fisher Model 23 Telescoping Jib Arm | J.L. Fisher | `JLF-23` | Mitchell / Dolly Mount | 145 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.jlfisher.com/jibs/model_23/) |
| `SUP-MSE-CARMOUNT` | Matthews Mountaineer Car Rig Suction Kit | Matthews | `MSE-429000` | 10in Vacuum Cups | 88 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.msegrip.com/products/car-mounts) |
| `SUP-MSE-DOORWAY` | Matthews Doorway Dolly w/ Track Wheels | Matthews | `MSE-395200` | Mitchell / Pneumatic / Track | 85 | 4 roles | Verified | [Spec](https://www.msegrip.com/products/doorway-dolly) |
| `SUP-MSE-MINIJIB` | Matthews Intel-A-Jib Compact Camera Arm | Matthews | `MSE-855010` | Mitchell / 100mm Bowl | 150 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.msegrip.com/products/intel-a-jib) |
| `SUP-OCON-1030D` | OConnor Ultimate 1030D Fluid Head | OConnor | `C1232-0001` | 100mm Bowl | 85 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.ocon.com/products/fluid-heads/ultimate-1030d/) |
| `SUP-OCON-2560` | OConnor Ultimate 2560 Fluid Head (150mm/Mitchell) | OConnor | `C1256-0001` | Mitchell / 150mm | 115 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.ocon.com/products/fluid-heads/ultimate-2560/) |
| `SUP-OCON-2575D` | OConnor Ultimate 2575D Fluid Head | OConnor | `C1234-0001` | Mitchell / 150mm Bowl | 140 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.ocon.com/products/fluid-heads/ultimate-2575d/) |
| `SUP-RB-F7MK4` | Ronford-Baker F7 Mk4 Heavy Fluid Head | Ronford-Baker | `RB-F7MK4` | Mitchell / 150mm | 130 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.ronfordbaker.co.uk/product/fluid-heads/) |
| `SUP-RB-MOOSEBARS` | Ronford-Baker Moose Bars Universal Handheld Rig | Ronford-Baker | `RB-MB-19` | 15mm/19mm Studio | 38 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.ronfordbaker.co.uk/products/moose-bars/) |
| `SUP-RB-STD-LEGS` | Ronford-Baker Standard Cine Tripod Legs | Ronford-Baker | `RB-1002` | Mitchell / 150mm | 45 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.ronfordbaker.co.uk/product/standard-tripods/) |
| `SUP-SACH-AKTIV8` | Sachtler aktiv8 75mm Fluid Head | Sachtler | `S2068-0001` | 75mm aktiv Bowl | 42 | 4 roles | Verified | [Spec](https://www.sachtler.com/en/product/aktiv8/) |
| `SUP-SACH-FLOWTECH100` | Sachtler flowtech 100 MS Carbon Legs | Sachtler | `5585` | 100mm Bowl | 38 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.sachtler.com/en/product/flowtech100-ms/) |
| `SUP-SACH-VIDEO20S1` | Sachtler Video 20 S1 100mm Fluid Head | Sachtler | `2008` | 100mm Bowl | 62 | Atomic | Verified | [Spec](https://www.sachtler.com/en/product/video-20-s1/) |
| `SUP-STDC-ARCHER2` | Steadicam Archer 2 Mid-Size Sled & Arm Kit | Steadicam | `ARCHER2-KIT` | Dovetail / G-50x | 240 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://tiffen.com/products/steadicam-archer-2) |
| `SUP-STDC-M2VOLT` | Steadicam M-2 w/ Volt Stabilization Package | Steadicam | `810-7910-VOLT` | Sled Dovetail / Exovest / G-70x2 | 450 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://tiffen.com/pages/steadicam-m-2) |
| `SUP-STDC-VOLTGIMBAL` | Steadicam Volt 3-Axis Gimbal Upgrade Kit | Steadicam | `VOLT-KIT` | Dovetail / Post | 120 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://tiffen.com/products/steadicam-volt) |
| `SUP-TILTA-FLOAT` | Tilta Float Handheld Gimbal Support System | Tilta | `GSS-T01` | Vest / Spring Arm | 68 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://tilta.com/shop/tilta-float-handheld-gimbal-support-system/) |

## Camera Control & FIZ (14 SKUs)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Link |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `FIZ-ARRI-CMINIRF` | ARRI cforce mini RF Lens Motor | ARRI | `K2.0015772` | 15mm / 19mm Rod | 38 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/camera-systems/electronic-control-system/cforce-mini-rf) |
| `FIZ-ARRI-CPLUS` | ARRI cforce plus High-Torque Lens Motor | ARRI | `K2.0006354` | 15mm / 19mm Rod | 34 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/camera-systems/electronic-control-system/cforce-plus) |
| `FIZ-ARRI-HI5` | ARRI Hi-5 3-Channel Wireless FIZ Kit | ARRI | `KK.0040998` | 15mm / 19mm Rod | 210 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/camera-systems/electronic-control-system/hi-5) |
| `FIZ-ARRI-WCU4` | ARRI WCU-4 3-Axis Wireless Hand Unit | ARRI | `K2.0005921` | Hand Unit / LBUS | 135 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/camera-systems/electronic-control-system/wcu-4) |
| `FIZ-CHR-MAGNUM` | Chrosziel MagNum 2-Channel Wireless Lens Control | Chrosziel | `MN-200` | 15mm/19mm Rod | 95 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.chrosziel.com/en/products/wireless-lens-control/) |
| `FIZ-CMO-CFORCEMINIRF` | cmotion cforce mini RF Wireless Lens Motor | cmotion | `K2.0019180` | 15mm/19mm Rod | 55 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.cmotion.eu/products/cforce-mini-rf) |
| `FIZ-CMO-CPRO1` | cmotion cPRO Single-Axis Focus Hand Unit | cmotion | `K2.0019200` | Handset / RF | 88 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.cmotion.eu/products/cpro) |
| `FIZ-CMO-CPROPLUS` | cmotion cPRO Plus Hand Unit & Motor Kit | cmotion | `CMO-CPRO-PLUS` | 15mm / 19mm Rod | 195 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.cmotion.eu/en/products/cpro) |
| `FIZ-PRESTON-HU4` | Preston FI+Z HU4 3-Channel Kit | Preston | `4400-KIT` | 15mm / 19mm Rod | 215 | 3 roles | Verified | [Spec](https://www.prestoncinema.com/products) |
| `FIZ-PRS-LR2` | Preston Light Ranger 2 Wireless Autofocus System | Preston | `4160` | MDR / HU4 Overlay | 195 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.prestoncinema.com/products_lr2.html) |
| `FIZ-PRS-MDR4KIT` | Preston MDR-4 + 2x DM2X Motor Kit | Preston | `PRS-4410-KIT` | 15mm / 19mm Rod | 98 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.prestoncinema.com/products) |
| `FIZ-TER-RTCTRL3` | Teradek RT CTRL.3 3-Axis Wireless FIZ Kit | Teradek | `11-0812` | 15mm / 19mm Rod | 145 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://teradek.com/pages/teradek-rt) |
| `FIZ-TILTA-NANO2` | Tilta Nucleus Nano II Wireless Lens Control Kit | Tilta | `WLC-T05` | 15mm Rod / NATO | 32 | 3 roles | Verified | [Spec](https://tilta.com/shop/nucleus-nano-ii-wireless-lens-control-system/) |
| `FIZ-TILTA-NUCLEUSM` | Tilta Nucleus-M Wireless FIZ Kit | Tilta | `WLC-T03` | 15mm / 19mm Rod | 55 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://tilta.com/shop/nucleus-m-wireless-follow-focus/) |

## Matte Boxes & Filtration (13 SKUs)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Link |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `FLT-ARRI-LMB4X5` | ARRI LMB 4x5 Pro Matte Box Set | ARRI | `KK.0014830` | 114mm / 110mm / 95mm / 80mm | 48 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/camera-systems/pro-camera-accessories/matte-boxes/lmb-4x5) |
| `FLT-ARRI-LMB6X6` | ARRI LMB 6x6 Large-Format Matte Box Set | ARRI | `KK.0019250` | Clamp-On / 19mm | 68 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/camera-systems/pro-camera-accessories/matte-boxes/lmb-6x6) |
| `FLT-BT-MISFITATOM` | Bright Tangerine Misfit Atom 2-Stage | Bright Tangerine | `B1210.0001` | 114mm Clamp-On | 22 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.brighttangerine.com/product/misfit-atom/) |
| `FLT-BT-MISFITKICK` | Bright Tangerine Misfit Kick 3-Stage | Bright Tangerine | `B1235.0001` | 114mm / 110mm / 95mm / 80mm | 45 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.brighttangerine.com/product/misfit-kick/) |
| `FLT-CHR-MB450R2` | Chrosziel MB 450R2 Super Wide 2-Stage Matte Box | Chrosziel | `450-R2` | 15mm LWS / 114mm | 38 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.chrosziel.com/en/products/matte-boxes/) |
| `FLT-SCH-HBM-SET4` | Schneider 4x5.65 Hollywood Black Magic Set | Schneider | `SCH-HBM-4565-4` | 4x5.65in Tray | 58 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://schneideroptics.com/hollywood-black-magic) |
| `FLT-SCH-RHODIUMND` | Schneider RHOdium Full Spectrum IRND 4x5.65 Set (5) | Schneider | `68-900565-SET` | 4x5.65 Tray | 95 | 5 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://schneiderkreuznach.com/en/cine-optics/filters/rhodium-fsnd) |
| `FLT-SCH-STREAK` | Schneider True-Streak Blue & Clear 4x5.65 | Schneider | `SCH-STRK-KIT` | 4x5.65in Tray | 42 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://schneideroptics.com/true-streak) |
| `FLT-TIF-BMIST-SET4` | Tiffen 4x5.65 Black Pro-Mist Set (1/8-1) | Tiffen | `4565BPMSET4` | 4x5.65" PV | 48 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://tiffen.com/products/black-pro-mist-filter) |
| `FLT-TIF-GLIMMER4` | Tiffen 4x5.65 Glimmerglass Set (1/8 - 1) | Tiffen | `4565GGSET4` | 4x5.65in Tray | 52 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://tiffen.com/products/glimmerglass-filter) |
| `FLT-TIF-IRND-SET6` | Tiffen 4x5.65 Full Spectrum IRND Set (0.3-1.8) | Tiffen | `4565FSNDSET6` | 4x5.65" PV | 55 | 6 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://tiffen.com/collections/neutral-density) |
| `FLT-TIF-OPTFLAT2` | Tiffen 4x5.65 Optical Clear Flat (2-Pack) | Tiffen | `4565CLR-2` | 4x5.65in Tray | 16 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://tiffen.com/products/clear-filter) |
| `FLT-TIF-ROTAPOLA` | Tiffen 4x5.65 Linear Rota-Pola Filter | Tiffen | `4565RP` | 4x5.65in Geared | 32 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://tiffen.com/products/rota-pola) |

## Camera Media & Power (18 SKUs)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Link |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `MED-ANG-CFX1TB` | Angelbird AV PRO CFexpress B SE 1TB Card | Angelbird | `AVP1T0CFXBSE` | CFexpress Type B | 24 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.angelbird.com/prod/av-pro-cfexpress-b-se-2814/) |
| `MED-ANG-CFX4TB` | Angelbird AV PRO CFexpress SE 4TB Card | Angelbird | `AVP4T0CFXBSE` | CFexpress Type B | 45 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.angelbird.com/prod/av-pro-cfexpress-b-se-3240/) |
| `MED-ANG-READCFX` | Angelbird CFexpress B Card Reader MK2 | Angelbird | `PKTREADCFXBMK2` | USB-C 3.2 Gen 2x2 | 14 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.angelbird.com/prod/cfexpress-b-card-reader-mk2-2860/) |
| `MED-CODEX-1TB` | Codex Compact Drive 1TB (ARRI/ALEXA) | Codex | `CX.0001001` | Compact Drive | 75 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://codex.online/products/capture-drives/compact-drive-1tb) |
| `MED-CODEX-2TB` | Codex Compact Drive 2TB | Codex | `CX.0001007` | ARRI Compact Drive | 55 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://codex.online/products/capture-drives) |
| `MED-CODEX-DOCKTB3` | Codex Compact Drive Dock (Thunderbolt 3) | Codex | `CX.0001003` | Thunderbolt 3 | 42 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://codex.online/products/docks-and-readers) |
| `MED-SDP-GRAID48` | SanDisk Professional G-RAID Shuttle 4 48TB RAID | SanDisk Professional | `SDPH34H-048T-NBAAD` | Thunderbolt 3 | 95 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.westerndigital.com/products/external-drives/sandisk-professional-g-raid-shuttle-4-thunderbolt-3-hdd) |
| `MED-SDP-PROBLADE16` | SanDisk PRO-BLADE Station 16TB NVMe DIT | SanDisk Professional | `SDPM34F-016T` | Thunderbolt 3 | 95 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.westerndigital.com/products/external-drives/sandisk-professional-pro-blade-station) |
| `MED-SDP-PROG40-4TB` | SanDisk Professional PRO-G40 SSD 4TB (TB3/USB) | SanDisk Professional | `SDPS31H-004T-GBCND` | TB3 / USB 3.2 Gen 2 | 28 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.westerndigital.com/products/portable-drives/sandisk-professional-pro-g40-ssd) |
| `MED-SONY-AXS1TB` | Sony AXS-A1TS66 1TB High-Speed Memory Card | Sony | `AXS-A1TS66` | AXS Slot | 68 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://pro.sony/en_GB/products/axs-memory/axs-a1ts66) |
| `PW-AB-B26V-KIT` | Anton/Bauer Dionic 26V 240Wh B-Mount 4-Battery Kit | Anton/Bauer | `8675-0155-K4` | 24V B-Mount | 95 | 5 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.antonbauer.com/en/product/dionic-26v-b-mount-240wh/) |
| `PW-AB-DIONICXT-KIT` | Anton/Bauer Dionic XT 150Wh V-Mount 4-Kit | Anton/Bauer | `8675-0136-KIT4` | V-Lock | 60 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.antonbauer.com/en/product/dionic-xt-150-vm/) |
| `PW-AB-TITON240-KIT` | Anton/Bauer Titon 240Wh Gold-Mount 4-Kit | Anton/Bauer | `8675-0132-KIT4` | Gold-Mount | 76 | 5 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.antonbauer.com/en/product/titon-240-gm/) |
| `PW-BEB-B290-KIT` | Bebob B290cine 24V B-Mount 4-Battery Kit | Bebob | `B290CINE-KIT4` | B-Mount (24V / 12V dual) | 78 | 2 roles | Verified | [Spec](https://bebob.de/en/b-mount.html) |
| `PW-BEB-V290RM-KIT` | Bebob V290RM-Cine V-Mount 4-Pack + Charger | Bebob | `V290RM-CINE-KIT4` | V-Mount | 88 | 5 roles | Verified | [Spec](https://bebob.de/en/v290rm-cine.html) |
| `PW-COR-FLEETQ4A` | Core SWX Fleet Q4A Quad V-Mount Charger | Core SWX | `FLT-Q4A-V` | 4x V-Mount | 28 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://coreswx.com/product/fleet-q4a/) |
| `PW-COR-HELIXMAX` | Core SWX Helix Max 150Wh Dual-Voltage 4-Kit | Core SWX | `HLX-MAX150V-KIT4` | V-Lock (14V / 28V Dual) | 68 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://coreswx.com/product/helix-max-150/) |
| `PW-COR-NEOMINI4` | Core SWX Hypercore NEO 9 Mini V-Mount 4-Pack | Core SWX | `NEO-9MV-4K` | V-Mount | 62 | 5 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://coreswx.com/product/hypercore-neo-9-mini/) |

## DIT, Timecode & Comms (20 SKUs)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Link |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `DIT-AJA-COLORBOX` | AJA ColorBox 12G-SDI LUT & Color Processor | AJA | `COLORBOX` | 12G-SDI / HDMI 2.0 / 1/4"-20 | 55 | 3 roles | Verified | [Spec](https://www.aja.com/products/colorbox) |
| `DIT-AJA-FS4` | AJA FS4 4K/HD Multi-Channel Frame Synchronizer | AJA | `FS4` | 1RU Rack / 12G-SDI | 95 | 3 roles | Verified | [Spec](https://www.aja.com/products/fs4) |
| `DIT-AMB-ACNLS` | Ambient ACN-LS Lockit Wireless Timecode Slate | Ambient | `ACN-LS` | Handheld Slate | 42 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://ambient.de/en/product/lockit-slate) |
| `DIT-AMB-NANOLOCKIT` | Ambient NanoLockit Timecode Sync Box | Ambient | `ACN-NL` | 5-pin LEMO / Cold Shoe | 22 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://ambient.de/en/product/nanolockit) |
| `DIT-AUT-EXP17` | Autocue Explorer 17" Teleprompter Package | Autocue | `AUT-EXP-17` | 15mm / 19mm Rod / Tripod Plate | 85 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.autocue.com/products/explorer-teleprompter) |
| `DIT-AUT-PIONEER19` | Autocue Pioneer 19in Broadcast Teleprompter | Autocue | `QTV-P19` | 15mm/19mm Bridge | 95 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.autocue.com/products/pioneer-series/) |
| `DIT-AUT-STARTER10` | Autocue Starter Series 10in Tablet Teleprompter | Autocue | `QTV-ST10` | 1/4-20 / Lens Clamp | 38 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.autocue.com/products/starter-series/) |
| `DIT-BMD-HUB20X20` | Blackmagic Smart Videohub 20x20 12G Router | Blackmagic Design | `VHUBSMSR12G2020` | 19in 1RU Rack | 85 | Atomic | Verified | [Spec](https://www.blackmagicdesign.com/products/smartvideohub) |
| `DIT-BMD-US4KMINI` | Blackmagic UltraStudio 4K Mini I/O | Blackmagic Design | `BDLKULSDMINI4K` | Thunderbolt 3 | 42 | Atomic | Verified | [Spec](https://www.blackmagicdesign.com/products/ultrastudio) |
| `DIT-CLR-ARCADIA` | Clear-Com Arcadia Central Station (IP Intercom) | Clear-Com | `ARCADIA-CS` | 1RU Rack / Dante / AES67 | 185 | 3 roles | Verified | [Spec](https://www.clearcom.com/product/arcadia-central-station/) |
| `DIT-CLR-FREESPEAK2` | Clear-Com FreeSpeak II 5-Beltpack Wireless Kit | Clear-Com | `FSII-BASE-II` | 19" Rack + IP Transceivers | 240 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.clearcom.com/product/freespeak-ii/) |
| `DIT-CLR-HMS4X` | Clear-Com HelixNet HMS-4X Digital Main Station | Clear-Com | `HMS-4X` | 1RU Rack / PoE+ | 95 | 3 roles | Verified | [Spec](https://www.clearcom.com/product/hms-4x/) |
| `DIT-DTY-TC1KIT` | Deity TC-1 Wireless Timecode 3-Box Kit | Deity | `DTA0123` | Cold Shoe / Velcro | 42 | 3 roles | Verified | [Spec](https://deitymic.com/products/tc-1-timecode-box/) |
| `DIT-FSI-BOXIO` | Flanders Scientific BoxIO Dual-Channel LUT | Flanders Scientific | `BOXIO` | 3G-SDI / Wi-Fi | 68 | Atomic | Verified | [Spec](https://www.flandersscientific.com/boxio/) |
| `DIT-HOL-SOLIDCOMC1P` | Hollyland Solidcom C1 Pro 8-Headset Hub Kit | Hollyland | `HL-SC1P-8S` | Full-Duplex 1.9GHz DECT | 95 | 3 roles | Verified | [Spec](https://www.hollyland.com/product/solidcom-c1-pro) |
| `DIT-RDL-ARTIST1024` | Riedel Artist-1024 Digital Intercom Matrix Node | Riedel | `ART-1024` | 2RU Rack / Fiber / AES67 | 450 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.riedel.net/en/products-solutions/intercom/artist/artist-1024) |
| `DIT-RDL-BOLERO6` | Riedel Bolero 6-Beltpack DECT Intercom Kit | Riedel | `BOL-6BP-KIT` | DECT / AES67 | 320 | 3 roles | Verified | [Spec](https://www.riedel.net/en/products-solutions/intercom/bolero-wireless-intercom) |
| `DIT-RDL-RSP1216HL` | Riedel SmartPanel RSP-1216HL 16-Key Intercom Panel | Riedel | `RSP-1216HL` | 1RU Rack / PoE+ | 85 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.riedel.net/en/products-solutions/intercom/smartpanel/1200-series) |
| `DIT-TENT-SYNCE2` | Tentacle Sync SYNC E mkII Dual Set | Tentacle Sync | `TE2-MK2` | Cold Shoe / Velcro / 3.5mm / BNC | 24 | 2 roles | Verified | [Spec](https://tentaclesync.com/sync-e) |
| `DIT-TENT-TIMEBAR` | Tentacle Sync TIMEBAR OLED Timecode Display Slate | Tentacle Sync | `TB1` | 1/4-20 / Handheld | 26 | 2 roles | Verified | [Spec](https://tentaclesync.com/timebar) |

## Drones & Aerial Systems (17 SKUs)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Link |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `DRN-AUT-EVO2PROV3` | Autel EVO II Pro V3 6K Cine Drone Kit | Autel Robotics | `102001535` | Folding Quad | 125 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.autelrobotics.com/productdetail/evo-ii-pro-v3/) |
| `DRN-AUT-EVOMAX4N` | Autel EVO Max 4N Low-Light & Thermal Enterprise Drone | Autel Robotics | `102002010` | Folding Quad | 220 | 3 roles | Verified | [Spec](https://www.autelrobotics.com/productdetail/evo-max-4n/) |
| `DRN-AUT-EVOMAX4T` | Autel EVO Max 4T Scout & Thermal Drone | Autel Robotics | `102001362` | Integrated 4-Sensor Gimbal | 185 | 3 roles | Verified | [Spec](https://www.autelrobotics.com/productdetail/evo-max-4t/) |
| `DRN-DJI-AVATA2` | DJI Avata 2 Pro-View FPV Cinewhoop Kit | DJI | `CP.FP.00000151.01` | Ducted Prop Guards | 85 | 3 roles | Verified | [Spec](https://www.dji.com/avata-2) |
| `DRN-DJI-M350RTK` | DJI Matrice 350 RTK Heavy Enterprise Drone | DJI | `CP.EN.00000478.01` | Dual/Single SkyPort Payload | 295 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://enterprise.dji.com/matrice-350-rtk) |
| `DRN-DJI-MAVIC3PCINE` | DJI Mavic 3 Pro Cine Premium Combo | DJI | `CP.MA.00000656.01` | Integrated Tri-Camera Gimbal | 165 | 3 roles | Verified | [Spec](https://www.dji.com/mavic-3-pro) |
| `DRN-DJI-RCPLUS` | DJI RC Plus Dual-Operator Controller Kit | DJI | `CP.IN.00000037.01` | Tripod 1/4" / Neck Strap / HDMI | 75 | 3 roles | Verified | [Spec](https://www.dji.com/inspire-3) |
| `DRN-DJI-TB51HUB` | DJI TB51 Intelligent Flight Battery Case (8x) | DJI | `CP.IN.00000043.01` | Rolling Charging Case / AC | 65 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.dji.com/inspire-3) |
| `DRN-DJI-X9AIR` | DJI Zenmuse X9-8K Air Gimbal Camera | DJI | `CP.BX.00000190.01` | Inspire 3 Quick Release / DL-Mount | 240 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.dji.com/inspire-3) |
| `DRN-FRF-ALTAX` | Freefly Alta X Heavy-Lift Cinema Drone | Freefly | `910-00142` | Toad in the Hole / Top or Bottom | 650 | 3 roles | Verified | [Spec](https://freeflysystems.com/alta-x) |
| `DRN-FRF-ASTRO` | Freefly Astro NDAA Commercial Drone | Freefly | `910-00161` | Smart Dovetail / Vibration Mount | 340 | 3 roles | Verified | [Spec](https://freeflysystems.com/astro) |
| `DRN-GRM-PIXYLR` | Gremsy Pixy LR Quick-Release Payload Gimbal | Gremsy | `GRM-PIXY-LR` | Hyper Quick Release | 95 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://gremsy.com/pixy-lr) |
| `DRN-GRM-PIXYS` | Gremsy Pixy S Compact Industrial Gimbal | Gremsy | `GRM-PIXYS` | Quick Release / MAVLink | 55 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://gremsy.com/pixy-s) |
| `DRN-GRM-T3V3` | Gremsy T3V3 3-Axis Heavy Drone Camera Gimbal | Gremsy | `GRM-T3V3` | Quick Release / MAVLink | 95 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://gremsy.com/t3v3) |
| `DRN-IFL-CHIMERA7` | iFlight Chimera7 Pro V2 7.5in Long-Range Cine FPV | iFlight | `IFL-CH7-V2` | 7.5in Quad / 6S | 95 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://shop.iflight.com/chimera7-pro-v2-hd-pro1980) |
| `DRN-IFL-PROTEK35` | iFlight ProTek35 3.5in CineWhoop FPV Drone (O3) | iFlight | `IFL-PT35-O3` | Ducted Indoor | 68 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://shop.iflight.com/protek35-hd-o3-cinewhoop-pro1982) |
| `DRN-IFL-TAURUSX8` | iFlight Taurus X8 Pro Cinelifter Drone | iFlight | `IFL-TAURUS-X8PRO` | Vibration-Isolated Cinema Plate | 320 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://shop.iflight.com/taurus-x8-pro-bnf-pro1919) |

## Video & Monitoring (24 SKUs)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Link |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `VD-AJA-KIPROU12G` | AJA Ki Pro Ultra 12G 4K/HD ProRes Recorder | AJA | `KI-PRO-ULTRA-12G` | 2RU Half-Rack / 12G-SDI | 120 | 3 roles | Verified | [Spec](https://www.aja.com/products/ki-pro-ultra-12g) |
| `VD-ATM-NINJAULTRA` | Atomos Ninja Ultra 5.2in HDR Monitor-Recorder | Atomos | `ATOMNJA004` | HDMI 2.0 / 1/4-20 | 35 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.atomos.com/explore/ninja-ultra/) |
| `VD-ATM-SHOGUNULTRA` | Atomos Shogun Ultra 7" HDR Monitor-Recorder | Atomos | `ATOMSHG002` | 1/4"-20 / 3/8" ARRI | 52 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.atomos.com/explore/shogun-ultra/) |
| `VD-ATM-SUMO19SE` | Atomos Sumo 19SE 19in HDR Monitor/Recorder/Switcher | Atomos | `ATOMSUMS19` | VESA / Baby Pin | 95 | 3 roles | Verified | [Spec](https://www.atomos.com/explore/sumo-19se/) |
| `VD-BAR-E2GEN2` | Barco E2 Gen 2 Screen Management System | Barco | `R9004740` | 19in 4RU Rack | 680 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.barco.com/en/product/e2-gen-2) |
| `VD-BAR-S34K` | Barco S3-4K Event Master Screen Switcher | Barco | `R9004754` | 3RU Rack | 520 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.barco.com/en/product/s3-4k) |
| `VD-BAR-UDM4K22` | Barco UDM-4K22 21,000-Lumen Laser Projector | Barco | `R9009460` | TLD+ Lens / Frame | 890 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.barco.com/en/product/udm-4k22) |
| `VD-BMD-ATEM2ME` | Blackmagic ATEM Constellation 8K / 2 M/E | Blackmagic Design | `SWATEMSCMX2ME4K` | 19in Rack / 12G-SDI | 220 | Atomic | Verified | [Spec](https://www.blackmagicdesign.com/products/atemconstellation) |
| `VD-FSI-DM241` | Flanders Scientific DM241 24" Reference Monitor | Flanders Scientific | `DM241` | VESA / Yoke / Baby 16mm | 175 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.flandersscientific.com/DM241/) |
| `VD-FSI-XMP310` | Flanders Scientific XMP310 31.5in QD-OLED Reference Monitor | Flanders Scientific | `XMP310` | VESA / Tabletop | 295 | 3 roles | Verified | [Spec](https://www.flandersscientific.com/XMP310/) |
| `VD-HOL-MARS4K` | Hollyland Mars 4K Wireless Video TX/RX Kit | Hollyland | `HL-MARS4K` | SDI / HDMI | 38 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.hollyland.com/product/mars-4k) |
| `VD-HOL-PYRO7` | Hollyland Pyro 7 Wireless Transceiver Monitor | Hollyland | `HL-PYRO7-KIT` | NP-F / 1/4-20 | 48 | Atomic | Verified | [Spec](https://www.hollyland.com/product/pyro-7) |
| `VD-PAN-PTRQ25K` | Panasonic PT-RQ25K 20,000-lm 4K Laser Projector | Panasonic | `PT-RQ25KU` | Rigging Frame | 950 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://pro-av.panasonic.net/en/products/pt-rq25k/) |
| `VD-PK-BM7II` | Portkeys BM7 II DS 7" 2200-nit Monitor | Portkeys | `BM7-II-DS` | 1/4"-20 | 42 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.portkeys.com/bm7-ii-ds/) |
| `VD-PK-LH7P` | Portkeys LH7P 7in 1000-Nit Camera Control Monitor | Portkeys | `PK-LH7P` | HDMI / 1/4-20 | 24 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.portkeys.com/lh7p/) |
| `VD-SHD-CINE13` | SmallHD Cine 13 4K High-Bright Monitor | SmallHD | `MON-CINE-13` | Baby 16mm / VESA | 100 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://smallhd.com/products/cine-13) |
| `VD-SHD-CINE18` | SmallHD Cine 18 4K High-Bright Monitor | SmallHD | `MON-CINE-18` | Baby 16mm / VESA | 125 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://smallhd.com/products/cine-18) |
| `VD-SHD-CINE7` | SmallHD Cine 7 On-Camera Monitor | SmallHD | `MON-CINE-7` | 1/4"-20 | 55 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://smallhd.com/products/cine-7) |
| `VD-SHD-ULTRA5` | SmallHD Ultra 5 Bright 3000-nit On-Cam Monitor | SmallHD | `MON-ULTRA5` | ARRI Pin-Lock | 75 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://smallhd.com/products/ultra-5) |
| `VD-SHD-ULTRA7B6` | SmallHD Ultra 7 w/ Built-In Bolt 6 RX | SmallHD | `MON-ULTRA7-RX` | V-Mount / 1/4-20 | 145 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://smallhd.com/products/ultra-7) |
| `VD-SONY-BVMHX310` | Sony BVM-HX310 31in 4K HDR Mastering Monitor | Sony | `BVM-HX310` | Rolling Cart / VESA | 480 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://pro.sony/en_GB/products/broadcastpromonitors/bvm-hx310) |
| `VD-SONY-PVMX2400` | Sony PVM-X2400 24in 4K HDR Trimaster Monitor | Sony | `PVM-X2400` | C-Stand / VESA | 195 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://pro.sony/en_GB/products/broadcastpromonitors/pvm-x2400) |
| `VD-TER-BOLT6-LT750` | Teradek Bolt 6 LT 750 TX/RX Wireless Kit | Teradek | `10-2205` | Gold/V-Mount / 1/4-20 | 165 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://teradek.com/pages/bolt-6) |
| `VD-TER-BOLT6-XT1500` | Teradek Bolt 6 XT 1500 Tx/Rx Kit | Teradek | `10-2222` | 1/4"-20 / V-Lock pass-through | 115 | 3 roles | Verified | [Spec](https://teradek.com/pages/bolt-6) |

## Lighting (66 SKUs)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Link |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `LT-ALD-ALLIN2` | Aladdin ALL-IN 2 RGBWW Flexible LED Panel | Aladdin | `ALD-AI2` | 30x60cm Flex / Frame | 68 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://aladdin-lights.com/all-in2/) |
| `LT-ALD-BIFLEX2` | Aladdin BI-FLEX 2 Bi-Color Flexible LED Mat | Aladdin | `ALD-BF2` | 30x60cm Flex / X-Bend | 58 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://aladdin-lights.com/bi-flex2/) |
| `LT-ALD-FABRIC4` | Aladdin BI-FABRIC 4 120x60cm Flexible LED Mat | Aladdin | `ALD-BF4` | 4x2ft Fabric Frame | 115 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://aladdin-lights.com/bi-fabric4/) |
| `LT-APU-100D` | Aputure Amaran 100d S Small COB | Aputure | `APA0230A10` | Bowens | 25 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.aputure.com/products/amaran-100d-s/) |
| `LT-APU-F21C` | Aputure Amaran F21c RGBWW Flex Mat (30x60) | Aputure | `APA0216A10` | Baby 16mm X-Frame / Velcro | 42 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.aputure.com/products/amaran-f21c/) |
| `LT-APU-F22C` | Aputure Amaran F22c RGBWW Flex Mat (60x60) | Aputure | `APA0218A10` | Baby 16mm X-Frame / Velcro | 65 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.aputure.com/products/amaran-f22c/) |
| `LT-APU-LS1200DPRO` | Aputure LS 1200d Pro Daylight COB | Aputure | `APU-LS1200DPRO` | Bowens / Junior 28mm | 145 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.aputure.com/products/ls-1200d-pro/) |
| `LT-APU-LS300X` | Aputure LS 300x Bi-Color COB | Aputure | `APU-LS300X` | Bowens | 48 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.aputure.com/products/ls-300x/) |
| `LT-APU-LS600DPRO` | Aputure LS 600d Pro Daylight COB | Aputure | `APU-LS600DPRO` | Bowens / Junior 28mm | 95 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.aputure.com/products/ls-600d-pro/) |
| `LT-APU-STORM1200X` | Aputure STORM 1200x Bi-Color BLAIR COB | Aputure | `APU-STORM1200X` | ProLock Bowens / Junior 28mm | 155 | 3 roles | Verified | [Spec](https://www.aputure.com/products/storm-1200x/) |
| `LT-APU-XT26` | Aputure Electro Storm XT26 (2600W) | Aputure | `APU-XT26` | Electronic A-Mount / Junior 28mm | 250 | 3 roles | Verified | [Spec](https://www.aputure.com/products/electro-storm-xt26/) |
| `LT-ARRI-M18` | ARRI M18 HMI Lamphead w/ EB MAX 1.8 Ballast | ARRI | `L0.0014843` | Junior 28mm Spigot | 165 | 4 roles | Verified | [Spec](https://www.arri.com/en/lighting/daylight/m-series/m18) |
| `LT-ARRI-M40` | ARRI M40 HMI Lamphead w/ High-Speed Ballast | ARRI | `L0.0005167` | Junior 28mm | 295 | 3 roles | Verified | [Spec](https://www.arri.com/en/lighting/daylight/m-series/m40) |
| `LT-ARRI-M90` | ARRI M90 HMI Lamphead w/ 9kW/6kW Ballast | ARRI | `L0.0005212` | Junior 28mm | 480 | 3 roles | Verified | [Spec](https://www.arri.com/en/lighting/daylight/m-series/m90) |
| `LT-ARRI-ORBITER` | ARRI Orbiter LED Fixture | ARRI | `L0.0033560` | Junior 28mm / QLM Optics | 115 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/lighting/led/orbiter) |
| `LT-ARRI-S120C` | ARRI SkyPanel S120-C 4x1 RGBWW Soft LED | ARRI | `L0.0014820` | Junior 28mm | 165 | 3 roles | Verified | [Spec](https://www.arri.com/en/lighting/led/skypanel/s120-c) |
| `LT-ARRI-S30C` | ARRI SkyPanel S30-C 1x1 RGBWW Soft LED | ARRI | `L0.0007065` | Baby 16mm | 75 | 3 roles | Verified | [Spec](https://www.arri.com/en/lighting/led/skypanel/s30-c) |
| `LT-ARRI-S60C` | ARRI SkyPanel S60-C 2x1 Soft LED | ARRI | `L0.0007067` | Junior 28mm Spigot | 120 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/lighting/led/skypanel/s60-c) |
| `LT-ARRI-SKYPANELX21` | ARRI SkyPanel X21 IP66 Modular LED | ARRI | `L0.0046250` | Junior 28mm / Quicklock | 165 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.arri.com/en/lighting/led/skypanel-x) |
| `LT-AST-HELIOS-FP2` | Astera Helios Tube FP2 (Short 0.5m) | Astera | `FP2` | 3/8" / Tube Holder | 28 | 3 roles | Verified | [Spec](https://astera-led.com/helios/) |
| `LT-AST-HYDRA4` | Astera HydraPanel 4-Light IP65 Pixel Kit | Astera | `FP6-SET` | Baby / Magnetic | 98 | 2 roles | Verified | [Spec](https://astera-led.com/hydrapanel/) |
| `LT-AST-HYPERION-FP3` | Astera Hyperion Tube FP3 (Extra-Long 2m) | Astera | `FP3` | 3/8" / Dual Holders | 58 | 3 roles | Verified | [Spec](https://astera-led.com/hyperion/) |
| `LT-AST-NYX8` | Astera NYX Bulb 8-Light Charging Case Kit | Astera | `FP5-SET` | E27 / B22 / PowerBank | 78 | 2 roles | Verified | [Spec](https://astera-led.com/nyx/) |
| `LT-AST-TITAN-FP1` | Astera Titan Tube FP1 (Long 1m) | Astera | `FP1` | 3/8" / Tube Holder | 35 | 3 roles | Verified | [Spec](https://astera-led.com/titan/) |
| `LT-AST-TITAN-KIT8` | Astera Titan Tube FP1 8-Tube Charging Kit | Astera | `FP1-SET` | Charging Flightcase (8x FP1) | 210 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://astera-led.com/titan/) |
| `LT-CPK-AROLLAMP` | Claypaky Arolla Profile MP LED Moving Head | Claypaky | `CL3033` | Omega Clamp / Truss | 125 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.claypaky.it/en/products/arolla-profile-mp) |
| `LT-CPK-MINIBAQUA` | Claypaky Mini-B Aqua IP66 Moving Wash | Claypaky | `CL3040` | Omega Clamp / IP66 | 62 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.claypaky.it/en/products/mini-b-aqua) |
| `LT-CPK-SHARPYPLUS` | Claypaky Sharpy Plus Hybrid Moving Head | Claypaky | `CL3001` | Omega Clamp / Truss | 95 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.claypaky.it/en/products/sharpy-plus) |
| `LT-CRS-VORTEX24` | Creamsource Vortex24 Large Soft/Hard RGBW Panel | Creamsource | `K-CSV24` | Junior Pin / IP65 | 320 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.creamsource.com/products/vortex24/) |
| `LT-CRS-VORTEX4` | Creamsource Vortex4 IP65 1x1 RGBW LED Panel | Creamsource | `K-CSV4-ESS` | Junior Pin / IP65 | 98 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.creamsource.com/products/vortex4/) |
| `LT-CRS-VORTEX8` | Creamsource Vortex8 IP65 2x1 Soft LED | Creamsource | `K-CSV8-001` | Junior 28mm Spigot | 135 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://creamsource.com/product/vortex8/) |
| `LT-DDO-DLED4BI` | Dedolight DLED4.1 Bi-Color Focusing LED Master Kit | Dedolight | `DLED4.1-BI-K` | Baby Pin | 65 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.dedolight.com/products/LED-lights/dled4-bi-color) |
| `LT-DDO-DLED7KIT` | Dedolight DLED7 Bi-Color 3-Head Location Kit | Dedolight | `DLED7-BI-3KIT` | Baby 16mm | 125 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.dedolight.com/products/dled7) |
| `LT-DDO-DLED9BI` | Dedolight DLED9 Bi-Color Focusing Fresnel LED | Dedolight | `DLED9-BI` | Baby Pin | 58 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.dedolight.com/products/LED-lights/dled9-bi-color) |
| `LT-ETC-S4LED3` | ETC Source Four LED Series 3 Lustr X8 | ETC | `S4LED3-LUSTRX8` | C-Clamp / Junior 28mm | 52 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.etcconnect.com/Products/Lighting-Fixtures/Source-Four-LED-Series-3/) |
| `LT-KINO-CELEB450Q` | Kino Flo Celeb 450Q LED DMX Softlight | Kino Flo | `CEL-450Q-120U` | Center Mount / Junior | 115 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://kinoflo.com/celeb-450q/) |
| `LT-KINO-FREESTYLE31` | Kino Flo FreeStyle 31 LED DMX Kit | Kino Flo | `SYS-F31-120` | Baby 16mm Center Mount | 75 | 3 roles | Verified | [Spec](https://kinoflo.com/freestyle-31/) |
| `LT-KINO-FST44` | Kino Flo FreeStyle T44 LED Tube 4-Bank Kit | Kino Flo | `FST-T44-K` | Twist-Lock / Center | 88 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://kinoflo.com/freestyle-t44-t24/) |
| `LT-LP-ASTRA6X` | Litepanels Astra 6X Bi-Color 1x1 LED Panel | Litepanels | `935-2001` | Baby Pin / V-Mount | 58 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.litepanels.com/en/products/astra-6x-bi-color/) |
| `LT-LP-GEM1X1HARD` | Litepanels Gemini 1x1 Hard RGBWW LED Panel | Litepanels | `945-2301` | Baby Pin / DMX | 95 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.litepanels.com/en/products/gemini-1x1-hard/) |
| `LT-LP-GEMINI2X1HARD` | Litepanels Gemini 2x1 Hard RGBWW LED | Litepanels | `945-2301` | Junior 28mm Spigot | 115 | 3 roles | Verified | [Spec](https://www.litepanels.com/en/products/gemini-2x1-hard/) |
| `LT-LTG-LM2L` | LiteGear LiteMat Spectrum 2L | LiteGear | `LM-SPEC-2L` | Baby 16mm / Snapbag | 58 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.litegear.com/product/litemat-spectrum/) |
| `LT-LTG-LMSPEC4` | LiteGear LiteMat Spectrum 4 2x4ft RGBWW Kit | LiteGear | `LM-SPEC-4-KIT` | Kino Mount / Baby Pin | 145 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.litegear.com/product/litemat-spectrum/) |
| `LT-LTG-LTILE8` | LiteGear LiteTile Plus 8 4x4ft Foldable LED Mat | LiteGear | `LT-PLUS-8-KIT` | Grommet / Frame | 185 | 3 roles | Verified | [Spec](https://www.litegear.com/product/litetile-plus/) |
| `LT-MART-MACAURAPXL` | Martin MAC Aura PXL Wash Fixture | Martin | `90231500` | Omega Clamp / Truss | 48 | 3 roles | Verified | [Spec](https://www.martin.com/en/products/mac-aura-pxl) |
| `LT-MART-MACONE` | Martin MAC One Compact Beam/Wash/Eye-Candy Fixture | Martin | `90251010` | Omega Clamp / Truss | 48 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.martin.com/en/products/mac-one) |
| `LT-MART-MACULTRA` | Martin MAC Ultra Performance Moving Head | Martin | `90250000` | Omega Clamp / Truss | 220 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.martin.com/en/products/mac-ultra-performance) |
| `LT-NAN-FORZA500B2` | Nanlite Forza 500B II Bi-Color COB | Nanlite | `FORZA500BII` | Bowens | 110 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.nanlite.com/product/forza-500b-ii) |
| `LT-NAN-FORZA60C` | Nanlite Forza 60C RGBLAC LED Spotlight Kit | Nanlite | `FORZA60C` | FM / Bowens Adapter | 32 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.nanlite.com/product?name=Forza-60C) |
| `LT-NAN-PAVO30X4` | Nanlite PavoTube II 30X 4ft RGBWW 4-Light Kit | Nanlite | `PTII30X-4KIT` | T12 Clips / 1/4-20 | 125 | 5 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.nanlite.com/product?name=PavoTube-II-30X) |
| `LT-NLX-EVOKE1200B` | Nanlux Evoke 1200B Bi-Color LED COB | Nanlux | `NLX-EV1200B` | Junior 28mm / NL | 165 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.nanlux.com/product/evoke-1200b) |
| `LT-NLX-EVOKE2400B` | Nanlux Evoke 2400B IP55 Bi-Color LED COB | Nanlux | `NLX-EV2400B` | Junior 28mm / NL | 295 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.nanlux.com/product/evoke-2400b) |
| `LT-NLX-EVOKE900C` | Nanlux Evoke 900C 940W RGBLAC LED Spotlight | Nanlux | `EVOKE900C` | NL Mount / IP55 | 185 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.nanlux.com/product?name=Evoke-900C) |
| `LT-OSR-CP72` | Osram CP/72 2000W GY16 Tungsten Fresnel Lamp | Osram | `54572` | GY16 Bipost | 16 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.osram.com/ecat/Studio%20halogen%20lamps-Entertainment/com/en/GPS01_1028571/) |
| `LT-OSR-HMI1800` | Osram HMI 1800W/SE XS G22 Lamp | Osram | `54210` | G22 Single-Ended | 38 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.osram.com/ecat/HMI%201800%20W-SE-Metal%20halide%20lamps%20with%20one%20base-Entertainment/com/en/GPS01_1028571/) |
| `LT-OSR-HMI18000` | Osram HMI 18000W/SE G38 Metal Halide Lamp | Osram | `54316` | G38 Single-Ended | 145 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.osram.com/ecat/HMI%2018000%20W-SE-Metal%20halide%20lamps%20with%20one%20base-Entertainment/com/en/GPS01_1028571/) |
| `LT-OSR-HMI4000` | Osram HMI 4000W/SE XS G38 Lamp | Osram | `54073` | G38 Single-Ended | 52 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.osram.com/ecat/HMI%204000%20W-SE-Metal%20halide%20lamps%20with%20one%20base-Entertainment/com/en/GPS01_1028571/) |
| `LT-OSR-HPL750` | Osram HPL 750W 230V Halogen Lamp (Source Four) | Osram | `54596` | HPL Integral Heatsink | 12 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.osram.com/ecat/HPL-Halogen%20lamps%20for%20the%20entertainment%20industry-Entertainment/com/en/GPS01_1028571/) |
| `LT-OSR-SIRIUS440` | Osram SIRIUS HRI 440W X8 Moving-Head Lamp | Osram | `54710` | Reflector Arc | 34 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.osram.com/ecat/SIRIUS%20HRI-High-pressure%20discharge%20lamps-Entertainment/com/en/GPS01_1028571/) |
| `LT-ROBE-FORTE` | Robe FORTE High-Output LED Moving Profile | Robe | `RB-100510` | Omega Clamp / Truss | 195 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.robe.cz/forte) |
| `LT-ROBE-MEGAPOINTE` | Robe MegaPointe Multi-Purpose Moving Light | Robe | `RB-100290` | Omega Clamp / Truss | 115 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.robe.cz/megapointe) |
| `LT-ROBE-SPIIDER` | Robe Spiider LED WashBeam | Robe | `10010530` | Omega Clamp / Truss | 52 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.robe.cz/spiider) |
| `LT-ROS-DMGMAXI` | Rosco DMG MAXI Switch 2x1 Bi-Color LED | Rosco | `ROS-DMG-MAXI` | Junior 28mm | 115 | 3 roles | Verified | [Spec](https://us.rosco.com/en/product/dmg-maxi) |
| `LT-USH-DWE650` | USHIO DWE 650W PAR36 Blinder Lamp | USHIO | `1000284` | PAR36 Screw Terminal | 12 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.ushio.com/product/par-36-stage-and-studio-lamps/) |
| `LT-USH-HPL575` | USHIO HPL 575W/230V Long-Life Source Four Lamp | USHIO | `1000682` | HPL Integral Heatsink | 10 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.ushio.com/product/hpl-halogen-lamps/) |
| `LT-USH-UMI4000` | USHIO UMI-4000W/SE Single-Ended HMI Lamp | USHIO | `5001168` | G38 Single-Ended | 48 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.ushio.com/product/umi-metal-halide-lamps/) |

## Lighting Control & Modifiers (21 SKUs)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Link |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `LC-APU-LDOME3` | Aputure Light Dome III Quick-Setup Softbox | Aputure | `APA0238A10` | Bowens Mount | 18 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.aputure.com/products/light-dome-iii/) |
| `LC-APU-SPOTMAX36` | Aputure Spotlight Max 36deg Projection Kit | Aputure | `APA0244A10` | Bowens Mount | 48 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.aputure.com/products/spotlight-max/) |
| `LC-CHM-OCTA5` | Chimera OctaPlus 5ft Modular Softbank | Chimera | `CHM-1255` | Video Pro Speed Ring | 34 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://chimeralighting.com/product/octaplus-5-lightbank/) |
| `LC-CHM-PANCAKE` | Chimera Large Pancake Lantern (5ft) | Chimera | `1885` | Speed Ring | 38 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://chimeralighting.com/product/large-pancake-lantern/) |
| `LC-CHM-S60BANK` | Chimera Lightbank & Diffuser Kit for S60-C | Chimera | `CHM-1565` | S60 Rail Slide | 26 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://chimeralighting.com/product/lightbank-for-arri-skypanel-s60/) |
| `LC-DOP-SBS60` | DoPchoice Snapbag Softbox for SkyPanel S60 | DoPchoice | `DOP-SBS60` | S60 Rail Slide | 24 | 2 roles | Verified | [Spec](https://www.dopchoice.com/product/snapbag-for-arri-skypanel-s60/) |
| `LC-DOP-SBVORTEX8` | DoPchoice Snapbag + 40deg Snapgrid for Vortex8 | DoPchoice | `SBV8-SG40` | Rabbit-Ears / Direct | 42 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.dopchoice.com/products/snapbag-for-vortex8/) |
| `LC-DOP-SGS60` | DoPchoice 40deg Snapgrid for SkyPanel S60 | DoPchoice | `DOP-SGS6040` | Hook & Loop | 18 | Atomic | Verified | [Spec](https://www.dopchoice.com/product/snapgrid-40-for-arri-skypanel-s60-snapbag/) |
| `LC-ETC-NOMADPUCK` | ETC Nomad Puck Lighting Controller Kit | ETC | `ETC-PUCK-6K` | USB / sACN / Art-Net | 95 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.etcconnect.com/Products/Consoles/Eos-Family/ETCnomad-ETCnomad-Puck/) |
| `LC-LUM-AURORA` | LumenRadio Aurora Single-Universe CRMX Transceiver | LumenRadio | `800-8102` | 5-Pin XLR / Mount | 32 | 2 roles | Verified | [Spec](https://lumenradio.com/products/aurora/) |
| `LC-LUM-LUNA` | LumenRadio Luna Compact CRMX Transceiver | LumenRadio | `800-8101` | 5-Pin XLR / Clamp | 24 | Atomic | Verified | [Spec](https://lumenradio.com/products/luna/) |
| `LC-LUM-STARDUST` | LumenRadio Stardust 8-Universe CRMX | LumenRadio | `800-8108` | Baby 16mm / Truss Clamp | 45 | 3 roles | Verified | [Spec](https://lumenradio.com/products/stardust/) |
| `LC-MA-CMDWING` | MA Lighting grandMA3 Command Wing | MA Lighting | `4010514` | USB-C / Flightcase | 185 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.malighting.com/product/grandma3-command-wing-4010514/) |
| `LC-MA-GMA3-LIGHT` | MA Lighting grandMA3 Light Console | MA Lighting | `4010506` | Touring Flightcase | 450 | 3 roles | Verified | [Spec](https://www.malighting.com/product/grandma3-light-4010506/) |
| `LC-MA-GMA3FULL` | MA Lighting grandMA3 full-size Lighting Console | MA Lighting | `4010501` | Touring Console | 650 | 3 roles | Verified | [Spec](https://www.malighting.com/product/grandma3-full-size-4010501/) |
| `LC-RAT-AKSPLUS` | RatPac AKS+ CRMX Wireless DMX Transmitter & Router | RatPac | `RP-AKS-PLUS` | 5-Pin XLR / Wi-Fi | 48 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://ratpaccontrols.com/products/aks-plus/) |
| `LC-RAT-CINT2` | RatPac Cintenna 2 Wireless DMX Receiver | RatPac | `RP-CINT2` | 5-Pin Male XLR | 16 | Atomic | Verified | [Spec](https://ratpaccontrols.com/products/cintenna-2/) |
| `LC-RAT-SATELLITE` | RatPac Satellite Wireless CRMX Transmitter | RatPac | `RAT-SAT-CRMX` | Baby Pin / V-Mount | 38 | Atomic | Verified | [Spec](https://ratpaccontrols.com/product/satellite/) |
| `LC-SWI-XMT350` | Swisson XMT-350 Handheld RDM & DMX Tester | Swisson | `XMT-350` | 5-Pin XLR / Handheld | 22 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.swisson.com/en/products/xmt-350/) |
| `LC-SWI-XND4` | Swisson XND-4 4-Port Art-Net/sACN DMX Node | Swisson | `XND-4-5P` | Truss / 1RU / PoE | 32 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.swisson.com/en/products/xnd-4/) |
| `LC-SWI-XSP5B` | Swisson XSP-5B 5-Way RDM/DMX Splitter | Swisson | `SWI-XSP5B` | Truss Clamp / 5-Pin | 24 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.swisson.com/en/products/dmx-splitters/xsp-5b/) |

## Grip & Support (30 SKUs)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Link |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `GR-AVG-A1035CS` | Avenger A1035CS Steel Combo Stand (3.5m) | Avenger | `A1035CS` | Junior 28mm + Baby 16mm | 15 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.manfrotto.com/global/avenger-combo-steel-stand-35-a1035cs/) |
| `GR-AVG-A2030D` | Avenger A2030DKIT 40" C-Stand Kit | Avenger | `A2030DKIT` | Baby 16mm + D200 Grip Head | 10 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.manfrotto.com/global/avenger-c-stand-kit-30-with-detachable-base-a2030dkit/) |
| `GR-AVG-B7038-LJ` | Avenger B7038 Long John Silver Junior Stand | Avenger | `B7038` | Junior 28mm Receiver | 60 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.manfrotto.com/global/avenger/) |
| `GR-AVG-D600` | Avenger D600 Mini Boom Arm (117-212cm) | Avenger | `D600` | Junior / Baby | 14 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.manfrotto.com/global/avenger-mini-boom-d600/) |
| `GR-INOV-APOLLO40` | Inovativ Apollo 40 Heavy-Duty Equipment Cart | Inovativ | `501-040` | Heavy Utility Cart | 95 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.inovativ.com/product/apollo-40/) |
| `GR-INOV-ECHO36` | Inovativ Echo 36 Camera / DIT Cart | Inovativ | `501-636` | Rolling Cart (10" pneumatic) | 70 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.inovativ.com/products/echo-36) |
| `GR-INOV-VOY36` | Inovativ Voyager 36 EVO Collapsible DIT Cart | Inovativ | `501-236` | Collapsible Cart | 75 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.inovativ.com/product/voyager-36-evo/) |
| `GR-KPO-CSTAND40` | Kupo 40in Master C-Stand w/ Turtle Base & Grip Arm | Kupo | `CT-40MK` | Baby 5/8in / Grip | 10 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://kupogrip.com/kupo-40-master-c-stand-w-turtle-base-kit-silver/) |
| `GR-KPO-KCP700` | Kupo KCP-700 Super Convi Clamp | Kupo | `KCP-700` | Hex Socket / 5/8in | 4 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://kupogrip.com/products/convi-clamp/) |
| `GR-KPO-SW10B` | Kupo SW-10B 10kg Saddle Sandbag | Kupo | `SW-10B` | Saddlebag | 3 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://kupogrip.com/products/sandbag/) |
| `GR-MAG-GEMINISR` | Magliner Gemini Sr. Convertible Hand Truck | Magliner | `GMK81UA4` | 2-to-4 Wheel | 22 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.magliner.com/product/convertible-hand-trucks/gemini-sr) |
| `GR-MAG-JUNIOR` | Magliner Junior Modified Film Production Cart | Magliner | `MAG-JR-MOD` | Rolling Cart | 36 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.magliner.com/carts) |
| `GR-MAG-SENIOR` | Magliner Senior Modified Camera/DIT Cart | Magliner | `MAG-SR-MOD` | Rolling Cart | 42 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.magliner.com/carts) |
| `GR-MAN-007BSU` | Manfrotto 007BSU Cine Steel Stand | Manfrotto | `007BSU` | Baby 16mm Stud (5/8") | 9 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.manfrotto.com/global/black-chrome-plated-3-section-steel-stand-007bsu/) |
| `GR-MAN-032B` | Manfrotto 032B Autopole (2.1m-3.7m) | Manfrotto | `032B` | Friction Tension Pole | 8 | Atomic | Verified | [Spec](https://www.manfrotto.com/global/autopole-black-extends-from-210cm-to-370cm-032b/) |
| `GR-MAN-035` | Manfrotto 035 Super Clamp w/ 036 Stud | Manfrotto | `035RL` | 16mm Hex Receiver + Stud | 4 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.manfrotto.com/global/035-super-clamp-without-stud-includes-035wdg-wedge-035/) |
| `GR-MAN-087NW` | Manfrotto 087NW Crank Wind-Up Stand | Manfrotto | `087NW` | Junior 28mm + Baby 16mm | 28 | Atomic | Verified | [Spec](https://www.manfrotto.com/global/steel-wind-up-stand-w-safety-release-cable-087nw/) |
| `GR-MAN-1004BAC` | Manfrotto 1004BAC Master Stand (LW) | Manfrotto | `1004BAC` | Baby 16mm Stud (5/8") | 6 | Atomic | Verified | [Spec](https://www.manfrotto.com/global/photo-master-stand-air-cushioned-1004bac/) |
| `GR-MAN-143` | Manfrotto 143 Magic Arm Kit w/ Super Clamp | Manfrotto | `143` | 5/8in Spigot | 10 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.manfrotto.com/global/magic-arm-kit-with-bracket-camera-and-super-clamp-143/) |
| `GR-MSE-12X12` | Matthews 12x12 Butterfly Frame & Rag Kit | Matthews | `MSE-12X12-KIT` | Junior Ears | 95 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.msegrip.com/collections/overhead-frames-and-rags) |
| `GR-MSE-20X20` | Matthews 20x20 Overhead Frame & Rag Kit | Matthews | `MSE-20X20-KIT` | Junior Ears | 165 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.msegrip.com/collections/overhead-frames-and-rags) |
| `GR-MSE-4X4FLOP4` | Matthews 4x4 Floppy Solid Flag (4-Pack) | Matthews | `MSE-169062-4` | Baby 16mm / Pin | 32 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.msegrip.com/products/flags-and-cutters) |
| `GR-MSE-8X8-FRAME` | Matthews 8x8 Overhead Frame & Rag Kit | Matthews | `MSE-8X8-KIT` | Junior 28mm Ears | 48 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.msegrip.com/collections/overhead-frames-and-rags) |
| `GR-MSE-APBX-FAM` | Matthews Apple Box Family Set (4-Piece) | Matthews | `MSE-389000` | Wood Box Set | 12 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.msegrip.com/products/apple-boxes) |
| `GR-MSE-CSTAND40` | Matthews 40in C-Stand w/ Turtle Base & Arm | Matthews | `MSE-756040` | Baby 16mm | 12 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.msegrip.com/products/c-stands) |
| `GR-MSE-MATTH2` | Matthews Matthellini 2in End-Jaw Clamp | Matthews | `MSE-420120` | Baby 16mm Pin | 6 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.msegrip.com/products/matthellini-clamps) |
| `GR-MSE-MENACE` | Matthews Menace Arm Speedrail Rigging Kit | Matthews | `MSE-MENACE-KIT` | 1-1/4in Speedrail | 45 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.msegrip.com/products/menace-arm-kit) |
| `GR-MSE-MOMBO` | Matthews Mombo Combo Hi-Hi Roller Stand | Matthews | `MSE-387489` | Junior 28mm / 4.5in | 34 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.msegrip.com/products/mombo-combo) |
| `GRP-AVN-A5036CS` | Avenger A5036CS Heavy Roller Stand | Avenger | `A5036CS` | Junior 28mm + Braking Casters | 20 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.manfrotto.com/global/avenger-36-roller-stand-with-folding-base-a5036cs/) |
| `GRP-MAN-420B` | Manfrotto 420B Combi Boom Stand | Manfrotto | `420B` | Baby 16mm Stud | 12 | 3 roles | Verified | [Spec](https://www.manfrotto.com/global/combi-boom-stand-black-aluminium-with-sandbag-420b/) |

## Power & Distribution (13 SKUs)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Link |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `CAT-DOM-PLB40` | Dometic PLB40 40Ah Portable Lithium Battery | Dometic | `9600012878` | 12V Anderson / USB | 22 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.dometic.com/en-us/outdoor/power-and-control/portable-batteries/dometic-plb40-189681) |
| `PW-BEB-CUBE1200` | Bebob Cube 1200 Multi-Voltage Floor Battery | Bebob | `CUBE1200` | 48V / 24V / 12V XLR | 72 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://bebob.de/en/cube1200.html) |
| `PW-ECF-DELTA2MAX` | EcoFlow DELTA 2 Max 2kWh Power Station | EcoFlow | `EFD350-EU` | AC / USB-C / 12V | 58 | 2 roles | Verified | [Spec](https://www.ecoflow.com/us/delta-2-max-portable-power-station) |
| `PW-ECF-DELTAPRO3` | EcoFlow DELTA Pro 3 4kWh Portable Power Station | EcoFlow | `EF-DP3-4096` | AC / TT-30 / EV | 125 | 2 roles | Verified | [Spec](https://www.ecoflow.com/us/delta-pro-3-portable-power-station) |
| `PW-ETC-SMARTPACK` | ETC SmartPack 12x10A Touring Dimmer | ETC | `SP12-10-EU` | 19in Rack / Socapex | 68 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.etcconnect.com/Products/Power-Controls/Portable-Dimming/SmartPack/) |
| `PW-IGD-LINK` | Instagrid LINK Intelligent Multi-Pack Splitter | Instagrid | `IG-LINK-230` | 16A CEE / PowerCON | 28 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://instagrid.co/en-eu/products/instagrid-link) |
| `PW-IGD-ONEMAX` | Instagrid ONE Max 230V Portable Power | Instagrid | `IG-ONE-MAX-230` | Schuko / 16A CEE | 95 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://instagrid.co/en-eu/products/instagrid-one) |
| `PW-IGD-ONERACK` | Instagrid ONE Max 120V/230V Dual-Pack Kit | Instagrid | `IG-ONE-DUAL` | Schuko / 16A CEE | 175 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://instagrid.co/en-eu/products/instagrid-one) |
| `PW-LEX-32ALUNCH` | LEX 32A 3-Phase Lunchbox Distro | LEX Products | `LB32-3P-E` | 32A CEE 5-Pin | 42 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.lexproducts.com/products/lunchbox-portable-power-distribution) |
| `PW-LEX-63ADISTRO` | LEX 63A 3-Phase Power Distro Box | LEX Products | `DB63-3P-EU` | 63A CEE 5-Pin | 75 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.lexproducts.com/products/portable-power-distribution-boxes) |
| `PW-LEX-SOCA30M` | LEX 19-Pin Socapex 30m Multicore Cable | LEX Products | `SC30M-19P` | 19-Pin Socapex | 22 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.lexproducts.com/products/cable-assemblies) |
| `PW-LEX-SOCABRK` | LEX Socapex 6-Way True1 Breakout Fan | LEX Products | `BO-SOCA-T1` | 19-Pin to 6x True1 | 14 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.lexproducts.com/products/breakouts) |
| `PW-LEX-T1-20M` | PowerCON TRUE1 20m Feeder Cable | LEX Products | `PC-T1-20M` | powerCON TRUE1 | 8 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.lexproducts.com/products/cable-assemblies) |

## Audio (37 SKUs)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Link |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `AU-AMB-QP5130` | Ambient QP5130 QuickPole Carbon Boom (5m) | Ambient | `AMB-QP5130` | 3/8in Thread | 24 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://ambient.de/en/product/quickpole-series-5) |
| `AU-DPA-4017B` | DPA 4017B Supercardioid Shotgun Microphone | DPA | `4017B` | XLR 48V / 19mm | 62 | Atomic | Verified | [Spec](https://www.dpamicrophones.com/shotgun/4017-shotgun-microphone) |
| `AU-DPA-4060KIT` | DPA 4060 CORE Subminiature Lavalier Kit | DPA | `4060-OC-C-B00` | MicroDot (TA5/LEMO adapters) | 24 | 3 roles | Verified | [Spec](https://www.dpamicrophones.com/lavalier/4060-series-miniature-omnidirectional-microphone) |
| `AU-DPA-4099KIT` | DPA 4099 CORE Instrument Mic Touring Kit (4x) | DPA | `4099-DC-1-101-K` | Clip Mounts / MicroDot | 95 | 5 roles | Verified | [Spec](https://www.dpamicrophones.com/instrument/4099-core) |
| `AU-DTY-SMIC3` | Deity S-Mic 3 Broadcast Shotgun Microphone | Deity | `DITY-SMIC3` | XLR 48V / 19mm | 24 | Atomic | Verified | [Spec](https://deitymic.com/products/s-mic-3/) |
| `AU-DTY-THEOSKIT` | Deity Theos Digital UHF Wireless Mic Kit (2TX + 1RX) | Deity | `DITY-THEOS-KIT` | Dual-Ch Slot / 3.5mm | 55 | 4 roles | Verified | [Spec](https://deitymic.com/products/theos-digital-wireless/) |
| `AU-LAC-K2` | L-Acoustics K2 WST Line Source Element | L-Acoustics | `LA-K2` | Rigging Frame / SpeakON | 165 | 2 roles | Verified | [Spec](https://www.l-acoustics.com/products/k2/) |
| `AU-LAC-KS28` | L-Acoustics KS28 Flyable Reference Subwoofer | L-Acoustics | `LA-KS28` | Floor / Rigging Bumper | 145 | 2 roles | Verified | [Spec](https://www.l-acoustics.com/products/ks28/) |
| `AU-LAC-X12` | L-Acoustics X12 Coaxial Loudspeaker (Pair) | L-Acoustics | `LAC-X12-PR` | Pole / Rigging Yoke | 165 | 2 roles | Verified | [Spec](https://www.l-acoustics.com/products/x12/) |
| `AU-LEC-DBSMD` | Lectrosonics DBSMD Dual-AA Digital Transmitter | Lectrosonics | `LEC-DBSMD` | TA5M / Beltclip | 48 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.lectrosonics.com/dbsmd-digital-bodypack-transmitter.html) |
| `AU-LEC-DCR822` | Lectrosonics DCR822 Dual-Channel Digital Receiver | Lectrosonics | `DCR822` | Dual TA3 / Slot | 95 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.lectrosonics.com/dcr822-receiver.html) |
| `AU-LEC-DSQD` | Lectrosonics DSQD 4-Channel Digital Receiver | Lectrosonics | `DSQD` | Superslot / Sound Bag | 115 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.lectrosonics.com/dsqd-digital-slot-receiver.html) |
| `AU-QSC-K122` | QSC K12.2 2000W Powered PA Speaker (Pair) | QSC | `QSC-K122-PR` | 35mm Pole / Floor | 98 | 3 roles | Verified | [Spec](https://www.qsc.com/products-solutions/loudspeakers/portable/powered/portable-pa/k2-series/k122/) |
| `AU-QSC-KS118` | QSC KS118 Active 18in 3600W Subwoofer | QSC | `KS118` | M20 Pole / Casters | 68 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.qsc.com/solutions-products/loudspeakers/portable/powered/ks-series/ks118/) |
| `AU-QSC-TM30PRO` | QSC TouchMix-30 Pro 32-Channel Digital Mixer | QSC | `TM-30-PRO` | Tabletop / 10in Touch | 85 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.qsc.com/solutions-products/mixers/digital-mixers/touchmix-series/touchmix-30-pro/) |
| `AU-RYC-CYCLONE` | Rycote Cyclone Medium Windshield & Blimp Kit | Rycote | `RYC-089102` | 3/8in Pistol Grip | 22 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://rycote.com/product/cyclone-kit/) |
| `AU-RYC-NS4DB` | Rycote Nano-Shield Kit NS4-DB Compact Windshield | Rycote | `086003` | 3/8in Boom Thread | 28 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://rycote.com/microphone-windshield-shock-mount/nano-shield-system/) |
| `AU-RYC-SSHIELDM` | Rycote Super-Shield Kit Medium (Windjammer + Blimp) | Rycote | `010323` | 3/8in Boom Thread | 26 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://rycote.com/microphone-windshield-shock-mount/super-shield-system/) |
| `AU-SCH-CMC6MK4` | Schoeps CMC6 + MK4 Cardioid Studio Boom Mic | Schoeps | `CMC6-MK4` | XLR 48V / 20mm | 48 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://schoeps.de/en/products/colette/colette-sets/cmc-6-mk-4.html) |
| `AU-SCH-CMIT5U` | Schoeps CMIT 5U Supercardioid Shotgun Mic | Schoeps | `SCH-CMIT5U` | XLR-3 / 48V | 45 | Atomic | Verified | [Spec](https://schoeps.de/en/products/shotgun-microphones/cmit-series/cmit-5.html) |
| `AU-SCH-MK41` | Schoeps CMC6 / MK41 Indoor Hypercardioid Kit | Schoeps | `SCH-CMC6-MK41` | XLR-3 / 48V | 42 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://schoeps.de/en/products/colette/capsules/hypercardioid/mk-41.html) |
| `AU-SD-833` | Sound Devices 833 Mixer-Recorder | Sound Devices | `SD-833` | Sound Bag (TA3/XLR) | 125 | 2 roles | Verified | [Spec](https://www.sounddevices.com/product/833/) |
| `AU-SD-888` | Sound Devices 888 Portable Mixer-Recorder | Sound Devices | `SD-888` | Sound Bag / Cart (Dante) | 165 | 2 roles | Verified | [Spec](https://www.sounddevices.com/product/888/) |
| `AU-SD-SCORPIO` | Sound Devices Scorpio 16-Channel Mixer-Recorder | Sound Devices | `SCORPIO` | Sound Bag / Dante | 185 | 2 roles | Verified | [Spec](https://www.sounddevices.com/product/scorpio/) |
| `AU-SEN-MKH416` | Sennheiser MKH 416 Boom Shotgun Kit | Sennheiser | `001511` | XLR / Blimp / Pole | 38 | 3 roles | Verified | [Spec](https://www.sennheiser.com/en-us/catalog/products/microphones/mkh-416-p48u3/mkh-416-p48u3-001511) |
| `AU-SEN-MKH50` | Sennheiser MKH 50 P48 Supercardioid Mic | Sennheiser | `SEN-003294` | XLR-3 / 48V | 32 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.sennheiser.com/en-us/catalog/products/microphones/mkh-50/mkh-50-p48-003294) |
| `AU-SEN-MKH8060` | Sennheiser MKH 8060 Short Shotgun Mic | Sennheiser | `SEN-504288` | XLR-3 / 48V | 34 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.sennheiser.com/en-us/catalog/products/microphones/mkh-8060/mkh-8060-504288) |
| `AU-SHU-AD1AD2` | Shure Axient Digital AD1/AD2 Combo Pair | Shure | `SHU-AD1AD2-KIT` | UHF / SM58 Head | 78 | 2 roles | Verified | [Spec](https://www.shure.com/en-US/products/wireless-systems/axient_digital) |
| `AU-SHU-AD4D` | Shure Axient Digital AD4D Dual Receiver Kit | Shure | `AD4D` | 19" Rack (1U) | 65 | 3 roles | Verified | [Spec](https://www.shure.com/en-US/products/wireless-systems/axient_digital/ad4d) |
| `AU-SHU-ULXD4Q` | Shure ULXD4Q Quad-Channel Digital Wireless Receiver | Shure | `ULXD4Q` | 1RU Rack / Dante | 115 | 2 roles | Verified | [Spec](https://www.shure.com/en-US/products/wireless-systems/ulx-d_digital_wireless/ulxd4q) |
| `AU-WSY-BFA` | Wisycom BFA Wideband RF Antenna Booster | Wisycom | `BFA` | BNC / 12V DC | 22 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://wisycom.com/usa/product/bfa/) |
| `AU-WSY-MCR54` | Wisycom MCR54 4-Channel Wideband Receiver | Wisycom | `WSY-MCR54` | Unislot / Bag | 95 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://wisycom.com/products/product/mcr54/) |
| `AU-WSY-MTP60` | Wisycom MTP60 Wideband Multiband Bodypack Transmitter | Wisycom | `MTP60` | 3-Pin LEMO / Clip | 58 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://wisycom.com/usa/product/mtp60/) |
| `AU-YAM-DM7C` | Yamaha DM7 Compact 72-Ch Digital Console | Yamaha | `YAM-DM7C` | Roadcase / Dante | 295 | 2 roles | Verified | [Spec](https://usa.yamaha.com/products/proaudio/mixers/dm7/index.html) |
| `AU-YAM-QL5` | Yamaha QL5 64-Channel Digital Mixing Console | Yamaha | `QL5` | Surface / Dante | 215 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://usa.yamaha.com/products/proaudio/mixers/ql_series/index.html) |
| `AU-YAM-RIO3224` | Yamaha Rio3224-D2 32-In/16-Out Dante Stagebox | Yamaha | `RIO3224-D2` | 5RU Rack / Dante | 115 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://usa.yamaha.com/products/proaudio/interfaces/rio3224-d2_rio1608-d2/index.html) |
| `DIT-TENT-TRACKE` | Tentacle Sync TRACK E 32-Bit Float Timecode Recorder | Tentacle Sync | `TE1-KIT` | 3.5mm Locking / Clip | 28 | 2 roles | Verified | [Spec](https://tentaclesync.com/track-e) |

## Atmospherics & FX (8 SKUs)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Link |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `FX-LOOK-UNIQUE21` | Look Solutions Unique 2.1 Water-Based Hazer | Look Solutions | `LOOK-UNIQ21` | Floor / Touring | 65 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.looksolutions.com/en/products/unique-2-1/) |
| `FX-LOOK-VIPERNT` | Look Solutions Viper NT 1300W Fogger | Look Solutions | `LOOK-VIPER-NT` | Floor / Touring | 58 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.looksolutions.com/en/products/viper-nt/) |
| `FX-MDG-ATME` | MDG ATMe Atmospheric Haze Generator | MDG | `MDG-ATME` | Floor / Touring Flightcase | 135 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.mdgfog.com/products/atme) |
| `FX-MDG-ATMEKIT` | MDG ATMe w/ Dual CO2 Regulator & Flightcase | MDG | `MDG-ATME-DUAL` | Touring Case | 195 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.mdgfog.com/products/atme) |
| `FX-REFX-DF50` | Reel EFX DF-50 Diffusion Hazer | Reel EFX | `REFX-DF50` | Floor / Case | 88 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://reelefx.com/df-50-diffusion-hazer/) |
| `FX-REFX-REFAN2` | Reel EFX RE-Fan II Turbo Effects Fan | Reel EFX | `REFX-FAN2` | Junior 28mm / Yoke | 55 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://reelefx.com/re-fan-ii/) |
| `FX-REFX-REFAN3` | Reel EFX RE-Fan III Turbo Studio Wind Machine | Reel EFX | `REFX-RF3` | Junior Pin / DMX | 58 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.reelefx.com/product-page/re-fan-iii-turbo) |
| `FX-ROS-VAPOUR` | Rosco Vapour High-Output Fog Machine | Rosco | `ROS-20001500` | Floor / DMX | 48 | Atomic | Verified | [Spec](https://us.rosco.com/en/product/vapour-fog-machine) |

## Catering & Craft Services (27 SKUs)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Link |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `CAT-BUNN-AXIOM` | Bunn AXIOM Commercial Batch Coffee Brewer | Bunn | `38700.0001` | Tabletop / Airpot or Carafe | 65 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://commercial.bunn.com/38700.0001) |
| `CAT-BUNN-HW2` | Bunn HW2 2-Gallon Commercial Hot Water Dispenser | Bunn | `02500.0001` | 120V AC | 32 | Atomic | Verified | [Spec](https://commercial.bunn.com/02500.0001) |
| `CAT-BUNN-IICB` | Bunn IICB Dual Infusion Coffee Brewer | Bunn | `39600.0001` | 120/240V AC | 65 | 2 roles | Verified | [Spec](https://commercial.bunn.com/39600.0001) |
| `CAT-CCF-EXP2X` | Camp Chef Explorer 2X Two-Burner Propane Stove | Camp Chef | `EX60LW` | Propane / Folding | 28 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.campchef.com/explorer-2x-two-burner-stove/CC-EX60LW.html) |
| `CAT-CCF-PRO60X` | Camp Chef Pro 60X Two-Burner Deluxe Stove | Camp Chef | `PRO60X` | Propane / Side Shelves | 36 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.campchef.com/pro-60x-two-burner-stove/CC-PRO60X.html) |
| `CAT-CCF-PRO90X` | Camp Chef Pro 90X 3-Burner Field Stove | Camp Chef | `TB90LW` | Freestanding Folding Legs (LPG) | 38 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.campchef.com/pro-90x-three-burner-stove/CC-TB90LW.html) |
| `CAT-CMB-CAMTAINER5` | Cambro 500LCD 5-Gallon Insulated Camtainer | Cambro | `500LCD110` | Tabletop / Drip-Proof Spigot | 18 | Atomic | Verified | [Spec](https://www.cambro.com/Products/insulated-food-transport/beverage-carriers/camtainers/) |
| `CAT-CMB-PREPCART` | Cambro BC340KD Heavy-Duty Service Cart | Cambro | `BC340KD110` | 3-Shelf Rolling Cart (5" Casters) | 35 | Atomic | Verified | [Spec](https://www.cambro.com/Products/shelving-and-carts/utility-carts/) |
| `CAT-CMB-UPC400` | Cambro UPC400 Ultra Pan Hot Food Carrier | Cambro | `UPC400110` | GN 1/1 (Holds 6 Full Pans) | 32 | Atomic | Verified | [Spec](https://www.cambro.com/Products/insulated-food-transport/front-loading-food-pan-carriers/ultra-pan-carriers-s-series/) |
| `CAT-DOM-CFX355IM` | Dometic CFX3 55IM Powered Cooler w/ Ice Maker | Dometic | `9600025329` | 12/24V DC / 110-240V AC | 42 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.dometic.com/en-us/outdoor/coolers/electric-coolers/dometic-cfx3-55im-220585) |
| `CAT-DOM-CFX375DZ` | Dometic CFX3 75DZ Dual-Zone Fridge/Freezer | Dometic | `9600025329` | Truck / Craft Tent (12V/24V/AC) | 48 | 4 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.dometic.com/en-us/outdoor/coolers/electric-coolers/dometic-cfx3-75dz-220588) |
| `CAT-ECF-DELTAPROU` | EcoFlow DELTA Pro Ultra 6kWh Battery Station | EcoFlow | `EFDPU-6KWH` | Rolling Modular Trolley | 135 | 3 roles | Verified | [Spec](https://www.ecoflow.com/us/delta-pro-ultra) |
| `CAT-EZUP-END10X10` | E-Z UP Endeavor 10x10 Commercial Canopy | E-Z UP | `EC1010BK` | Freestanding + Sandbag Weights | 48 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.ezup.com/endeavor.html) |
| `CAT-EZUP-END10X20` | E-Z UP Endeavor 10x20 Catering Canopy | E-Z UP | `EC1020BK` | Freestanding + Sandbag Weights | 85 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.ezup.com/endeavor-10x20.html) |
| `CAT-EZUP-SIDEKIT` | E-Z UP 10x10 Sidewall & Weight Bag Kit | E-Z UP | `EZ-SW10-WK` | Hook-and-Loop | 24 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.ezup.com/accessories/sidewalls.html) |
| `CAT-HND-EU2200I` | Honda EU2200i Quiet Inverter Generator | Honda Power | `EU2200ITAN` | Portable Carry Handle | 75 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://powerequipment.honda.com/generators/models/eu2200i) |
| `CAT-HND-EU3200I` | Honda EU3200i 3200W Bluetooth Inverter Generator | Honda Power | `EU3200IAN` | 120V AC / Fuel | 88 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://powerequipment.honda.com/generators/models/eu3200i) |
| `CAT-HND-EU7000IS` | Honda EU7000is 7kW Super-Quiet Generator | Honda Power | `EU7000ISNAN` | Wheeled Folding Handles | 165 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://powerequipment.honda.com/generators/models/eu7000is) |
| `CAT-LMZ-GS3AV` | La Marzocco GS3 AV Volumetric Espresso Machine | La Marzocco | `GS3-AV` | 120V/230V AC / Tank | 115 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://home.lamarzoccousa.com/product/gs3-av/) |
| `CAT-LMZ-LINEAMINI` | La Marzocco Linea Mini R Espresso Station | La Marzocco | `LM-LINEAMINI-R` | Tabletop (Plumbed or Tank) | 145 | 3 roles | Verified | [Spec](https://www.lamarzoccousa.com/product/linea-mini/) |
| `CAT-LMZ-LINEAPB` | La Marzocco Linea PB 2-Group Commercial Espresso | La Marzocco | `LINEA-PB-2G` | 230V AC / Plumbed | 195 | 3 roles | Verified | [Spec](https://www.lamarzoccousa.com/product/linea-pb/) |
| `CAT-VOL-CHAFER4` | Vollrath Full-Size Stainless Chafer 4-Pack | Vollrath | `46121-4PK` | Tabletop / Fuel or Electric | 42 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.vollrathfoodservice.com/products/buffet-and-serving/chafers) |
| `CAT-VOL-MIRAGEPRO` | Vollrath Mirage Pro 1800W Induction Range | Vollrath | `59500P` | Tabletop Stainless / Ceramic | 32 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.vollrathfoodservice.com/products/countertop-equipment/induction-ranges/mirage-pro-countertop-induction-ranges) |
| `CAT-VOL-SOUPKETTLE` | Vollrath 11qt Countertop Thermal Soup Rethermalizer | Vollrath | `72017` | 120V AC | 18 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.vollrathfoodservice.com/products/countertop-equipment/warmers-rethermalizers) |
| `CAT-YETI-SILO6G` | YETI Silo 6G Insulated Water Cooler | YETI | `YS6GW` | Tabletop / High-Flow Spigot | 20 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.yeti.com/coolers/hard-coolers/silo-6g.html) |
| `CAT-YETI-TUNDRA110` | YETI Tundra 110 Expedition Cooler | YETI | `YT110W` | Floor / Tie-Down Slots | 24 | Atomic | Verified | [Spec](https://www.yeti.com/coolers/hard-coolers/tundra/10110020000.html) |
| `CAT-YETI-TUNDRA65` | YETI Tundra 65 Hard Rotomolded Cooler | YETI | `YT65W` | Portable / Tie-Down | 18 | Atomic | Verified | [Spec](https://www.yeti.com/coolers/hard-coolers/tundra-65.html) |

## Location & Production Support (24 SKUs)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Link |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `LOC-FLM-DIRCHAIR6` | Filmcraft Tall Director's Chair 6-Pack | Filmcraft | `FC-TALL-6PK` | Folding Beechwood Frame | 54 | 1 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://filmcraftla.com/collections/directors-chairs) |
| `LOC-FLM-HMUSTATION` | Filmcraft Portable Makeup & Wardrobe Director Set | Filmcraft | `FC-HMU-SET` | Folding / Travel | 45 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.filmcraftstudio.com/) |
| `LOC-FLM-PRODIR` | Filmcraft Pro Series Tall Director's Chair (Black) | Filmcraft | `FC-PRO-TALL-BLK` | Folding Hardwood | 16 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.filmcraftstudio.com/collections/directors-chairs) |
| `LOC-JIF-ESTEAM` | Jiffy Esteam Handheld Travel Garment Steamer | Jiffy Steamer | `ESTEAM` | 120V/230V AC | 12 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://jiffysteamer.com/product/esteam-travel-steamer/) |
| `LOC-JIF-J2000` | Jiffy Steamer J-2000 Garment Steamer (1300W) | Jiffy Steamer | `J-2000` | 120V/230V AC / Caster | 22 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://jiffysteamer.com/product/j-2000-garment-steamer/) |
| `LOC-JIF-J4000` | Jiffy Steamer J-4000 Commercial Wardrobe Steamer | Jiffy Steamer | `J-4000` | Rolling Die-Cast Base | 28 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://jiffysteamer.com/product/j-4000-garment-steamer/) |
| `LOC-LFT-CHAIR20PK` | Lifetime Commercial Folding Chairs 20-Pack | Lifetime | `80388-20PK` | Stacking / Cart | 48 | Atomic | Verified | [Spec](https://www.lifetime.com/chairs) |
| `LOC-LFT-TABLE4PK` | Lifetime 6ft Commercial Folding Table 4-Pack | Lifetime | `80541-4PK` | Folding Steel/HDPE | 32 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.lifetime.com/tables) |
| `LOC-LFT-TABLE6PACK` | Lifetime 6ft Commercial Folding Table 6-Pack | Lifetime | `80160-6PK` | Rolling Cart / Stackable | 42 | 1 roles | Verified | [Spec](https://www.lifetime.com/lifetime-80160-6-foot-commercial-folding-table) |
| `LOC-MOT-CP200D12` | Motorola CP200d 12-Radio Production Kit | Motorola Solutions | `AAH01QDC9JC2AN-12` | 12-Bay Flightcase Charger | 95 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.motorolasolutions.com/en_us/products/two-way-radios/commercial-business-radios/on-site-business-radios/cp200d.html) |
| `LOC-MOT-R7-12PK` | Motorola R7 Digital Portable Radio 12-Pack | Motorola Solutions | `AAH06RDN9WA1-12` | UHF/VHF / IP68 | 95 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.motorolasolutions.com/en_us/products/mototrbo-r7.html) |
| `LOC-MOT-XPR7550E` | Motorola XPR 7550e UHF Digital Radio 6-Pack | Motorola Solutions | `AAH56RDN9RA1-6` | UHF / IP68 | 48 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.motorolasolutions.com/en_us/products/mototrbo-xpr-7000e-series.html) |
| `LOC-PEL-1510` | Pelican 1510 Carry-On Case w/ Padded Dividers | Pelican | `1510-004-110` | Carry-On IP67 | 12 | Atomic | Verified | [Spec](https://www.pelican.com/us/en/product/cases/carry-on-case/protector/1510) |
| `LOC-PEL-1615AIR` | Pelican 1615 Air Wheeled Equipment Case | Pelican | `016150-0040-110` | Check-In IP67 | 16 | Atomic | Verified | [Spec](https://www.pelican.com/us/en/product/cases/air/1615) |
| `LOC-PEL-1650` | Pelican 1650 Wheeled Protector Case | Pelican | `1650-000-110` | Wheeled IP67 | 18 | Atomic | Verified | [Spec](https://www.pelican.com/us/en/product/cases/protector/1650) |
| `LOC-PEP-BR1PRO5G` | Peplink MAX BR1 Pro 5G Production Router | Peplink | `MAX-BR1-PRO-5GN-T-PRM` | Rugged Case / 2.5GbE | 65 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.peplink.com/products/max-single-cellular-br1-pro-5g/) |
| `LOC-PEP-MBXMINI` | Peplink MBX Mini Dual-5G Mobile Cellular Router | Peplink | `MBX-MINI-5GD-T-PRM` | PoE / 12-56V DC | 145 | 2 roles | Verified | [Spec](https://www.peplink.com/products/mbx-mini/) |
| `LOC-PEP-TRANSIT5G` | Peplink MAX Transit Duo Pro 5G/LTE Bonding Router | Peplink | `MAX-TST-PRO-E-T-PRM` | 12V DC / V-Mount | 85 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.peplink.com/products/max-transit-pro-e/) |
| `LOC-SLK-FLATHP` | Starlink Flat High Performance Roam Kit | Starlink | `02535001` | Flightcase / Tripod / Roof | 95 | 3 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.starlink.com/business) |
| `LOC-SLK-GEN3` | Starlink Standard Kit (Gen 3) Location Internet | Starlink | `SLK-STD-G3` | 110-240V AC / Wi-Fi 6 | 65 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.starlink.com/business) |
| `LOC-SLK-MINI` | Starlink Mini Compact Portable Satellite Kit | Starlink | `SLK-MINI-01` | 12-48V DC / USB-C PD | 48 | 2 roles | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.starlink.com/roam) |
| `LOC-YJK-RAMP3CH` | Yellow Jacket 3-Channel Heavy Duty Cable Protector (4x) | Yellow Jacket | `YJ3-125-4PK` | Interlocking | 42 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.checkers-safety.com/cable-protectors/yellow-jacket) |
| `LOC-YJK-RAMP5CH` | Yellow Jacket 5-Channel Cable Ramp 4-Pack | Yellow Jacket | `YJ5-125-4PK` | Dog-Bone Interlocking | 38 | 1 roles | Verified | [Spec](https://www.checkers-safety.com/yellow-jacket-heavy-duty-5-channel-cable-protector) |
| `LOC-YJK-RAMPADA` | Yellow Jacket ADA-Compliant 5-Channel Cable Ramp | Yellow Jacket | `YJ5-ADA-125` | Interlocking ADA | 28 | Atomic | Verified | [Spec](https://www.checkers-safety.com/cable-protectors/yellow-jacket) |

## Consumables (10 SKUs)

| SKU | Product | Brand | MPN | Mount | Daily Rate | Sub-Parts | Photo | Link |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `CS-LEE-201` | LEE Filters 201 Full CTB Gel Roll (48in x 25ft) | LEE Filters | `LEE-201-ROLL` | 48in x 25ft Roll | 142 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://leefilters.com/colour/201-full-ctb/) |
| `CS-LEE-204` | LEE Filters 204 Full CTO Gel Roll (48in x 25ft) | LEE Filters | `LEE-204-ROLL` | 48in x 25ft Roll | 142 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://leefilters.com/colour/204-full-cto/) |
| `CS-LEE-216` | LEE Filters 216 White Diffusion Roll (48in x 25ft) | LEE Filters | `LEE-216-ROLL` | 48in x 25ft Roll | 138 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://leefilters.com/colour/216-white-diffusion/) |
| `CS-LOOK-FLUID2L` | Look Solutions Unique Haze Fluid (2L) | Look Solutions | `LOOK-UNIQ-2L` | 2L Canister | 38 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.looksolutions.com/en/products/fluids/) |
| `CS-MDG-FLUID4L` | MDG Neutral Atmosphere Haze Fluid (4L) | MDG | `MDG-NEUT-4L` | 4L Canister | 62 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.mdgfog.com/products/mdg-neutral-fluid) |
| `CS-PRO-BATTBOX` | Procell Alkaline AA (24pk) + 9V (12pk) Audio Box | Pro Tapes | `PROC-AA9V-BOX` | Bulk Pack | 34 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.protapes.com/) |
| `CS-PRO-GAFF2BLK` | Pro Tapes Pro-Gaff 2in x 55yd Matte Black | Pro Tapes | `PROGFF-2BLK` | 2in Roll | 22 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.protapes.com/products/pro-gaff-tape/) |
| `CS-PRO-GAFF2FLU` | Pro Tapes Pro-Gaff Fluoro 4-Pack (Spike Tape) | Pro Tapes | `PROGFF-FLU4` | 4x 1in Rolls | 36 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://www.protapes.com/products/pro-gaff-tape/) |
| `CS-ROS-CINEFOIL24` | Rosco Matte Black Cinefoil 24in x 25ft Roll | Rosco | `ROS-10010224` | 24in x 25ft Roll | 44 | Atomic | Verified | [Spec](https://us.rosco.com/en/product/cinefoil) |
| `CS-ROS-TRICKLINE` | Rosco #4 Black Trick Line / Sash Cord (600ft) | Rosco | `ROS-TL4-600` | #4 Braided Spool | 26 | Atomic | [TODO](./missing-product-photos-todo.md) | [Spec](https://us.rosco.com/en/product/tie-line) |
