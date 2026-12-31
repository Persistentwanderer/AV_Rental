"""Deeper manufacturer spare-part trees for catalogue SKUs.

Every row has a manufacturer part number and a source URL. Shared parts are
listed on each compatible SKU and name the other SKUs in compatible_with.
"""

from __future__ import annotations

from av_rental.catalog_spare_parts import _sp

ARRI_CAT = "https://www.arri.com/resource/blob/155372/f719760ab0b5b5cbdbd703db9d77878e/arri-lighting-americas-product-catalog-2024-en-v1-0-data.pdf"
ARRI_X = "https://www.arri.com/en/lighting/led-panel-lights/skypanel-x/accessories"
ARRI_A35 = "https://www.arri.com/resource/blob/410964/8c471b4b4f621ff613980da56873e859/alexa-35-sup-6-2-0-user-manual-en-data.pdf"
ARRI_VF = "https://shop.arri.com/Cable-VF-2m-6.5ft/K2.0023944"
KINO_F31 = "https://kinoflo.com/wp-content/uploads/2022/07/CFX-F31.pdf"
KINO_450 = "https://kinoflo.com/wp-content/uploads/2022/07/CEL_450QU.pdf"
KINO_T44 = "https://kinoflo.com/wp-content/uploads/2022/07/3100118-Rev-F-FreeStyle-T44-T24-Op-Manual-02-01-2025.pdf"
KINO_I87 = "https://kinoflo.com/wp-content/uploads/2022/07/3100066-Rev-A-IMAGE-87-47-DMX-Rev-6-12-2013-Web-Quality-1.pdf"
SEN_416 = "https://docs.cloud.sennheiser.com/en-us/mkh-416-mkh-418-s/info-accessories.html"
SEN_416_MAN = "https://docs.cloud.sennheiser.com/en-us/mkh-416-mkh-418-s/mkh-416-mkh-418-s_instruction_manual_02_2026_en.pdf"
SEN_50 = "https://spares.sennheiser.com/de-de/catalog/product/003109-mkh-50-p48"
SEN_8060 = "https://spares.sennheiser.com/fr-fr/catalog/product/506292-mkh-8060"
SEN_8060_DOC = "https://docs.cloud.sennheiser.com/en-us/mkh-8000/windshields.html"
SHURE_AD2 = "https://pubs.shure.com/view/guide/AD2/en-US.pdf"
SD_833 = "https://www.sounddevices.com/products/833"
SD_PSU = "https://www.sounddevices.com/accessories/psu60wta4"
SACH_FT = "https://www.sachtler.com/wp-content/uploads/2023/06/sachtler-flowtech-75100-tripod-user-guide.pdf"
SACH_PAN = "https://www.sachtler.com/en/product-category/accessories/pan-bars/"
OCON_2560 = "https://www.ocon.com/products/fluid-heads/2560/"
OCON_GUIDE = "https://www.ocon.com/wp-content/uploads/2016/04/2560-User-Guide-APR16.pdf"
MSE_HEAD = "https://www.msegrip.com/products/2-5-hollywood-grip-head"
MSE_FRONT = "https://www.msegrip.com/products/pn-54044-front-2-5-grip-head"
MSE_REAR = "https://www.msegrip.com/products/pn-54045-rear-2-5-grip-head"
MSE_TOP = "https://www.msegrip.com/products/pn-2002-leg-wmt-top-c-std"
MSE_MID = "https://www.msegrip.com/products/pn-2001-leg-wmt-mid-c-std"
MSE_ARM = "https://www.msegrip.com/products/hollywood-arms-copy"
AST_FP1 = "https://astera-led.com/products/power-supply-for-helios-titan-tube/"
AST_CASE = "https://astera-led.com/products/charging-case-for-titan-tube/"
AST_AX5 = "https://astera-led.com/products/charging-plate-for-8-x-ax5/"
APU_HEAD = "https://aputure.com/en-US/products/ls-600d-pro-lamp-head"
APU_CABLE = "https://aputure.com/en-US/products/aputure-neutrik-power-con-cable-6m?Title=Default+Title"
AVG_SPACER = "https://avenger-grip-spares.com/en/rd01019-spacer-assembly-for-grip-head"
ZEISS_CP3 = "https://www.zeiss.com/content/dam/pno/downloads/cine-lenses/manuals/mount-change-instructions/manual-mount-change-instructions-zeiss-compact-prime-cp3-lenses.pdf"
MANF_087 = "https://www.manfrotto.com/media/downloadable/sparepart/087NW_FASTENERS_20260514.pdf"

SKY = "LT-ARRI-S30C, LT-ARRI-S60C, LT-ARRI-S120C"
A35 = "CAM-ARRI-ALEXA35, CAM-ARRI-ALEXA35X"
CP3 = "LNS-ZEISS-CP3-18, LNS-ZEISS-CP3-25, LNS-ZEISS-CP3-35, LNS-ZEISS-CP3-50, LNS-ZEISS-CP3-85, LNS-ZEISS-CP3-100, LNS-ZEISS-CP3-135"


def _sky_shared(compat: str) -> tuple[dict, ...]:
    return (
        _sp("SkyPanel Remote", "L2.0022690", ARRI_CAT, kind="Accessory", compatible_with=compat),
        _sp("SkyPanel Remote USB cable 5 m", "L2.0013861", ARRI_CAT, kind="Cable", compatible_with=compat),
        _sp("SkyPanel Remote carrying pouch", "L2.0013945", ARRI_CAT, kind="Accessory", compatible_with=compat),
        _sp("DC cable 0.5 m XLR3", "L2.0007492", ARRI_CAT, kind="Cable", compatible_with=SKY),
        _sp("DC cable 1 m XLR3", "L2.0007491", ARRI_CAT, kind="Cable", compatible_with=SKY),
        _sp("DC cable 3 m XLR3", "L2.0007493", ARRI_CAT, kind="Cable", compatible_with=SKY),
        _sp("DC cable 10 m XLR3", "L2.0007494", ARRI_CAT, kind="Cable", compatible_with=SKY),
        _sp("DC cable 15 m XLR3", "L2.0007860", ARRI_CAT, kind="Cable", compatible_with=SKY),
        _sp("Mains cable 3 m powerCON TRUE1 Edison", "L2.0007515", ARRI_CAT, kind="Cable", compatible_with=SKY),
        _sp("Mains cable 3 m powerCON TRUE1 bare ends", "L2.0005974", ARRI_CAT, kind="Cable", compatible_with=SKY),
        _sp("Daisy chain cable 3 m powerCON TRUE1", "L2.0012548", ARRI_CAT, kind="Cable", compatible_with=SKY),
        _sp("Safety cable with carabiner", "L2.0005271", ARRI_CAT, kind="Accessory", compatible_with=SKY),
        _sp("Center mount yoke", "L2.0008078", ARRI_CAT, kind="Mount / Clamp", compatible_with=SKY),
        _sp("SkyPanel side handles, pair", "L2.0014136", ARRI_CAT, kind="Accessory", compatible_with=SKY),
        _sp("Rail mount adapter for SkyPanel PSU", "L2.0008082", ARRI_CAT, kind="Mount / Clamp", compatible_with=SKY),
        _sp("Super clamp adapter for SkyPanel PSU", "L2.0006921", ARRI_CAT, kind="Mount / Clamp", compatible_with="LT-ARRI-S30C, LT-ARRI-S60C, LT-ARRI-S120C, LT-ARRI-S360C"),
        _sp("B-Mount battery adapter plate", "L2.0033989", ARRI_CAT, kind="Power", compatible_with=SKY),
        _sp("V-Mount battery adapter plate", "L2.0008070", ARRI_CAT, kind="Power", compatible_with=SKY),
        _sp("Chimera universal brackets for SkyPanel", "L2.0015977", ARRI_CAT, kind="Mount / Clamp", compatible_with=SKY),
    )


