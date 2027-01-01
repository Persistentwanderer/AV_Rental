"""Spare / replacement parts for catalogue SKUs.

Only real, model-specific parts are listed. Verified manufacturer part numbers
include a source URL. Unverified parts keep `manufacturer_part_no` empty and
`part_number_unverified=1`. Generic placeholder rows are not generated.
"""

from __future__ import annotations


def _sp(
    name: str,
    mpn: str = "",
    source_url: str = "",
    qty: float = 1,
    kind: str = "Replacement",
    notes: str = "",
    unverified: int | None = None,
    compatible_with: str = "",
    typical_replacement: int = 0,
) -> dict:
    verified = bool((mpn or "").strip()) and bool((source_url or "").strip())
    flag = 0 if verified else 1
    if unverified is not None:
        flag = int(unverified)
    if flag:
        mpn = (mpn or "").strip() if verified else ""
    wear = int(typical_replacement or 0)
    if kind in {"Lamp", "Consumable"}:
        wear = 1
    return {
        "part_name": name,
        "manufacturer_part_no": (mpn or "").strip(),
        "part_number_unverified": flag,
        "source_url": (source_url or "").strip(),
        "qty": qty,
        "spare_kind": kind,
        "compatible_with": (compatible_with or "").strip(),
        "typical_replacement": wear,
        "notes": notes or ("part_number_unverified" if flag else ""),
    }


ARRI_SKY = "https://www.arri.com/resource/blob/31270/f7ca9679c72b62e79b30c2edae4f94a4/80-0008406-arri-skypanel-accessories-guide-en-data.pdf"
ARRI_LIGHT = "https://www.arri.com/resource/blob/250174/b4b68d41218d2d1f9dce62062566c252/arri-emeai-product-catalog-data.pdf"
ARRI_ORB = "https://www.arri.com/en/lighting/led-spotlights/orbiter/accessories/optics"

EXPLICIT_SPARES: dict[str, tuple[dict, ...]] = {
    "LT-ARRI-S360C": (
        _sp("Standard Diffusion for SkyPanel S360-C", "L2.0015014",
            "https://www.arri.com/resource/blob/389042/3118cf5bae1816dca592dfe62ef93878/arri-lighting-americas-product-catalog-data.pdf",
            kind="Replacement", notes="ARRI Americas lighting catalogue."),
        _sp("Intensifier for SkyPanel S360-C", "L2.0015022",
            "https://www.arri.com/resource/blob/389042/3118cf5bae1816dca592dfe62ef93878/arri-lighting-americas-product-catalog-data.pdf",
            kind="Replacement"),
    ),
    "LT-ARRI-S60C": (
        _sp("SkyPanel S60/S120 PSU (black)", "L2.0012492", "https://www.arri.com/en/lighting/accessories/other-accessories", kind="Power"),
        _sp("Standard Diffusion S60-C", "L2.0003345", "https://www.arri.com/en/lighting/accessories/diffusion-spill-rings-snoots-louvers", kind="Optic / Diffusion"),
        _sp("Heavy Diffusion S60", "L2.0003903", "https://www.arri.com/en/lighting/accessories/diffusion-spill-rings-snoots-louvers", kind="Optic / Diffusion"),
        _sp("Lite Diffusion S60", "L2.0003904", "https://www.arri.com/en/lighting/accessories/diffusion-spill-rings-snoots-louvers", kind="Optic / Diffusion"),
        _sp("Intensifier S60-C", "L2.0007818", "https://www.arri.com/en/lighting/accessories/diffusion-spill-rings-snoots-louvers", kind="Optic / Diffusion"),
        _sp("4-leaf barndoor S60", "L2.0007530", "https://www.arri.com/en/lighting/led-panel-lights/skypanel-classic/accessories/light-control", kind="Accessory"),
        _sp("SkyPanel DC Cable 3 m XLR", "L2.0007493", ARRI_SKY, kind="Cable"),
        _sp("Mains Cable 3 m powerCON TRUE1 Schuko", "L2.0007516", ARRI_SKY, kind="Cable"),
    ),
    "LT-ARRI-S30C": (
        _sp("SkyPanel S30 PSU (black)", "L2.0007886", "https://www.arri.com/en/lighting/accessories/other-accessories", kind="Power"),
        _sp("Standard Diffusion S30", "L2.0007325", ARRI_SKY, kind="Optic / Diffusion"),
        _sp("Heavy Diffusion S30", "L2.0007326", ARRI_SKY, kind="Optic / Diffusion"),
        _sp("Lite Diffusion S30", "L2.0007327", ARRI_SKY, kind="Optic / Diffusion"),
        _sp("4-leaf Barndoor S30", "L2.0008187", ARRI_SKY, kind="Accessory"),
        _sp("SkyPanel DC Cable 3 m XLR", "L2.0007493", ARRI_SKY, kind="Cable"),
    ),
    "LT-ARRI-ORBITER": (
        _sp("Orbiter Open Face Optic 15 deg", "L2.0033540", ARRI_ORB, kind="Optic / Diffusion"),
        _sp("Orbiter Open Face Optic 30 deg", "L2.0033541", ARRI_ORB, kind="Optic / Diffusion"),
        _sp("Orbiter Open Face Optic 60 deg", "L2.0033542", ARRI_ORB, kind="Optic / Diffusion"),
        _sp("Orbiter Control Panel", "L2.0033732", "https://www.arri.com/resource/blob/389042/3118cf5bae1816dca592dfe62ef93878/arri-lighting-americas-product-catalog-data.pdf", kind="Accessory"),
        _sp("Cable for Control Panel 5 m", "L2.0033799", "https://www.arri.com/resource/blob/389042/3118cf5bae1816dca592dfe62ef93878/arri-lighting-americas-product-catalog-data.pdf", kind="Cable"),
        _sp("Mains cable 3 m powerCON TRUE1 TOP bare ends", "L2.0024627", "https://arri.com/resource/blob/293922/d122b586936a700ebd443e1f26215dbd/orbiter-accessories-guide-data.pdf", kind="Cable"),
        _sp("4-leaf barndoor 168 mm", "L2.79470.0", "https://www.arri.com/resource/blob/389042/3118cf5bae1816dca592dfe62ef93878/arri-lighting-americas-product-catalog-data.pdf", kind="Accessory"),
    ),
    "LT-ARRI-M18": (
        _sp("Lamp HMI Digital 1800 W/SE G38 UVS", "L2.37590.0", "https://www.arri.com/en/lighting/accessories/lamps", kind="Replacement"),
        _sp("EB MAX 1.8 ballast", "L2.0014190", "https://www.arri.com/en/lighting/daylight-tungsten/daylight/ballasts/max-range/L2.0014190", kind="Power"),
        _sp("4-leaf barndoor True Blue 344 mm", "L2.40950.0", ARRI_LIGHT, kind="Accessory"),
        _sp("8-leaf barndoor True Blue 344 mm", "L2.40960.0", ARRI_LIGHT, kind="Accessory"),
        _sp("Head-to-Ballast cable 7 m VEAM", "L2.75600.0", ARRI_LIGHT, kind="Cable"),
        _sp("Set of 4 scrims 330 mm", "L2.80980.0", ARRI_LIGHT, kind="Optic / Diffusion"),
        _sp("Spill Ring 330 mm", "L2.37670.0", ARRI_LIGHT, kind="Accessory"),
    ),
    "LT-APU-LS600DPRO": (
        _sp("LS 600d Pro Control Box", "AS00060057", "https://aputure.com/en-US/products/ls-600d-pro-control-box?Style=V-Mount", kind="Power"),
        _sp("LS 600 Series 5-Pin Head Cable 7.5 m", "APP0126A31", "https://aputure.com/en-US/products/ls-600-series-5-pin-weatherproof-head-cable", kind="Cable"),
    ),
    "LT-APU-LS600XPRO": (
        _sp("LS 600 Series 5-Pin Head Cable 7.5 m", "APP0126A31", "https://aputure.com/en-US/products/ls-600-series-5-pin-weatherproof-head-cable", kind="Cable"),
    ),
    "LT-AST-TITAN-FP1": (
        _sp("Titan Tube FP1 battery pack", "FP1-BAT", "https://wirelessfilmlights.com/wfl-store/parts/astera-fp1-titan-battery/", kind="Power"),
        _sp("Titan Tube PowerBox", "FP1-PWB", "https://www.bbplight.nl/contents/en-us/d8187_Astera-Sturing.html", kind="Power"),
    ),
    "LT-AST-TITAN-KIT8": (
        _sp("Titan charging case for 8 tubes", "FP1-CHRCSE", "https://www.bbplight.nl/contents/en-us/d8187_Astera-Sturing.html", kind="Case / Foam"),
        _sp("Titan Tube FP1 battery pack", "FP1-BAT", "https://wirelessfilmlights.com/wfl-store/parts/astera-fp1-titan-battery/", qty=8, kind="Power"),
    ),
    "LT-AST-HELIOS-FP2": (
        _sp("Helios / Titan Tube Power Supply", "FP1-CHR", "https://astera-led.com/wp-content/uploads/Datasheet_HydraPanel_Single-Unit-Kit_V2.pdf", kind="Power"),
    ),
    "LT-AST-HYDRA-FP6": (
        _sp("Helios / Titan Tube Power Supply", "FP1-CHR", "https://astera-led.com/wp-content/uploads/Datasheet_HydraPanel_Single-Unit-Kit_V2.pdf", kind="Power"),
        _sp("HydraPanel FlexBase", "FP6-FB", "https://astera-led.com/wp-content/uploads/Datasheet_HydraPanel_Single-Unit-Kit_V2.pdf", kind="Mount / Clamp"),
    ),
    "LT-AST-HYDRA4": (
        _sp("Helios / Titan Tube Power Supply", "FP1-CHR", "https://astera-led.com/wp-content/uploads/Datasheet_HydraPanel_Single-Unit-Kit_V2.pdf", kind="Power"),
    ),
    "LT-KINO-FST44": (
        _sp("FreeStyle 4ft LED Tube", "FS-48", "https://kinoflo.com/freestyle-t44-t24-led/", qty=4, kind="Replacement"),
    ),
    "LT-KINO-FS48": (
        _sp("FreeStyle 4ft LED Tube", "FS-48", "https://www.filmtools.com/kino-flo-4-led-tube-for-freestyle-t44-fixture-fs-48.html", kind="Replacement"),
    ),
    "CAM-ARRI-ALEXA35": (
        _sp("MVF-2 Multi Viewfinder", "K2.0020916", "https://shop.arri.com/MVF-2-Viewfinder-Set/K0.0042899", kind="Accessory"),
        _sp("Cable VF Right Angle 0.5 m", "K2.0042857", "https://shop.arri.com/Cable-VF-Right-Angle-0.5m-1.5ft/K2.0042857", kind="Cable"),
        _sp("Cable VF 0.5 m", "K2.0023943", "https://o-video.co.uk/products/arri-k2-0023943", kind="Cable"),
    ),
    "CAM-ARRI-MINILF": (
        _sp("MVF-2 Multi Viewfinder", "K2.0020916", "https://shop.arri.com/MVF-2-Viewfinder-Set/K0.0042899", kind="Accessory"),
        _sp("Cable VF 0.5 m", "K2.0023943", "https://o-video.co.uk/products/arri-k2-0023943", kind="Cable"),
    ),
    "EVF-ARRI-MVF2": (
        _sp("Cable VF Right Angle 0.5 m", "K2.0042857", "https://shop.arri.com/Cable-VF-Right-Angle-0.5m-1.5ft/K2.0042857", kind="Cable"),
        _sp("Cable VF 0.5 m", "K2.0023943", "https://o-video.co.uk/products/arri-k2-0023943", kind="Cable"),
    ),
    "CAM-SONY-FX6": (
        _sp("Handle Block Assembly for FX6", "A-5025-156-B", "https://www.bhphotovideo.com/c/product/1788292-REG/sony_a_5025_156_b_handle_block_assembly_for.html", kind="Accessory"),
        _sp("Eyepiece Loupe Assembly FX6/FX9", "A5012168A", "https://en.vocas.nl/sony-eyepiece-loupe-assy-for-pxw-fx9-and-ilme-fx6.html", kind="Accessory"),
    ),
    "PW-AB-DIONICXT-KIT": (
        _sp("Dionic XT 150 V-Mount battery", "8675-0128", "https://www.antonbauer.com/en/product-category/cine/cine-batteries/", qty=4, kind="Power"),
        _sp("LP4 V-Mount quad charger", "8475-0128", "https://www.fullcompass.com/common/files/61252-86750128UserGuide.pdf", kind="Power"),
    ),
    "PW-AB-XT150V": (
        _sp("LP4 V-Mount quad charger", "8475-0128", "https://www.fullcompass.com/common/files/61252-86750128UserGuide.pdf", kind="Power"),
        _sp("P-Tap charger", "8475-0142", "https://www.canford.co.uk/Products/59-8061_ANTON-BAUER-P-TAP-CHARGER-For-14V-batteries", kind="Power"),
    ),
    "PW-AB-TITON240": (
        _sp("Titon 240 Gold Mount battery", "8675-0159", "https://www.bhphotovideo.com/c/product/1503697-REG/anton_bauer_8675_0159_titon_sl_240_battery.html", kind="Power"),
    ),
    "PW-AB-TITON240-KIT": (
        _sp("Titon 240 Gold Mount battery", "8675-0159", "https://www.bhphotovideo.com/c/product/1503697-REG/anton_bauer_8675_0159_titon_sl_240_battery.html", qty=4, kind="Power"),
    ),
    "PW-AB-B26V240": (
        _sp("Dionic 26V B-Mount battery", "8675-0178", "https://www.antonbauer.com/en/product/dionic-26v-240wh-b-mount-battery/", kind="Power"),
    ),
    "PW-BEB-B290CINE": (
        _sp("BS4 4-channel B-Mount charger", "BS4", "https://bebob.de/en/bs4.html", kind="Power"),
        _sp("BS2 2-channel B-Mount charger", "BS2", "https://bebob.de/en/bs2.html", kind="Power"),
    ),
    "PW-BEB-B290-KIT": (
        _sp("B290cine B-Mount battery", "B290CINE", "https://bebob.de/en/b290cine.html", qty=4, kind="Power"),
        _sp("BS4 4-channel B-Mount charger", "BS4", "https://bebob.de/en/bs4.html", kind="Power"),
    ),
    "PW-BEB-V290RM": (
        _sp("VS4 4-channel V-Mount charger", "VS4", "https://bebob.de/en/vs4.html", kind="Power"),
    ),
    "PW-BEB-V290RM-KIT": (
        _sp("V290RM-CINE V-Mount battery", "V290RM-CINE", "https://www.bhphotovideo.com/c/product/1409408-REG/bebob_engineering_v290rm_cine_v_mount_high_load_battery.html", qty=4, kind="Power"),
        _sp("VS4 4-channel V-Mount charger", "VS4", "https://bebob.de/en/vs4.html", kind="Power"),
    ),
    "PW-COR-NEO9S": (
        _sp("GPM-X2S Mini Dual Travel Charger", "GPM-X2S", "https://www.bhphotovideo.com/c/product/1560016-REG/core_swx_gpm_x2s_super_compact_v_mount_fast.html", kind="Power"),
    ),
    "PW-COR-NEOMINI4": (
        _sp("Hypercore NEO 9 Mini V-Mount", "NEO-9S", "https://bulbtronics.com/products/core-swx-neo-9s-0106489-secondary-cell-rechargeable-14-8v-li-ion-lithium-ion", qty=4, kind="Power"),
        _sp("GPM-X2S Mini Dual Travel Charger", "GPM-X2S", "https://www.bhphotovideo.com/c/product/1560016-REG/core_swx_gpm_x2s_super_compact_v_mount_fast.html", kind="Power"),
    ),
    "PW-COR-HLX150MXS": (
        _sp("Helix Max 150 V-Mount", "HLX-150MXS", "https://vision2see.de/media/06/d8/5d/1691140434/CoreSWX%20Catalog%202023.pdf", kind="Power"),
    ),
    "PW-COR-HELIXMAX": (
        _sp("Helix Max 150 V-Mount", "HLX-150MXS", "https://vision2see.de/media/06/d8/5d/1691140434/CoreSWX%20Catalog%202023.pdf", qty=4, kind="Power"),
    ),
    "SUP-OCON-2575D": (
        _sp("Large Euro plate 120 mm", "08285", "https://www.ggvideo.com/ocon_camera-plates.php", kind="Mount / Clamp"),
        _sp("OConnor plate", "08283", "https://blkflag.com.au/products/oconnor-08283", kind="Mount / Clamp"),
        _sp("Euro Style Quick Release", "2575-120", "https://www.ocon.com/support/technical-support/supported-and-obsolete-products/", kind="Mount / Clamp"),
        _sp("Mitchell Base", "08281", "https://www.ocon.com/support/technical-support/supported-and-obsolete-products/", kind="Mount / Clamp"),
        _sp("150mm Ball Base", "08414", "https://www.ocon.com/support/technical-support/supported-and-obsolete-products/", kind="Mount / Clamp"),
    ),
    "SUP-OCON-1030D": (
        _sp("Mini Euro plate 80 mm", "08427", "https://www.bhphotovideo.com/c/product/925359-REG/oconnor_08427_mini_euro_plate.html", kind="Mount / Clamp"),
        _sp("Mini Euro Quick Release", "08430", "https://www.ocon.com/support/technical-support/supported-and-obsolete-products/", kind="Mount / Clamp"),
    ),
    "SUP-SACH-AKTIV8": (
        _sp("Sideload plate S", "0164", "https://www.sachtler.com/en/product-category/accessories/camera-plates/", kind="Mount / Clamp"),
        _sp("Pan bar DV 75", "0992SP", "https://www.sachtler.com/en/product/aktiv8/", kind="Accessory"),
        _sp("aktiv bowl connector 75mm", "S2080-0012", "https://www.sachtler.com/en/product/aktiv8/", kind="Mount / Clamp"),
    ),
    "GR-MAN-035": (
        _sp("Super Clamp locking knob and washer", "R035,15", "https://www.bhphotovideo.com/c/product/682594-REG/Manfrotto_r035_15_Locking_Knob_With_Washer.html", kind="Mount / Clamp"),
    ),
    "GR-MAN-143": (
        _sp("Super Clamp locking knob and washer", "R035,15", "https://manfrottotripodparts.com/partspages/1200.html", kind="Mount / Clamp"),
    ),
    "GR-MAN-1004BAC": (
        _sp("Handle assembly", "R1051,40", "https://uscamera.com/product/manfrotto-r105140-handle-assembly/", kind="Replacement"),
        _sp("Washer set", "R1004,53", "https://www.manfrotto.com/media/downloadable/sparepart/1004BAC_20220506.pdf", kind="Replacement"),
    ),
    "AU-SEN-MKH416": (
        _sp("MZW 415 foam windshield", "MZW415", "https://www.bhphotovideo.com/c/product/79538-REG/Sennheiser_MZW415_MZW_415_Foam_Windscreen.html", kind="Accessory"),
        _sp("MZQ 100 quick-release clip", "MZQ100", "https://www.trewaudio.com/product/sennheiser-mzq-100-quick-release-microphone-clip-for-mkh-416/", kind="Mount / Clamp"),
    ),
    "AU-SEN-MKH50": (
        _sp("MZW 41 foam windshield", "MZW41", "https://www.trewaudio.com/product/sennheiser-mzw-41-foam-windshield-for-mkh-20-30-40-and-50/", kind="Accessory"),
    ),
    "AU-SHU-AD4D": (
        _sp("UA8 1/2-wave antenna 470-636 MHz", "UA8-470-636", "https://seconcept.com/en-us/products/shure-ua8-470-636-wireless-antenna", qty=2, kind="Accessory"),
        _sp("BNC bulkhead adapter", "95A8994", "https://saleswl.com/wp-content/uploads/2020/01/Shure_AD4D-Two-Channel-Digital-Wireless-Receiver_Data-Sheet.pdf", kind="Accessory"),
        _sp("BNC-BNC cable short", "95B9023", "https://saleswl.com/wp-content/uploads/2020/01/Shure_AD4D-Two-Channel-Digital-Wireless-Receiver_Data-Sheet.pdf", kind="Cable"),
        _sp("Hardware kit", "90XN1371", "https://saleswl.com/wp-content/uploads/2020/01/Shure_AD4D-Two-Channel-Digital-Wireless-Receiver_Data-Sheet.pdf", kind="Mount / Clamp"),
    ),
    "AU-SHU-AD1": (
        _sp("SB900B rechargeable battery", "SB900B", "https://saleswl.com/wp-content/uploads/2020/01/Shure_AD4D-Two-Channel-Digital-Wireless-Receiver_Data-Sheet.pdf", kind="Power"),
        _sp("Threaded TA4F adapter", "WA340", "https://saleswl.com/wp-content/uploads/2020/01/Shure_AD4D-Two-Channel-Digital-Wireless-Receiver_Data-Sheet.pdf", kind="Accessory"),
        _sp("Belt clip", "44A12547", "https://saleswl.com/wp-content/uploads/2020/01/Shure_AD4D-Two-Channel-Digital-Wireless-Receiver_Data-Sheet.pdf", kind="Mount / Clamp"),
    ),
    "AU-SHU-AD1AD2": (
        _sp("SB900B rechargeable battery", "SB900B", "https://saleswl.com/wp-content/uploads/2020/01/Shure_AD4D-Two-Channel-Digital-Wireless-Receiver_Data-Sheet.pdf", qty=2, kind="Power"),
    ),
    "AU-DPA-4060KIT": (
        _sp("DUA0560 foam windscreen 5-pack", "DUA0560", "https://www.dpamicrophones.com/accessories/windscreens/dua0560056605670568/", kind="Accessory"),
    ),
    "AU-DPA-4099": (
        _sp("DAD9099 MicroLock to XLR adapter", "DAD9099", "https://www.proaudiosolutions.com/DPA-DAD4099-BC-p/dad4099.htm", kind="Cable"),
    ),
    "FIZ-ARRI-HI5": (
        _sp("LBP-3500 Li-Ion battery", "K2.0036022", "https://arri.com/resource/blob/73202/b4e0d4424b605f55470bb748f5d4d161/4-1-0-hi-5-ria-radio-modules-overview-data.pdf", qty=2, kind="Power"),
        _sp("LBP battery charger", "K2.0039874", "https://arri.com/resource/blob/73202/b4e0d4424b605f55470bb748f5d4d161/4-1-0-hi-5-ria-radio-modules-overview-data.pdf", kind="Power"),
        _sp("RF-EMIP Radio Module 2400 MHz", "K2.0033702", "https://arri.com/resource/blob/73202/b4e0d4424b605f55470bb748f5d4d161/4-1-0-hi-5-ria-radio-modules-overview-data.pdf", kind="Accessory"),
        _sp("Hi-5 PanzerGlass", "K2.0040015", "https://arri.com/resource/blob/73202/b4e0d4424b605f55470bb748f5d4d161/4-1-0-hi-5-ria-radio-modules-overview-data.pdf", kind="Accessory"),
    ),
    "FIZ-ARRI-HI5-HU": (
        _sp("LBP-3500 Li-Ion battery", "K2.0036022", "https://arri.com/resource/blob/73202/b4e0d4424b605f55470bb748f5d4d161/4-1-0-hi-5-ria-radio-modules-overview-data.pdf", qty=2, kind="Power"),
        _sp("Hi-5 neck strap", "K2.0039959", "https://arri.com/resource/blob/73202/b4e0d4424b605f55470bb748f5d4d161/4-1-0-hi-5-ria-radio-modules-overview-data.pdf", kind="Accessory"),
    ),
    "FIZ-ARRI-CMINIRF": (
        _sp("cforce mini RF Motor Unit", "K2.0016802", "https://shop.arri.com/cforce-mini-RF-Motor-Unit/K2.0016802", kind="Replacement"),
        _sp("CLM-5/cforce mini Gear m0.8 40t", "K2.0003753", "https://shop.arri.com/cforce-mini-RF-Basic-Set-2/KK.0040345", kind="Accessory"),
    ),
    "FLT-ARRI-LMB4X5": (
        _sp("LMB 4x5 Extra Non-Rotatable Filter Stage", "K2.0014006", "https://shop.arri.com/LMB-4x5-Pro-Set/KK.0015177", kind="Accessory"),
        _sp("LMB 4x5 Extra Rotatable Filter Stage", "K2.0013460", "https://shop.arri.com/LMB-4x5-Pro-Set/KK.0015177", kind="Accessory"),
        _sp("LMB Filter Frame 4x5.65/4x4", "K2.0021499", "https://www.arri.com/en/cine-systems/mechanical-accessories/matte-box/lmb-4x5/lmb-4x5-accessory-and-upgrade-options", kind="Accessory"),
        _sp("Rota Pola Filter Frame 4x5.65", "K2.0009434", "https://www.arri.com/en/cine-systems/mechanical-accessories/matte-box/lmb-4x5/lmb-4x5-accessory-and-upgrade-options", kind="Accessory"),
    ),
    "FLT-TIF-IRND-SET6": (
        _sp("IRND 0.3", "W45650IRND3", "https://tiffen.com/products/4-x-5-65-irnd-filter", kind="Replacement"),
        _sp("IRND 0.6", "W45650IRND6", "https://tiffen.com/products/4-x-5-65-irnd-filter", kind="Replacement"),
        _sp("IRND 0.9", "W45650IRND9", "https://tiffen.com/products/4-x-5-65-irnd-filter", kind="Replacement"),
        _sp("IRND 1.2", "W45650IRND12", "https://tiffen.com/products/4-x-5-65-irnd-filter", kind="Replacement"),
        _sp("IRND 1.5", "W45650IRND15", "https://tiffen.com/products/4-x-5-65-irnd-filter", kind="Replacement"),
        _sp("IRND 1.8", "W45650IRND18", "https://tiffen.com/products/4-x-5-65-irnd-filter", kind="Replacement"),
    ),
    "LNS-ZEISS-SUP-50": (
        _sp("IMS LPL XD mount set 25-100mm", "000000-2271-441", "https://www.zeiss.com/content/dam/pno/downloads/cine-lenses/manuals/mount-change-instructions/manual-mount-change-instructions-zeiss-supreme-prime-lenses.pdf", kind="Accessory"),
    ),
    "LC-CHM-MQ500": (
        _sp("Flight case for MQ500 Stadium", "0100-0610", "https://www.chamsys.at/downloads/MQ500.pdf", kind="Case / Foam"),
    ),
    "LC-CHM-MQ70": (
        _sp("Flight case for MagicQ Compact Console", "0100-0061", "https://www.psp.rs/public/Download/compact.pdf", kind="Case / Foam"),
    ),
    "LC-CHM-MQ60": (
        _sp("Flight case for MagicQ MQ40/60", "0100-0061", "https://media.musson.com/mti/docs/m/a/magicq-compact_brochure.pdf", kind="Case / Foam"),
    ),
    "LNS-SIGMA-FF-SET5": (
        _sp("PMC-002 hard case", "PMC-002", "https://www.filmtools.com/sigma-t1-5-ff-high-speed-5-prime-lens-kit-with-case-canon-ef-mount-wzv966.html", kind="Case / Foam"),
    ),
}