DEEP_SPARES: dict[str, tuple[dict, ...]] = {
    "LT-ARRI-S30C": _sky_shared("LT-ARRI-S30C")
    + (
        _sp("Intensifier S30-C", "L2.0007823", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("FlexDoor S30", "L2.0013877", ARRI_CAT, kind="Accessory"),
        _sp("4-chamber eggcrate S30", "L2.0008048", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("Honeycomb 60 deg S30", "L2.0008064", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("Honeycomb 30 deg S30", "L2.0008065", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("Snoot S30", "L2.0008019", ARRI_CAT, kind="Accessory"),
        _sp("Extra diffusion slot S30", "L2.0008189", ARRI_CAT, kind="Accessory"),
        _sp("SkyBender S30-C", "L2.0010271", ARRI_CAT, kind="Accessory"),
        _sp("DoPchoice SnapBag S30", "L2.0008141", ARRI_CAT, kind="Accessory"),
        _sp("DoPchoice SnapGrid 40 deg S30", "L2.0008142", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("Chimera Lightbank with brackets S30", "L2.0021388", ARRI_CAT, kind="Accessory"),
        _sp("Double vertical yoke S30", "L2.0008184", ARRI_CAT, kind="Mount / Clamp"),
        _sp("Stirrup manual S30", "L2.0007929", ARRI_CAT, kind="Mount / Clamp"),
        _sp("Molded case S30", "L2.0010639", ARRI_CAT, kind="Case / Foam"),
        _sp("Accessory bag S30", "L2.0008309", ARRI_CAT, kind="Case / Foam"),
        _sp("Power supply S30 blue/silver", "L2.0007735", ARRI_CAT, kind="Power"),
    ),
    "LT-ARRI-S60C": _sky_shared("LT-ARRI-S60C, LT-ARRI-S60-SNAP")
    + (
        _sp("FlexDoor S60", "L2.0013878", ARRI_CAT, kind="Accessory"),
        _sp("8-chamber eggcrate S60", "L2.0007977", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("Honeycomb 60 deg S60", "L2.0008058", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("Honeycomb 30 deg S60", "L2.0008059", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("Snoot S60", "L2.0007999", ARRI_CAT, kind="Accessory"),
        _sp("Extra diffusion slot S60", "L2.0008188", ARRI_CAT, kind="Accessory"),
        _sp("SkyBender S60-C", "L2.0009611", ARRI_CAT, kind="Accessory"),
        _sp("DoPchoice SnapBag S60", "L2.0008145", ARRI_CAT, kind="Accessory"),
        _sp("DoPchoice SnapGrid 40 deg S60", "L2.0008144", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("Chimera Lightbank with brackets S60", "L2.0021389", ARRI_CAT, kind="Accessory"),
        _sp("Double vertical yoke S60", "L2.0008098", ARRI_CAT, kind="Mount / Clamp"),
        _sp("Stirrup manual S60", "L2.0008629", ARRI_CAT, kind="Mount / Clamp"),
        _sp("Molded case S60", "L2.0015848", ARRI_CAT, kind="Case / Foam"),
        _sp("Accessory bag S60", "L2.0008306", ARRI_CAT, kind="Case / Foam"),
        _sp("Rain cover S60", "L2.0042990", ARRI_CAT, kind="Accessory"),
        _sp("Power supply S60/S120 blue/silver", "L2.0012491", ARRI_CAT, kind="Power", compatible_with="LT-ARRI-S60C, LT-ARRI-S120C"),
        _sp("Operating pole", "L2.0005113", ARRI_CAT, kind="Accessory", compatible_with="LT-ARRI-S60C, LT-ARRI-S120C, LT-ARRI-L7CPLUS"),
    ),
    "LT-ARRI-S60-SNAP": (
        _sp("Standard Diffusion S60-C", "L2.0003345", ARRI_CAT, kind="Optic / Diffusion", compatible_with="LT-ARRI-S60C"),
        _sp("4-leaf barndoor S60", "L2.0007530", ARRI_CAT, kind="Accessory", compatible_with="LT-ARRI-S60C"),
        _sp("SkyPanel S60/S120 PSU black", "L2.0012492", ARRI_CAT, kind="Power", compatible_with="LT-ARRI-S60C, LT-ARRI-S120C"),
        _sp("Rain cover S60", "L2.0042990", ARRI_CAT, kind="Accessory", compatible_with="LT-ARRI-S60C"),
    ),
    "LT-ARRI-S120C": _sky_shared("LT-ARRI-S120C")
    + (
        _sp("Standard Diffusion S120-C", "L2.0009501", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("Heavy Diffusion S120-C", "L2.0009500", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("Lite Diffusion S120-C", "L2.0009502", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("Intensifier S120-C", "L2.0009503", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("4-leaf barndoor S120-C", "L2.0010114", ARRI_CAT, kind="Accessory"),
        _sp("FlexDoor S120-C", "L2.0012922", ARRI_CAT, kind="Accessory"),
        _sp("16-chamber eggcrate S120-C", "L2.0009690", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("Honeycomb 60 deg S120-C", "L2.0009561", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("Honeycomb 30 deg S120-C", "L2.0009562", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("Spill frame S120-C", "L2.0012833", ARRI_CAT, kind="Accessory"),
        _sp("SkyBender S120-C", "L2.0010352", ARRI_CAT, kind="Accessory"),
        _sp("DoPchoice SnapBag S120-C", "L2.0010383", ARRI_CAT, kind="Accessory"),
        _sp("DoPchoice SnapGrid 40x60 deg S120-C", "L2.0010382", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("Chimera Lightbank with brackets S120-C", "L2.0013180", ARRI_CAT, kind="Accessory"),
        _sp("Double vertical yoke S120-C", "L2.0010180", ARRI_CAT, kind="Mount / Clamp"),
        _sp("Stirrup manual S120-C", "L2.0010151", ARRI_CAT, kind="Mount / Clamp"),
        _sp("Molded case S120-C", "L2.0013694", ARRI_CAT, kind="Case / Foam"),
        _sp("Power supply S60/S120 black", "L2.0012492", ARRI_CAT, kind="Power", compatible_with="LT-ARRI-S60C, LT-ARRI-S120C"),
    ),
    "LT-ARRI-S360C": (
        _sp("Heavy Diffusion S360-C", "L2.0015013", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("Lite Diffusion S360-C", "L2.0015016", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("Honeycomb 60 deg S360-C", "L2.0014979", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("Honeycomb 30 deg S360-C", "L2.0014978", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("DoPchoice SnapGrid 40 deg S360-C", "L2.0016383", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("DoPchoice SnapBox S360-C", "L2.0016382", ARRI_CAT, kind="Accessory"),
        _sp("DoPchoice SnapBag 6x6 S360-C", "L2.0020278", ARRI_CAT, kind="Accessory"),
        _sp("Chimera POP Bank S360-C", "L2.0033950", ARRI_CAT, kind="Accessory"),
        _sp("Short yoke S360-C", "L2.0015929", ARRI_CAT, kind="Mount / Clamp"),
        _sp("DC cable 5 m 4-pin 30A S360-C", "L2.0016030", ARRI_CAT, kind="Cable"),
        _sp("DC cable 10 m 4-pin 30A S360-C", "L2.0016031", ARRI_CAT, kind="Cable"),
        _sp("Mains cable 3 m powerCON 32A Edison", "L2.0015785", ARRI_CAT, kind="Cable"),
        _sp("Hard case S360-C", "L2.0016354", ARRI_CAT, kind="Case / Foam"),
        _sp("Power supply S360-C", "L2.0015249", ARRI_CAT, kind="Power"),
        _sp("SkyPanel Remote", "L2.0022690", ARRI_CAT, kind="Accessory", compatible_with="LT-ARRI-S30C, LT-ARRI-S60C, LT-ARRI-S120C"),
        _sp("Super clamp adapter for SkyPanel PSU", "L2.0006921", ARRI_CAT, kind="Mount / Clamp", compatible_with=SKY),
    ),
    "LT-ARRI-SKYPANELX21": (
        _sp("X21 HyPer Optic", "L2.0048580", ARRI_X, kind="Optic / Diffusion"),
        _sp("X21 Dome", "L2.0048643", ARRI_X, kind="Optic / Diffusion"),
        _sp("S60 Adapter for X21", "L2.0048578", ARRI_X, kind="Accessory"),
        _sp("Beam Enhancer Filter for X21 HyPer Optic", "L2.0049578", ARRI_X, kind="Optic / Diffusion"),
        _sp("DoPchoice SNAPBAG for X21", "L2.0049580", ARRI_X, kind="Accessory"),
        _sp("DoPchoice SNAPGRID 30 deg for X21", "L2.0049582", ARRI_X, kind="Optic / Diffusion"),
        _sp("DoPchoice SNAPBOX SNOOT for X21", "L2.0049585", ARRI_X, kind="Accessory"),
        _sp("DoPchoice SNAPGRID 40 deg for SNAPBAG X21 and S60", "L2.0008143", ARRI_X, kind="Optic / Diffusion", compatible_with="LT-ARRI-S60C"),
        _sp("Standard Diffusion S60-C, used with S60 Adapter", "L2.0003345", ARRI_X, kind="Optic / Diffusion", compatible_with="LT-ARRI-S60C"),
        _sp("Honeycomb 60 deg S60, used with S60 Adapter", "L2.0008058", ARRI_X, kind="Optic / Diffusion", compatible_with="LT-ARRI-S60C"),
    ),
    "LT-ARRI-L7CPLUS": (
        _sp("4-leaf barndoor True Blue 197 mm", "L2.39670.0", ARRI_CAT, kind="Accessory"),
        _sp("8-leaf barndoor True Blue 197 mm", "L2.39700.0", ARRI_CAT, kind="Accessory"),
        _sp("Filter frame 197 mm", "L2.79690.0", ARRI_CAT, kind="Accessory"),
        _sp("Snoot 197 mm", "L2.79680.0", ARRI_CAT, kind="Accessory"),
        _sp("7 3/4 in full single scrim", "L2.0005096", ARRI_CAT, kind="Optic / Diffusion", typical_replacement=1),
        _sp("7 3/4 in half single scrim", "L2.0005097", ARRI_CAT, kind="Optic / Diffusion", typical_replacement=1),
        _sp("7 3/4 in full double scrim", "L2.0005098", ARRI_CAT, kind="Optic / Diffusion", typical_replacement=1),
        _sp("7 3/4 in half double scrim", "L2.0005099", ARRI_CAT, kind="Optic / Diffusion", typical_replacement=1),
        _sp("Scrim bag 6 5/8 to 7 3/4 in", "L2.0005251", ARRI_CAT, kind="Case / Foam"),
        _sp("Junior pipe clamp", "L2.0005282", ARRI_CAT, kind="Mount / Clamp"),
        _sp("Mains cable powerCON TRUE1 1.5 m bare ends", "L2.0001485", ARRI_CAT, kind="Cable"),
        _sp("Mains cable powerCON TRUE1 7 m Edison", "L2.0001487", ARRI_CAT, kind="Cable"),
        _sp("Lamphead case L7", "L2.0005165", ARRI_CAT, kind="Case / Foam"),
        _sp("Safety cable with carabiner", "L2.0005271", ARRI_CAT, kind="Accessory"),
        _sp("SkyPanel Remote", "L2.0022690", ARRI_CAT, kind="Accessory", compatible_with=SKY),
        _sp("SkyPanel Remote USB cable 5 m", "L2.0013861", ARRI_CAT, kind="Cable", compatible_with=SKY),
    ),
    "LC-ARRI-SKYREMOTE": (
        _sp("SkyPanel Remote USB cable 5 m", "L2.0013861", ARRI_CAT, kind="Cable", compatible_with=SKY),
        _sp("SkyPanel Remote carrying pouch", "L2.0013945", ARRI_CAT, kind="Accessory", compatible_with=SKY),
    ),
    "LT-ARRI-ORBITER": (
        _sp("Orbiter Fresnel lens 15-65 deg", "L2.0039436", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("Orbiter Projection optic 25 deg", "L2.0033549", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("Orbiter Projection optic 35 deg", "L2.0033550", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("Orbiter Beam", "L2.0048438", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("Orbiter Dome Mini", "L2.0039438", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("Orbiter glass cover", "L2.0039439", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("8-leaf barndoor 168 mm", "L2.79500.0", ARRI_CAT, kind="Accessory"),
        _sp("Snoot 168 mm", "L2.79480.0", ARRI_CAT, kind="Accessory"),
        _sp("4-leaf barndoor True Blue 245 mm", "L2.39870.0", ARRI_CAT, kind="Accessory"),
        _sp("4-leaf barndoor True Blue 344 mm", "L2.40950.0", ARRI_CAT, kind="Accessory", compatible_with="LT-ARRI-M18"),
        _sp("Orbiter manual yoke with spigot", "L2.0034025", ARRI_CAT, kind="Mount / Clamp"),
        _sp("Cable for control panel 15 m", "L2.0033800", ARRI_CAT, kind="Cable"),
        _sp("Control panel pouch", "L2.0033796", ARRI_CAT, kind="Accessory"),
        _sp("Orbiter rain cover", "L2.0037805", ARRI_CAT, kind="Accessory"),
        _sp("Orbiter docking ring", "L2.0039421", ARRI_CAT, kind="Mount / Clamp"),
        _sp("Orbiter hard case", "L2.0034626", ARRI_CAT, kind="Case / Foam"),
        _sp("DoPchoice SnapBag S for Orbiter", "L2.0033840", ARRI_CAT, kind="Accessory"),
        _sp("Chimera Lightbank S for Orbiter", "L2.0033839", ARRI_CAT, kind="Accessory"),
        _sp("Mains cable powerCON TRUE1 7 m Edison", "L2.0001487", ARRI_CAT, kind="Cable"),
        _sp("Accessories protection cap", "L2.0048935", ARRI_CAT, kind="Accessory"),
    ),
    "LT-ARRI-M18": (
        _sp("Frosted glass 330 mm", "L2.0001006", ARRI_CAT, kind="Optic / Diffusion"),
        _sp("13 in full single scrim", "L2.0005069", ARRI_CAT, kind="Optic / Diffusion", typical_replacement=1),
        _sp("13 in full double scrim", "L2.0005071", ARRI_CAT, kind="Optic / Diffusion", typical_replacement=1),
        _sp("Scrim bag 13 to 15.5 in", "L2.0005253", ARRI_CAT, kind="Case / Foam"),
        _sp("25 ft head-to-ballast cable 575-1800 W", "L2.0005059", ARRI_CAT, kind="Cable"),
        _sp("50 ft head-to-ballast cable 575-1800 W", "L2.0005060", ARRI_CAT, kind="Cable"),
        _sp("1200 W single-ended HMI lamp", "L2.0005068", ARRI_CAT, kind="Lamp"),
        _sp("EB MAX 1.8 ballast VEAM", "L2.0014189", ARRI_CAT, kind="Power"),
    ),
    "LT-ARRI-M40": (
        _sp("EB MAX 2.5/4 ballast", "L2.0019423", ARRI_CAT, kind="Power"),
        _sp("4-leaf barndoor True Blue 413 mm", "L2.41200.0", ARRI_CAT, kind="Accessory"),
        _sp("15 5/8 in full single scrim", "L2.0005157", ARRI_CAT, kind="Optic / Diffusion", typical_replacement=1),
        _sp("15 5/8 in full double scrim", "L2.0005158", ARRI_CAT, kind="Optic / Diffusion", typical_replacement=1),
        _sp("Spill ring 400 mm", "L2.37305.0", ARRI_CAT, kind="Accessory"),
        _sp("25 ft head-to-ballast cable 2500/4000 W", "L2.0005081", ARRI_CAT, kind="Cable"),
        _sp("50 ft head-to-ballast cable 2500/4000 W", "L2.0005082", ARRI_CAT, kind="Cable"),
        _sp("2500 W single-ended HMI lamp", "L2.0005083", ARRI_CAT, kind="Lamp"),
        _sp("4000 W single-ended HMI lamp", "L2.0005147", ARRI_CAT, kind="Lamp"),
        _sp("Scrim bag 13 to 15.5 in", "L2.0005253", ARRI_CAT, kind="Case / Foam", compatible_with="LT-ARRI-M18"),
    ),
    "LT-ARRI-M90": (
        _sp("EB MAX 6/9 ballast", "L2.0019425", ARRI_CAT, kind="Power"),
        _sp("4-leaf barndoor 584 mm", "L2.37560.0", ARRI_CAT, kind="Accessory"),
        _sp("22 1/2 in full single scrim", "L2.0004049", ARRI_CAT, kind="Optic / Diffusion", typical_replacement=1),
        _sp("22 1/2 in full double scrim", "L2.0004050", ARRI_CAT, kind="Optic / Diffusion", typical_replacement=1),
        _sp("Scrim bag", "L2.0005255", ARRI_CAT, kind="Case / Foam"),
        _sp("Spill ring 571 mm", "L2.37561.0", ARRI_CAT, kind="Accessory"),
        _sp("25 ft head-to-ballast cable 6000/9000 W", "L2.0005175", ARRI_CAT, kind="Cable"),
        _sp("50 ft head-to-ballast cable 6000/9000 W", "L2.0005176", ARRI_CAT, kind="Cable"),
        _sp("6000 W single-ended HMI lamp", "L2.0005179", ARRI_CAT, kind="Lamp"),
        _sp("9000 W single-ended HMI lamp", "L2.0005269", ARRI_CAT, kind="Lamp"),
    ),
    "CAM-ARRI-ALEXA35": (
        _sp("Cable VF 2 m", "K2.0023944", ARRI_VF, kind="Cable", compatible_with=A35),
        _sp("Cable VF 10 m", "K2.0023945", ARRI_A35, kind="Cable", compatible_with=A35),
        _sp("Camera power cable KC50-S 2 m", "K2.75007.0", ARRI_A35, kind="Cable", compatible_with=A35),
        _sp("Camera power cable KC50-SP-S", "K2.0001275", ARRI_A35, kind="Cable", compatible_with=A35),
        _sp("Audio connector cable", "K2.0023988", ARRI_A35, kind="Cable"),
        _sp("ARRI LPL Mount LBUS", "K2.0018983", ARRI_A35, kind="Mount / Clamp", compatible_with=A35),
        _sp("PL-to-LPL Adapter", "K2.0016936", ARRI_A35, kind="Mount / Clamp", compatible_with="CAM-ARRI-ALEXA35, CAM-ARRI-ALEXA35X, LNS-ARRI-LPL-PL"),
        _sp("PL Mount LBUS", "K2.0042651", ARRI_A35, kind="Mount / Clamp", compatible_with=A35),
        _sp("PL Mount Hirose", "K2.0042652", ARRI_A35, kind="Mount / Clamp", compatible_with=A35),
        _sp("EF Mount LBUS", "K2.0019965", ARRI_A35, kind="Mount / Clamp", compatible_with=A35),
        _sp("B-Mount battery adapter", "K2.0023751", ARRI_A35, kind="Power", compatible_with=A35),
        _sp("B-Mount adapter plate", "K2.0024113", ARRI_A35, kind="Power", compatible_with=A35),
        _sp("Balance Utility Dovetail BUD-1", "K2.0034180", ARRI_A35, kind="Mount / Clamp", compatible_with=A35),
        _sp("Bridge Plate BP-8", "K2.0031436", ARRI_A35, kind="Mount / Clamp", compatible_with="RIG-ARRI-BP8"),
        _sp("Bottom Plate 300 mm", "K2.0015896", ARRI_A35, kind="Mount / Clamp", compatible_with="RIG-ARRI-DOVETAIL12"),
        _sp("Center Camera Handle CCH-5", "K2.0023519", ARRI_A35, kind="Accessory", compatible_with=A35),
        _sp("Viewfinder Mounting Bracket VMB-5", "K2.0033859", ARRI_A35, kind="Mount / Clamp", compatible_with=A35),
        _sp("Mini Viewfinder Bracket MVB-1", "K2.0006140", ARRI_A35, kind="Mount / Clamp", compatible_with="CAM-ARRI-ALEXA35, CAM-ARRI-MINILF"),
        _sp("Camera Side Bracket CSB-1L", "K2.0033573", ARRI_A35, kind="Mount / Clamp"),
        _sp("Camera Side Bracket CSB-1R", "K2.0033571", ARRI_A35, kind="Mount / Clamp"),
        _sp("Monitor Arm MAC-1", "K2.0048394", ARRI_A35, kind="Mount / Clamp"),
        _sp("External Power Adapter EPA-1", "K2.0034205", ARRI_A35, kind="Power"),
        _sp("Multi Viewfinder MVF-2", "K2.0020916", ARRI_A35, kind="Accessory", compatible_with="EVF-ARRI-MVF2, CAM-ARRI-MINILF"),
    ),
    "CAM-ARRI-ALEXA35X": (
        _sp("Multi Viewfinder MVF-2", "K2.0020916", ARRI_A35, kind="Accessory", compatible_with="CAM-ARRI-ALEXA35, EVF-ARRI-MVF2"),
        _sp("Cable VF Right Angle 0.5 m", "K2.0042857", ARRI_A35, kind="Cable", compatible_with="CAM-ARRI-ALEXA35"),
        _sp("Cable VF 0.5 m", "K2.0023943", "https://shop.arri.com/Cable-VF-0.5m-1.5ft/K2.0023943", kind="Cable", compatible_with="CAM-ARRI-ALEXA35, CAM-ARRI-MINILF"),
        _sp("Cable VF 2 m", "K2.0023944", ARRI_VF, kind="Cable", compatible_with=A35),
        _sp("ARRI LPL Mount LBUS", "K2.0018983", ARRI_A35, kind="Mount / Clamp", compatible_with="CAM-ARRI-ALEXA35"),
        _sp("PL-to-LPL Adapter", "K2.0016936", ARRI_A35, kind="Mount / Clamp", compatible_with="CAM-ARRI-ALEXA35, LNS-ARRI-LPL-PL"),
        _sp("PL Mount Hirose", "K2.0042652", ARRI_A35, kind="Mount / Clamp", compatible_with="CAM-ARRI-ALEXA35"),
        _sp("B-Mount battery adapter", "K2.0023751", ARRI_A35, kind="Power", compatible_with="CAM-ARRI-ALEXA35"),
        _sp("Balance Utility Dovetail BUD-1", "K2.0034180", ARRI_A35, kind="Mount / Clamp", compatible_with="CAM-ARRI-ALEXA35"),
        _sp("Camera power cable KC50-S 2 m", "K2.75007.0", ARRI_A35, kind="Cable", compatible_with="CAM-ARRI-ALEXA35"),
    ),
    "CAM-ARRI-MINILF": (
        _sp("Cable VF 2 m", "K2.0023944", ARRI_VF, kind="Cable", compatible_with=A35),
        _sp("Mini Viewfinder Bracket MVB-1", "K2.0006140", ARRI_A35, kind="Mount / Clamp", compatible_with="CAM-ARRI-ALEXA35"),
    ),
    "EVF-ARRI-MVF2": (
        _sp("Cable VF 2 m", "K2.0023944", ARRI_VF, kind="Cable", compatible_with=A35),
        _sp("Cable VF 10 m", "K2.0023945", ARRI_A35, kind="Cable", compatible_with=A35),
    ),
    "LNS-ARRI-LPL-PL": (
        _sp("PL-to-LPL Adapter", "K2.0016936", ARRI_A35, kind="Mount / Clamp", compatible_with=A35),
    ),
    "RIG-ARRI-BP8": (
        _sp("Bridge Plate BP-8", "K2.0031436", ARRI_A35, kind="Replacement", compatible_with="CAM-ARRI-ALEXA35"),
        _sp("Bridge Plate Adapter BPA-6", "K2.0024745", ARRI_A35, kind="Mount / Clamp"),
    ),
    "RIG-ARRI-DOVETAIL12": (
        _sp("Bottom Plate 300 mm / 12 in", "K2.0015896", ARRI_A35, kind="Replacement", compatible_with="CAM-ARRI-ALEXA35"),
    ),
    "LT-KINO-FREESTYLE31": (
        _sp("PinSnap button FreeStyle", "2150025", KINO_F31, kind="Replacement"),
        _sp("LED platen KLED 30", "1400008", KINO_F31, kind="Replacement"),
        _sp("Velcro strap 1.5 x 16 in", "2110012", KINO_F31, kind="Consumable"),
        _sp("FreeStyle 21/31 mating plate", "5160018", KINO_F31, kind="Mount / Clamp"),
        _sp("FreeStyle 31 fixture chassis", "5160042", KINO_F31, kind="Replacement"),
        _sp("Diffuser KLED 31", "5340004", KINO_F31, kind="Optic / Diffusion", typical_replacement=1),
        _sp("FreeStyle 31 platen heatsink", "5160092", KINO_F31, kind="Replacement"),
        _sp("Frame corner left", "5160114", KINO_F31, kind="Replacement"),
        _sp("Frame corner right", "5160115", KINO_F31, kind="Replacement"),
        _sp("FreeStyle 31 LED harness", "6260034", KINO_F31, kind="Cable"),
        _sp("Fixture wire repair kit silver", "EXP-FXRS", KINO_F31, kind="Cable"),
        _sp("FreeStyle 31 louver 90 deg", "LVR-SL390-P", KINO_F31, kind="Optic / Diffusion"),
        _sp("Wire channel repair kit silver", "PRT-FIX-SL3", KINO_F31, kind="Replacement"),
        _sp("LED fixture accessory slider 4-pack", "PRT-FS100", KINO_F31, kind="Accessory"),
    ),
    "LT-KINO-CELEB450Q": (
        _sp("Celeb 450Q diffuser panel", "4010044", KINO_450, kind="Optic / Diffusion", typical_replacement=1),
        _sp("Celeb LED/RGB panel version 3.0", "4010054", KINO_450, kind="Replacement"),
        _sp("LED control bezel", "5160102", KINO_450, kind="Replacement"),
        _sp("LED encoder", "6800235", KINO_450, kind="Replacement"),
        _sp("LED power module", "6800241", KINO_450, kind="Power"),
        _sp("Dual LED controller with Timo antenna", "6800251", KINO_450, kind="Replacement"),
        _sp("Celeb 450Q yoke assembly", "7010048", KINO_450, kind="Mount / Clamp"),
        _sp("Celeb frame bracket assembly 1", "FRB-C1", KINO_450, kind="Mount / Clamp"),
        _sp("Celeb frame bracket assembly 2", "FRB-C2", KINO_450, kind="Mount / Clamp"),
        _sp("Celeb 450Q louver 90 deg", "LVR-CE490-QP", KINO_450, kind="Optic / Diffusion"),
        _sp("Celeb accessory slider 4-pack", "PRT-CE100", KINO_450, kind="Accessory"),
        _sp("IEC lock power cable 12 ft 120 VAC", "PWC-L12/120", KINO_450, kind="Cable"),
        _sp("IEC lock power cable 12 ft 230 VAC", "PWC-L12/230", KINO_450, kind="Cable"),
        _sp("Screws for ballast lid, 100 pack", "PRT-SC300", KINO_450, kind="Consumable"),
    ),
    "LT-KINO-FST44": (
        _sp("FreeStyle 4 ft LED tube", "FS-48", KINO_T44, qty=4, kind="Lamp", compatible_with="LT-KINO-FS48"),
        _sp("FreeStyle/4 extension 25 ft", "X12-F425", KINO_T44, kind="Cable"),
        _sp("FreeStyle T44/T24 locking harness", "HAR-FS4", KINO_T44, kind="Cable"),
        _sp("KinoGrip 41K mount with 3/8 in pin", "MTP-KG41", KINO_T44, kind="Mount / Clamp"),
        _sp("FreeStyle 140 LED DMX controller 230U", "LED-140X-230U", KINO_T44, kind="Power"),
        _sp("FreeStyle T44 Flozier full", "DFS-4804", "https://kinoflo.com/freestyle-t44-t24-led/", kind="Optic / Diffusion"),
        _sp("FreeStyle T44 reflector", "REF-F481", "https://kinoflo.com/freestyle-t44-t24-led/", kind="Optic / Diffusion"),
        _sp("FreeStyle T44 soft case", "BAG-401", "https://kinoflo.com/freestyle-t44-t24-led/", kind="Case / Foam"),
    ),
    "LT-KINO-FS48": (
        _sp("FreeStyle tube mount baby pin", "MTP-F101", KINO_T44, kind="Mount / Clamp"),
        _sp("FreeStyle/1 extension 25 ft", "X08-F125", KINO_T44, kind="Cable"),
        _sp("FreeStyle/4 to FreeStyle/1 splitter", "X12-A4", KINO_T44, kind="Cable"),
    ),
    "LT-KINO-IMG87": (
        _sp("Image 87 silver louver", "LVR-I80-S", KINO_I87, kind="Optic / Diffusion"),
        _sp("Image 87 gel frame", "GFR-I80", KINO_I87, kind="Accessory"),
        _sp("4 ft Kino KF32 lamp", "488-K32-S", KINO_I87, kind="Lamp", qty=8),
        _sp("4 ft Kino KF55 lamp", "488-K55-S", KINO_I87, kind="Lamp", qty=8),
        _sp("Junior pin assembly for yoke", "MTP-I80", KINO_I87, kind="Mount / Clamp"),
        _sp("Replacement yoke screws 10-32 x 3/8 in", "2020058", KINO_I87, kind="Consumable"),
    ),
    "LT-KINO-KF55-4": (
        _sp("4 ft Kino KF55 lamp", "488-K55-S", KINO_I87, kind="Lamp", compatible_with="LT-KINO-IMG87"),
    ),
    "LT-KINO-KF32-4": (
        _sp("4 ft Kino KF32 lamp", "488-K32-S", KINO_I87, kind="Lamp", compatible_with="LT-KINO-IMG87"),
    ),
    "AU-SEN-MKH416": (
        _sp("MZW 415 foam windshield", "000895", SEN_416_MAN, kind="Consumable"),
        _sp("MZQ 100 microphone clamp", "002155", SEN_416, kind="Mount / Clamp"),
        _sp("MZS 20-1 suspension", "003609", SEN_416, kind="Mount / Clamp"),
        _sp("MZW 60-1 windshield", "003607", SEN_416, kind="Consumable"),
        _sp("MZH 60-1 hairy cover", "003224", SEN_416, kind="Consumable"),
        _sp("MZR 8000 camera adapter", "700311", SEN_8060, kind="Mount / Clamp", compatible_with="AU-SEN-MKH8060"),
    ),
    "AU-SEN-MKH50": (
        _sp("MZW 41 windscreen", "576181", SEN_50, kind="Consumable"),
        _sp("O-ring set, 4 pieces", "576577", SEN_50, kind="Consumable"),
    ),
    "AU-SEN-MKH8060": (
        _sp("MZW 8060 windshield", "543693", SEN_8060, kind="Consumable"),
        _sp("MZE 8060 extension tube 60 cm", "700308", SEN_8060, kind="Accessory"),
        _sp("MZE 8120 extension tube 120 cm", "700309", SEN_8060, kind="Accessory"),
        _sp("MZG 8000 swivel", "700307", SEN_8060, kind="Mount / Clamp"),
        _sp("MZGE 8000 tube connector", "700310", SEN_8060, kind="Mount / Clamp"),
        _sp("MZR 8000 camera adapter", "700311", SEN_8060, kind="Mount / Clamp"),
        _sp("MZW 20-1 basket windshield", "003606", SEN_8060_DOC, kind="Consumable"),
        _sp("MZH 20-1 hairy cover", "003610", SEN_8060_DOC, kind="Consumable"),
    ),
    "AU-SHU-AD2": (
        _sp("SB900C rechargeable battery", "SB900C", SHURE_AD2, kind="Power", typical_replacement=1),
        _sp("Wireless microphone clip", "WA371", SHURE_AD2, kind="Mount / Clamp"),
        _sp("Battery contact cover", "WA618", SHURE_AD2, kind="Replacement"),
        _sp("Radome colour ID kit", "WA617M", SHURE_AD2, kind="Accessory"),
        _sp("Swivel adapter black", "90F4046", SHURE_AD2, kind="Mount / Clamp"),
        _sp("Brass adapter", "31B1856", SHURE_AD2, kind="Mount / Clamp"),
        _sp("Zipper bag", "95B2313", SHURE_AD2, kind="Case / Foam"),
        _sp("SM58 cartridge", "RPW112", SHURE_AD2, kind="Replacement"),
        _sp("Beta 58A cartridge", "RPW118", SHURE_AD2, kind="Replacement"),
    ),
    "AU-SHU-AD1AD2": (
        _sp("SB900C rechargeable battery", "SB900C", SHURE_AD2, kind="Power", qty=2, compatible_with="AU-SHU-AD2, AU-SHU-AD1"),
        _sp("Wireless microphone clip", "WA371", SHURE_AD2, kind="Mount / Clamp", compatible_with="AU-SHU-AD2"),
    ),
    "AU-SD-833": (
        _sp("XL-WPTA4 TA4 power supply", "XL-WPTA4", SD_833, kind="Power", compatible_with="AU-SD-888, AU-SD-SCORPIO"),
        _sp("PSU60WTA4 60 W TA4 power supply", "PSU60WTA4", SD_PSU, kind="Power", compatible_with="AU-SD-888, AU-SD-SCORPIO"),
        _sp("XL-B2 L-mount battery", "XL-B2", SD_833, kind="Power", typical_replacement=1, compatible_with="AU-SD-888, AU-SD-SCORPIO"),
        _sp("XL-B3 L-mount battery", "XL-B3", SD_833, kind="Power", typical_replacement=1, compatible_with="AU-SD-888, AU-SD-SCORPIO"),
        _sp("XL-LCD-PROTECT screen protectors", "XL-LCD-PROTECT", SD_833, kind="Consumable", compatible_with="AU-SD-888, AU-SD-SCORPIO"),
        _sp("XL-ANT2.4 replacement antenna", "XL-ANT2.4", SD_833, kind="Replacement", compatible_with="AU-SD-888, AU-SD-SCORPIO"),
        _sp("XL-AES AES3 input expander", "XL-AES", SD_833, kind="Accessory", compatible_with="AU-SD-888, AU-SD-SCORPIO"),
    ),
    "AU-SD-888": (
        _sp("PSU60WTA4 60 W TA4 power supply", "PSU60WTA4", SD_PSU, kind="Power", compatible_with="AU-SD-833, AU-SD-SCORPIO"),
        _sp("XL-B3 L-mount battery", "XL-B3", SD_833, kind="Power", typical_replacement=1, compatible_with="AU-SD-833, AU-SD-SCORPIO"),
        _sp("XL-ANT2.4 replacement antenna", "XL-ANT2.4", SD_833, kind="Replacement", compatible_with="AU-SD-833, AU-SD-SCORPIO"),
        _sp("XL-LCD-PROTECT screen protectors", "XL-LCD-PROTECT", SD_833, kind="Consumable", compatible_with="AU-SD-833, AU-SD-SCORPIO"),
    ),
    "AU-SD-SCORPIO": (
        _sp("PSU60WTA4 60 W TA4 power supply", "PSU60WTA4", SD_PSU, kind="Power", compatible_with="AU-SD-833, AU-SD-888"),
        _sp("XL-B3 L-mount battery", "XL-B3", SD_833, kind="Power", typical_replacement=1, compatible_with="AU-SD-833, AU-SD-888"),
        _sp("XL-ANT2.4 replacement antenna", "XL-ANT2.4", SD_833, kind="Replacement", compatible_with="AU-SD-833, AU-SD-888"),
        _sp("XL-LCD-PROTECT screen protectors", "XL-LCD-PROTECT", SD_833, kind="Consumable", compatible_with="AU-SD-833, AU-SD-888"),
    ),
    "SUP-SACH-FLOWTECH100": (
        _sp("Rubber feet, set of three", "S2058-1073", SACH_FT, kind="Consumable", qty=3),
        _sp("Mid-level spreader flowtech 100", "S2056-0001", SACH_FT, kind="Replacement"),
        _sp("Ground spreader flowtech", "S2058-0001", SACH_FT, kind="Replacement"),
        _sp("Attachment mount", "S2051-1900", SACH_FT, kind="Mount / Clamp"),
        _sp("Carry strap kit", "8691", SACH_FT, kind="Accessory"),
        _sp("Carry handle with hex key", "S2051-1061", SACH_FT, kind="Accessory"),
        _sp("Rotating carry handle with hex key", "S2051-1062", SACH_FT, kind="Accessory"),
    ),
    "SUP-SACH-AKTIV8": (
        _sp("Pan bar DV left telescopic", "3471", SACH_PAN, kind="Accessory"),
        _sp("Pan bar DV right telescopic", "3470", SACH_PAN, kind="Accessory"),
        _sp("flowtech 75 metal bowl insert", "S2051-1066", "https://www.sachtler.com/en/product/aktiv8/", kind="Mount / Clamp"),
    ),
    "SUP-OCON-2560": (
        _sp("Euro style quick release plate", "2575-120", OCON_2560, kind="Mount / Clamp", compatible_with="SUP-OCON-2575D"),
        _sp("Pan handle", "2575-137", OCON_2560, kind="Accessory"),
        _sp("Pan handle extension", "2575-135", OCON_2560, kind="Accessory"),
        _sp("Mitchell base", "08281", OCON_2560, kind="Mount / Clamp", compatible_with="SUP-OCON-2575D"),
        _sp("Mitchell tie down", "C1234-1018", OCON_2560, kind="Mount / Clamp"),
        _sp("150 mm ball base", "08414", OCON_2560, kind="Mount / Clamp", compatible_with="SUP-OCON-2575D"),
        _sp("150 mm tie down", "C1234-1017", OCON_2560, kind="Mount / Clamp"),
        _sp("Front end handle, small rosette", "C1260-1010", OCON_2560, kind="Accessory"),
        _sp("OConnor plate with screws", "08283", OCON_GUIDE, kind="Mount / Clamp", compatible_with="SUP-OCON-2575D"),
        _sp("ARRI plate dovetail", "2575-210", OCON_GUIDE, kind="Mount / Clamp"),
        _sp("Eyepiece leveller", "C1504-1000", OCON_GUIDE, kind="Accessory"),
    ),
    "GR-MSE-CSTAND40": (
        _sp("2.5 in Hollywood grip head", "350580", MSE_HEAD, kind="Mount / Clamp"),
        _sp("Front casting, 2.5 in grip head", "54044", MSE_FRONT, kind="Replacement"),
        _sp("Rear casting, 2.5 in grip head", "54045", MSE_REAR, kind="Replacement"),
        _sp("Top leg weldment, C-stand", "2002", MSE_TOP, kind="Replacement"),
        _sp("Mid leg weldment, C-stand", "2001", MSE_MID, kind="Replacement"),
        _sp("40 in Hollywood arm", "681013", MSE_ARM, kind="Accessory"),
    ),
    "LT-AST-TITAN-FP1": (
        _sp("Helios / Titan tube power supply", "FP1-CHR", AST_FP1, kind="Power", compatible_with="LT-AST-HELIOS-FP2"),
        _sp("Titan charging case", "FP1-CHRCSE", AST_CASE, kind="Case / Foam", compatible_with="LT-AST-TITAN-KIT8"),
    ),
    "LT-AST-HELIOS-FP2": (
        _sp("Helios / Titan tube power supply", "FP1-CHR", AST_FP1, kind="Power", compatible_with="LT-AST-TITAN-FP1"),
    ),
    "LT-AST-TITAN-KIT8": (
        _sp("Helios / Titan tube power supply", "FP1-CHR", AST_FP1, kind="Power", compatible_with="LT-AST-TITAN-FP1"),
        _sp("Titan PowerBox", "FP1-PWB", AST_CASE, kind="Power"),
    ),
    "LT-AST-HELIOS-KIT8": (
        _sp("Helios / Titan tube power supply", "FP1-CHR", AST_FP1, kind="Power", qty=8, compatible_with="LT-AST-HELIOS-FP2"),
    ),
    "LT-AST-AX5": (
        _sp("Charging plate for 8 AX5", "AX5-CHRPLT-8", AST_AX5, kind="Power", compatible_with="LT-AST-AX5-KIT8"),
    ),
    "LT-AST-AX5-KIT8": (
        _sp("Charging plate for 8 AX5", "AX5-CHRPLT-8", AST_AX5, kind="Power", compatible_with="LT-AST-AX5"),
        _sp("Charging case for 8 AX5", "AX5-CHRCSE", "https://astera-led.com/products/charging-case-for-8-x-ax5/specs/", kind="Case / Foam"),
    ),
    "LT-APU-LS600DPRO": (
        _sp("LS 600d Pro lamp head", "AS00060058", APU_HEAD, kind="Replacement"),
        _sp("Neutrik powerCON cable 6 m US", "APP0129A30", APU_CABLE, kind="Cable", compatible_with="LT-APU-LS600XPRO, LT-APU-LS300X, LT-APU-NOVAP300C"),
    ),
    "LT-APU-LS600XPRO": (
        _sp("Neutrik powerCON cable 6 m US", "APP0129A30", APU_CABLE, kind="Cable", compatible_with="LT-APU-LS600DPRO"),
    ),
    "GR-AVG-A2030D": (
        _sp("Spacer assembly for grip head", "RD01019", AVG_SPACER, kind="Replacement", compatible_with="GR-AVG-CSTAND6"),
    ),
    "GR-AVG-CSTAND6": (
        _sp("Spacer assembly for grip head", "RD01019", AVG_SPACER, kind="Replacement", qty=6, compatible_with="GR-AVG-A2030D"),
    ),
    "GR-MSE-APBX-FULL": (
        _sp("Full apple box", "259535", "https://www.msegrip.com/products/full-apple-box", kind="Replacement", compatible_with="GR-MSE-APBX-FAM"),
    ),
    "GR-MSE-APBX-HALF": (
        _sp("Half apple box", "259536", "https://www.msegrip.com/products/half-apple-box", kind="Replacement", compatible_with="GR-MSE-APBX-FAM"),
    ),
    "GR-MSE-APBX-QTR": (
        _sp("Quarter apple box", "259537", "https://www.msegrip.com/products/quarter-apple-box", kind="Replacement", compatible_with="GR-MSE-APBX-FAM"),
    ),
    "GR-MSE-APBX-PAN": (
        _sp("Eighth apple box", "259538", "https://www.msegrip.com/products/eighth-apple-box", kind="Replacement", compatible_with="GR-MSE-APBX-FAM"),
    ),
    "GR-MSE-APBX-FAM": (
        _sp("Full apple box", "259535", "https://www.msegrip.com/products/full-apple-box", kind="Replacement", compatible_with="GR-MSE-APBX-FULL"),
        _sp("Half apple box", "259536", "https://www.msegrip.com/products/half-apple-box", kind="Replacement", compatible_with="GR-MSE-APBX-HALF"),
        _sp("Quarter apple box", "259537", "https://www.msegrip.com/products/quarter-apple-box", kind="Replacement", compatible_with="GR-MSE-APBX-QTR"),
        _sp("Eighth apple box", "259538", "https://www.msegrip.com/products/eighth-apple-box", kind="Replacement", compatible_with="GR-MSE-APBX-PAN"),
    ),
    "LT-LP-GEMINI2X1HARD": (
        _sp("Gemini US AC power cable 3 m", "411-0056", "https://www.litepanels.com/en/product/cable-assembly-gemini-us-ac-power/", kind="Cable", compatible_with="LT-LP-GEM1X1HARD"),
        _sp("Gemini EU AC power cable 3 m", "411-0055", "https://www.litepanels.com/en/product-category/accessories/page/4/", kind="Cable", compatible_with="LT-LP-GEM1X1HARD"),
        _sp("Gemini UK AC power cable 3 m", "411-0057", "https://www.litepanels.com/en/product-category/accessories/page/4/", kind="Cable", compatible_with="LT-LP-GEM1X1HARD"),
        _sp("Gemini EU AC bare ends cable", "411-0059", "https://www.litepanels.com/en/product-category/accessories/page/4/", kind="Cable", compatible_with="LT-LP-GEM1X1HARD"),
        _sp("Gemini US AC power thru cable", "410-0086", "https://www.litepanels.com/en/product-category/accessories/page/5/", kind="Cable", compatible_with="LT-LP-GEM1X1HARD"),
        _sp("Gemini XLR battery cable", "410-0095", "https://www.litepanels.com/en/product-category/accessories/page/5/", kind="Cable", compatible_with="LT-LP-GEM1X1HARD"),
    ),
    "LT-LP-GEM1X1HARD": (
        _sp("Gemini US AC power cable 3 m", "411-0056", "https://www.litepanels.com/en/product/cable-assembly-gemini-us-ac-power/", kind="Cable", compatible_with="LT-LP-GEMINI2X1HARD"),
        _sp("4-way barndoor Gemini 1x1", "900-3701", "https://www.litepanels.com/en/product-category/accessories/page/4/", kind="Accessory"),
        _sp("Gold Mount battery bracket Gemini 1x1", "900-3703", "https://www.litepanels.com/en/product-category/accessories/page/4/", kind="Power"),
        _sp("V-Mount battery bracket Gemini 1x1", "900-3704", "https://www.litepanels.com/en/product-category/accessories/page/4/", kind="Power"),
        _sp("Gemini XLR battery cable", "410-0095", "https://www.litepanels.com/en/product-category/accessories/page/5/", kind="Cable", compatible_with="LT-LP-GEMINI2X1HARD"),
    ),
    "LT-LP-ASTRA6X": (
        _sp("Astra opal frost diffusion gel", "900-3505", "https://www.litepanels.com/en/product-category/accessories/page/4/", kind="Optic / Diffusion"),
        _sp("Astra Snapbag softbox", "900-0032", "https://www.litepanels.com/en/product-category/accessories/page/4/", kind="Accessory"),
        _sp("Astra two-light carrying case", "900-3522", "https://www.litepanels.com/en/product-category/accessories/page/4/", kind="Case / Foam"),
        _sp("Astra wireless DMX module", "900-3536", "https://www.litepanels.com/en/product-category/accessories/page/4/", kind="Accessory"),
        _sp("4-way barndoor Astra direct fit", "900-3530", "https://www.litepanels.com/en/product-category/accessories/page/4/", kind="Accessory"),
    ),
    "VD-TER-BOLT6-XT1500": (
        _sp("6 GHz V antenna", "11-0901", "https://teradek.com/products/6ghz-v-antenna", kind="Replacement", compatible_with="VD-TER-BOLT6-LT750, VD-TER-BOLT6-XT-TX, VD-TER-BOLT6-XT-RX"),
        _sp("6 GHz flexible H antenna", "11-0902", "https://teradek.com/products/6ghz-flexible-h-antenna", kind="Replacement", compatible_with="VD-TER-BOLT6-LT750"),
        _sp("Flexible 5/6 GHz V antenna", "11-1147", "https://teradek.com/products/flexible-5-6ghz-v-antenna", kind="Replacement", compatible_with="VD-TER-BOLT6-LT750"),
    ),
    "VD-TER-BOLT6-LT750": (
        _sp("6 GHz V antenna", "11-0901", "https://teradek.com/products/6ghz-v-antenna", kind="Replacement", compatible_with="VD-TER-BOLT6-XT1500"),
        _sp("6 GHz flexible H antenna", "11-0902", "https://teradek.com/products/6ghz-flexible-h-antenna", kind="Replacement", compatible_with="VD-TER-BOLT6-XT1500"),
        _sp("Flexible 5/6 GHz V antenna", "11-1147", "https://teradek.com/products/flexible-5-6ghz-v-antenna", kind="Replacement", compatible_with="VD-TER-BOLT6-XT1500"),
    ),
    "VD-TER-BOLT6-XT-TX": (
        _sp("6 GHz V antenna", "11-0901", "https://teradek.com/products/6ghz-v-antenna", kind="Replacement", compatible_with="VD-TER-BOLT6-XT1500, VD-TER-BOLT6-XT-RX"),
    ),
    "VD-TER-BOLT6-XT-RX": (
        _sp("6 GHz V antenna", "11-0901", "https://teradek.com/products/6ghz-v-antenna", kind="Replacement", compatible_with="VD-TER-BOLT6-XT1500, VD-TER-BOLT6-XT-TX"),
    ),
    "VD-TER-BOLT6-LT-TX": (
        _sp("6 GHz V antenna", "11-0901", "https://teradek.com/products/6ghz-v-antenna", kind="Replacement", compatible_with="VD-TER-BOLT6-LT750, VD-TER-BOLT6-LT-RX"),
    ),
    "VD-TER-BOLT6-LT-RX": (
        _sp("6 GHz V antenna", "11-0901", "https://teradek.com/products/6ghz-v-antenna", kind="Replacement", compatible_with="VD-TER-BOLT6-LT750, VD-TER-BOLT6-LT-TX"),
    ),
    "PW-AB-LP4VM": (
        _sp("LP4 Quad V-Mount charger", "8475-0128", "https://www.antonbauer.com/en/product/lp4-quad-v-mount-charger/", kind="Power", compatible_with="PW-AB-DIONICXT-KIT, PW-AB-XT150V"),
    ),
    "CAM-CAN-C300III": (
        _sp("BP-A60 battery pack", "BP-A60", "https://www.usa.canon.com/shop/p/battery-pack-bp-a60", kind="Power", typical_replacement=1, compatible_with="CAM-CAN-C500II, CAM-CAN-C80, CAM-CAN-C400"),
        _sp("BP-A30 battery pack", "BP-A30", "https://www.usa.canon.com/shop/p/battery-pack-bp-a30", kind="Power", typical_replacement=1, compatible_with="CAM-CAN-C500II, CAM-CAN-C80, CAM-CAN-C400"),
    ),
    "CAM-CAN-C500II": (
        _sp("BP-A60 battery pack", "BP-A60", "https://www.usa.canon.com/shop/p/battery-pack-bp-a60", kind="Power", typical_replacement=1, compatible_with="CAM-CAN-C300III, CAM-CAN-C80, CAM-CAN-C400"),
        _sp("BP-A30 battery pack", "BP-A30", "https://www.usa.canon.com/shop/p/battery-pack-bp-a30", kind="Power", typical_replacement=1, compatible_with="CAM-CAN-C300III"),
    ),
    "CAM-CAN-C80": (
        _sp("BP-A60 battery pack", "BP-A60", "https://www.usa.canon.com/shop/p/battery-pack-bp-a60", kind="Power", typical_replacement=1, compatible_with="CAM-CAN-C300III, CAM-CAN-C400"),
        _sp("BP-A30 battery pack", "BP-A30", "https://www.usa.canon.com/shop/p/battery-pack-bp-a30", kind="Power", typical_replacement=1, compatible_with="CAM-CAN-C400"),
    ),
    "CAM-CAN-C400": (
        _sp("BP-A60 battery pack", "BP-A60", "https://www.usa.canon.com/shop/p/battery-pack-bp-a60", kind="Power", typical_replacement=1, compatible_with="CAM-CAN-C300III, CAM-CAN-C80"),
        _sp("BP-A30 battery pack", "BP-A30", "https://www.usa.canon.com/shop/p/battery-pack-bp-a30", kind="Power", typical_replacement=1, compatible_with="CAM-CAN-C80"),
    ),
    "LNS-ZEISS-CP3-25": (
        _sp("Front lens cap CP.3", "000000-2153-706", ZEISS_CP3, kind="Accessory", compatible_with=CP3),
        _sp("Rear lens cap PL", "102160-0052-000", ZEISS_CP3, kind="Accessory", compatible_with=CP3),
        _sp("IMS PL XD mount, 25/35 mm", "000000-2218-392", ZEISS_CP3, kind="Mount / Clamp", compatible_with="LNS-ZEISS-CP3-35"),
    ),
    "LNS-ZEISS-CP3-35": (
        _sp("Front lens cap CP.3", "000000-2153-706", ZEISS_CP3, kind="Accessory", compatible_with=CP3),
        _sp("Rear lens cap PL", "102160-0052-000", ZEISS_CP3, kind="Accessory", compatible_with=CP3),
        _sp("IMS PL XD mount, 25/35 mm", "000000-2218-392", ZEISS_CP3, kind="Mount / Clamp", compatible_with="LNS-ZEISS-CP3-25"),
    ),
    "LNS-ZEISS-CP3-50": (
        _sp("Front lens cap CP.3", "000000-2153-706", ZEISS_CP3, kind="Accessory", compatible_with=CP3),
        _sp("Rear lens cap PL", "102160-0052-000", ZEISS_CP3, kind="Accessory", compatible_with=CP3),
        _sp("IMS PL XD mount, 50/85 mm", "000000-2218-176", ZEISS_CP3, kind="Mount / Clamp", compatible_with="LNS-ZEISS-CP3-85"),
    ),
    "LNS-ZEISS-CP3-85": (
        _sp("Front lens cap CP.3", "000000-2153-706", ZEISS_CP3, kind="Accessory", compatible_with=CP3),
        _sp("Rear lens cap PL", "102160-0052-000", ZEISS_CP3, kind="Accessory", compatible_with=CP3),
        _sp("IMS PL XD mount, 50/85 mm", "000000-2218-176", ZEISS_CP3, kind="Mount / Clamp", compatible_with="LNS-ZEISS-CP3-50"),
    ),
    "LNS-ZEISS-CP3-100": (
        _sp("Front lens cap CP.3", "000000-2153-706", ZEISS_CP3, kind="Accessory", compatible_with=CP3),
        _sp("Rear lens cap PL", "102160-0052-000", ZEISS_CP3, kind="Accessory", compatible_with=CP3),
        _sp("IMS PL XD mount, 100 mm", "000000-2218-398", ZEISS_CP3, kind="Mount / Clamp"),
    ),
    "LNS-ZEISS-CP3-18": (
        _sp("Front lens cap CP.3", "000000-2153-706", ZEISS_CP3, kind="Accessory", compatible_with=CP3),
        _sp("Rear lens cap PL", "102160-0052-000", ZEISS_CP3, kind="Accessory", compatible_with=CP3),
        _sp("IMS PL mount, 18 mm", "000000-2218-175", ZEISS_CP3, kind="Mount / Clamp"),
    ),
    "LNS-ZEISS-CP3-135": (
        _sp("Front lens cap CP.3", "000000-2153-706", ZEISS_CP3, kind="Accessory", compatible_with=CP3),
        _sp("Rear lens cap PL", "102160-0052-000", ZEISS_CP3, kind="Accessory", compatible_with=CP3),
        _sp("IMS PL mount, 135 mm", "000000-2218-405", ZEISS_CP3, kind="Mount / Clamp"),
    ),
    "GR-MAN-087NW": (
        _sp("Set screw M10x25, set of 10", "R3,0126", MANF_087, kind="Consumable"),
        _sp("Screw M10x100, set of 10", "R3,0770", MANF_087, kind="Consumable"),
        _sp("Spring pin D5, set of 10", "R3,1591A", MANF_087, kind="Consumable"),
        _sp("Pin 5x24, set of 10", "R3,8059", MANF_087, kind="Consumable"),
        _sp("Washer M14, set of 10", "R083,10", MANF_087, kind="Consumable"),
        _sp("Nut M6, set of 10", "R3,0740", MANF_087, kind="Consumable"),
        _sp("Screw M6x50, set of 10", "R3,0441A", MANF_087, kind="Consumable"),
        _sp("Screw M8x50, set of 10", "R3,0540A", MANF_087, kind="Consumable"),
        _sp("Washer M6, set of 10", "R3,1270", MANF_087, kind="Consumable"),
        _sp("Nut M8, set of 10", "R3,2100A", MANF_087, kind="Consumable"),
        _sp("Screw M6x22, set of 10", "R3,7957", MANF_087, kind="Consumable"),
        _sp("Rivet D6, set of 10", "R3,1020", MANF_087, kind="Consumable"),
        _sp("Washer M8, set of 10", "R083,48A", MANF_087, kind="Consumable"),
        _sp("Set screw M8x35, set of 10", "R3,0099A", MANF_087, kind="Consumable"),
        _sp("Screw M8x35, set of 10", "R3,0600", MANF_087, kind="Consumable"),
        _sp("Nut M10, set of 10", "R3,2031", MANF_087, kind="Consumable"),
        _sp("Screw M5x16, set of 10", "R3,6317", MANF_087, kind="Consumable"),
        _sp("Screw M8x30, set of 10", "R3,0460A", MANF_087, kind="Consumable"),
    ),
}