def spare_parts_for(product: dict, category: str | None = None) -> list[dict]:
    from av_rental.catalog_spare_parts_deep import DEEP_SPARES
    from av_rental.catalog_spare_parts_grip import GRIP_SPARES
    from av_rental.catalog_spare_parts_legacy import LEGACY_SPARES
    from av_rental.catalog_spare_parts_power import POWER_SPARES

    code = (product.get("product_code") or "").strip().upper()
    rows = (
        tuple(EXPLICIT_SPARES.get(code) or ())
        + tuple(LEGACY_SPARES.get(code) or ())
        + tuple(DEEP_SPARES.get(code) or ())
        + tuple(GRIP_SPARES.get(code) or ())
        + tuple(POWER_SPARES.get(code) or ())
    )
    if not rows:
        return []
    seen: set[str] = set()
    out: list[dict] = []
    for row in rows:
        item = dict(row)
        key = (item.get("manufacturer_part_no") or "").strip().upper()
        if key and key in seen:
            continue
        if key:
            seen.add(key)
        item.setdefault("compatible_with", "")
        item.setdefault("typical_replacement", 1 if item.get("spare_kind") in {"Lamp", "Consumable"} else 0)
        out.append(item)
    return out


def spare_parts_map(products: tuple[dict, ...] | list[dict]) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for product in products:
        rows = spare_parts_for(product)
        if rows:
            out[product["product_code"]] = rows
    return out


def spare_part_stats(products: tuple[dict, ...] | list[dict]) -> dict[str, int]:
    mapping = spare_parts_map(products)
    total = verified = unverified = 0
    for rows in mapping.values():
        for row in rows:
            total += 1
            if int(row.get("part_number_unverified") or 0) or not (row.get("manufacturer_part_no") or "").strip():
                unverified += 1
            else:
                verified += 1
    return {
        "products_with_spares": len(mapping),
        "spare_parts": total,
        "verified_part_numbers": verified,
        "unverified_part_numbers": unverified,
    }
