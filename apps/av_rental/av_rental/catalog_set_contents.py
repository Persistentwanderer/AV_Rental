"""Rentman-style default contents for combination / kit SKUs.

Each parent set lists catalogue component products and quantities. Hidden
Frankenstein sub-assemblies stay in COMPOSITE_ASSEMBLIES; this table is the
customer-facing / warehouse bill of materials.
"""

from __future__ import annotations


def _line(component_product: str, qty: float = 1, notes: str = "", primary: int = 0) -> dict:
    return {
        "component_product": component_product,
        "qty": qty,
        "is_primary": primary,
        "notes": notes,
    }


SET_CONTENTS: dict[str, tuple[dict, ...]] = {
    "LNS-ARRI-SIGP-SET6": (
        _line("LNS-ARRI-SIGP-18", notes="18mm T1.8", primary=1),
        _line("LNS-ARRI-SIGP-25", notes="25mm T1.8"),
        _line("LNS-ARRI-SIGP-35", notes="35mm T1.8"),
        _line("LNS-ARRI-SIGP-47", notes="47mm T1.8"),
        _line("LNS-ARRI-SIGP-75", notes="75mm T1.8"),
        _line("LNS-ARRI-SIGP-125", notes="125mm T1.8"),
        _line("LOC-PEL-1650", notes="6-lens flightcase"),
    ),
    "LNS-COOKE-S4I-SET6": (
        _line("LNS-COOKE-S4I-18", notes="18mm T2", primary=1),
        _line("LNS-COOKE-S4I-25"),
        _line("LNS-COOKE-S4I-32"),
        _line("LNS-COOKE-S4I-50"),
        _line("LNS-COOKE-S4I-75"),
        _line("LNS-COOKE-S4I-100"),
        _line("LOC-PEL-1650", notes="6-lens flightcase"),
    ),
    "LNS-ZEISS-SUPREME-SET6": (
        _line("LNS-ZEISS-SUP-21", primary=1),
        _line("LNS-ZEISS-SUP-29"),
        _line("LNS-ZEISS-SUP-35"),
        _line("LNS-ZEISS-SUP-50"),
        _line("LNS-ZEISS-SUP-85"),
        _line("LNS-ZEISS-SUP-100"),
        _line("LOC-PEL-1650", notes="6-lens flightcase"),
    ),
    "LNS-LEITZ-PRIME-SET6": (
        _line("LNS-LEITZ-PRIME-21", primary=1),
        _line("LNS-LEITZ-PRIME-29"),
        _line("LNS-LEITZ-PRIME-35"),
        _line("LNS-LEITZ-PRIME-50"),
        _line("LNS-LEITZ-PRIME-75"),
        _line("LNS-LEITZ-PRIME-100"),
        _line("LOC-PEL-1650", notes="6-lens flightcase"),
    ),
    "LNS-DZO-VESPID-SET6": (
        _line("LNS-DZO-VESPID-25", primary=1),
        _line("LNS-DZO-VESPID-35"),
        _line("LNS-DZO-VESPID-50"),
        _line("LNS-DZO-VESPID-75"),
        _line("LNS-DZO-VESPID-100"),
        _line("LNS-DZO-VESPID-125"),
        _line("LOC-PEL-1510", notes="6-lens carry case"),
    ),
    "LNS-SIGMA-FF-SET5": (
        _line("LNS-SIGMA-FF-20", primary=1),
        _line("LNS-SIGMA-FF-24"),
        _line("LNS-SIGMA-FF-35"),
        _line("LNS-SIGMA-FF-50"),
        _line("LNS-SIGMA-FF-85"),
        _line("LOC-SIG-PMC002", notes="Sigma PMC-002 hard case"),
    ),
    "LNS-ATLAS-ORION-SET3": (
        _line("LNS-ATLAS-ORION-40", primary=1),
        _line("LNS-ATLAS-ORION-65"),
        _line("LNS-ATLAS-ORION-100"),
        _line("LOC-PEL-1650", notes="3-lens flightcase"),
    ),
    "LNS-ATLAS-ORION-WT": (
        _line("LNS-ATLAS-ORION-21", primary=1),
        _line("LNS-ATLAS-ORION-100"),
        _line("LOC-PEL-1510", notes="2-lens case"),
    ),
    "LNS-ATLAS-MERC-SET3": (
        _line("LNS-ATLAS-MERC-36", primary=1),
        _line("LNS-ATLAS-MERC-42"),
        _line("LNS-ATLAS-MERC-72"),
        _line("LOC-PEL-1510", notes="3-lens case"),
    ),
    "LNS-ZEISS-CP3-SET5": (
        _line("LNS-ZEISS-CP3-25", primary=1),
        _line("LNS-ZEISS-CP3-35"),
        _line("LNS-ZEISS-CP3-50"),
        _line("LNS-ZEISS-CP3-85"),
        _line("LNS-ZEISS-CP3-100"),
        _line("LOC-PEL-1510", notes="5-lens case"),
    ),
    "LNS-COOKE-S8I-SET5": (
        _line("LNS-COOKE-S8I-25", primary=1),
        _line("LNS-COOKE-S8I-32"),
        _line("LNS-COOKE-S8I-50"),
        _line("LNS-COOKE-S8I-75"),
        _line("LNS-COOKE-S8I-100"),
        _line("LOC-PEL-1650", notes="5-lens flightcase"),
    ),
    "LNS-COOKE-PANCHRO-SET6": (
        _line("LNS-COOKE-PANCHRO-18", primary=1),
        _line("LNS-COOKE-PANCHRO-25"),
        _line("LNS-COOKE-PANCHRO-32"),
        _line("LNS-COOKE-PANCHRO-50"),
        _line("LNS-COOKE-PANCHRO-75"),
        _line("LNS-COOKE-PANCHRO-100"),
        _line("LOC-PEL-1650", notes="6-lens flightcase"),
    ),
    "LNS-ARRI-MA-SET5": (
        _line("LNS-ARRI-MA-35", primary=1),
        _line("LNS-ARRI-MA-40"),
        _line("LNS-ARRI-MA-50"),
        _line("LNS-ARRI-MA-75"),
        _line("LNS-ARRI-MA-100"),
        _line("LOC-PEL-1650", notes="5-lens flightcase"),
    ),
    "LNS-COOKE-ANA-SET5": (
        _line("LNS-COOKE-ANA-32", primary=1),
        _line("LNS-COOKE-ANA-40"),
        _line("LNS-COOKE-ANA-50"),
        _line("LNS-COOKE-ANA-75"),
        _line("LNS-COOKE-ANA-100"),
        _line("LOC-PEL-1650", notes="5-lens flightcase"),
    ),
    "LNS-CAN-SUMIRE-SET5": (
        _line("LNS-CAN-SUMIRE-20", primary=1),
        _line("LNS-CAN-SUMIRE-24"),
        _line("LNS-CAN-SUMIRE-35"),
        _line("LNS-CAN-SUMIRE-50"),
        _line("LNS-CAN-SUMIRE-85"),
        _line("LOC-PEL-1650", notes="5-lens flightcase"),
    ),
    "LNS-ZEISS-RADIANCE-SET6": (
        _line("LNS-ZEISS-RAD-21", primary=1),
        _line("LNS-ZEISS-RAD-29"),
        _line("LNS-ZEISS-RAD-35"),
        _line("LNS-ZEISS-RAD-50"),
        _line("LNS-ZEISS-RAD-85"),
        _line("LNS-ZEISS-RAD-100"),
        _line("LOC-PEL-1650", notes="6-lens flightcase"),
    ),
    "LNS-LEITZ-SLUX-SET6": (
        _line("LNS-LEITZ-SLUX-18", primary=1),
        _line("LNS-LEITZ-SLUX-25"),
        _line("LNS-LEITZ-SLUX-35"),
        _line("LNS-LEITZ-SLUX-50"),
        _line("LNS-LEITZ-SLUX-75"),
        _line("LNS-LEITZ-SLUX-100"),
        _line("LOC-PEL-1650", notes="6-lens flightcase"),
    ),
    "LNS-LEITZ-THALIA-SET6": (
        _line("LNS-LEITZ-THALIA-24", primary=1),
        _line("LNS-LEITZ-THALIA-30"),
        _line("LNS-LEITZ-THALIA-45"),
        _line("LNS-LEITZ-THALIA-70"),
        _line("LNS-LEITZ-THALIA-100"),
        _line("LNS-LEITZ-THALIA-180"),
        _line("LOC-PEL-1650", notes="6-lens flightcase"),
    ),
    "LT-AST-TITAN-KIT8": (
        _line("LT-AST-TITAN-FP1", qty=8, primary=1, notes="Titan Tube FP1"),
    ),
    "LNS-ZEISS-CP3-SET6": (
        _line("LNS-ZEISS-CP3-18", primary=1, notes="Lensrentals CP.3 PL 6-lens set"),
        _line("LNS-ZEISS-CP3-25"),
        _line("LNS-ZEISS-CP3-35"),
        _line("LNS-ZEISS-CP3-50"),
        _line("LNS-ZEISS-CP3-85"),
        _line("LNS-ZEISS-CP3-135"),
    ),
    "LT-ARRI-S60-SNAP": (
        _line("LT-ARRI-S60C", primary=1, notes="Panalux: S60 c/w SnapBag & Grid"),
        _line("LC-DOP-SBS60", notes="SnapBag softbox"),
        _line("LC-DOP-SGS60", notes="40deg Snapgrid"),
    ),
    "LT-AST-AX5-KIT8": (
        _line("LT-AST-AX5", qty=8, primary=1, notes="Panalux AX5 x8 heads"),
    ),
    "LT-AST-AX9-KIT8": (
        _line("LT-AST-AX9", qty=8, primary=1, notes="Panalux AX9 x8 heads"),
    ),
    "LT-AST-HELIOS-KIT8": (
        _line("LT-AST-HELIOS-FP2", qty=8, primary=1, notes="Panalux Helios Tube 2ft x8"),
    ),
    "GR-AVG-CSTAND6": (
        _line("GR-AVG-A2030D", qty=6, primary=1, notes="VMI: six Avenger C-stands"),
    ),
    "LT-KINO-4BANK-SYS": (
        _line("LT-KINO-CFX4804", primary=1, notes="Kino Flo manual: fixture"),
        _line("LT-KINO-BAL427", notes="BAL-427-230U ballast"),
        _line("LT-KINO-KF55-4", qty=4, notes="4ft KF55 lamps"),
    ),
    "LT-DDO-DLH4KIT": (
        _line("LT-DDO-DLH4", primary=1, notes="DLH4 head"),
        _line("LT-DDO-DT24", notes="DT24-1 supply"),
        _line("LT-DDO-DL150NB", notes="150W lamp"),
    ),
    "PW-AB-DIONICXT-KIT": (
        _line("PW-AB-XT150V", qty=4, primary=1, notes="Dionic XT 150 V-Mount"),
        _line("PW-AB-LP4VM", notes="LP4 quad charger"),
    ),
    "FLT-TIF-IRND-SET6": (
        _line("FLT-TIF-IRND-03", primary=1, notes="IRND 0.3"),
        _line("FLT-TIF-IRND-06", notes="IRND 0.6"),
        _line("FLT-TIF-IRND-09", notes="IRND 0.9"),
        _line("FLT-TIF-IRND-12", notes="IRND 1.2"),
        _line("FLT-TIF-IRND-15", notes="IRND 1.5"),
        _line("FLT-TIF-IRND-18", notes="IRND 1.8"),
    ),
    "FLT-TIF-BMIST-SET4": (
        _line("FLT-TIF-BPM-18", primary=1),
        _line("FLT-TIF-BPM-14"),
        _line("FLT-TIF-BPM-12"),
        _line("FLT-TIF-BPM-1"),
    ),
    "FLT-TIF-GLIMMER4": (
        _line("FLT-TIF-GG-18", primary=1),
        _line("FLT-TIF-GG-14"),
        _line("FLT-TIF-GG-12"),
        _line("FLT-TIF-GG-1"),
    ),
    "FLT-TIF-OPTFLAT2": (
        _line("FLT-TIF-CLR", qty=2, primary=1, notes="Optical clear"),
    ),
    "FLT-SCH-HBM-SET4": (
        _line("FLT-SCH-HBM-18", primary=1),
        _line("FLT-SCH-HBM-14"),
        _line("FLT-SCH-HBM-12"),
        _line("FLT-SCH-HBM-1"),
    ),
    "FLT-SCH-RHODIUMND": (
        _line("FLT-SCH-RHO-03", primary=1),
        _line("FLT-SCH-RHO-06"),
        _line("FLT-SCH-RHO-09"),
        _line("FLT-SCH-RHO-12"),
        _line("FLT-SCH-RHO-15"),
    ),
    "FLT-SCH-STREAK": (
        _line("FLT-SCH-STREAK-BLU", primary=1, notes="Blue; parent set does not publish mm strength"),
        _line("FLT-SCH-STREAK-CLR", notes="Clear; parent set does not publish mm strength"),
    ),
    "FLT-ARRI-LMB4X5": (
        _line("FLT-ARRI-LMB4X5-BASIC", primary=1, notes="Basic module"),
        _line("FLT-ARRI-LMB-FRAME", qty=5, notes="Combo filter frames"),
    ),
    "PW-BEB-B290-KIT": (
        _line("PW-BEB-B290CINE", qty=4, primary=1),
        _line("PW-BEB-BS4", notes="Quad B-Mount charger"),
    ),
    "PW-BEB-V290RM-KIT": (
        _line("PW-BEB-V290RM", qty=4, primary=1),
        _line("PW-BEB-VS4", notes="VS4 quad charger"),
    ),
    "PW-COR-HELIXMAX": (
        _line("PW-COR-HLX150MXS", qty=4, primary=1),
        _line("PW-COR-FLEETQ4A", notes="Fleet quad charger already in catalogue"),
    ),
    "PW-COR-NEOMINI4": (
        _line("PW-COR-NEO9S", qty=4, primary=1),
    ),
    "PW-AB-TITON240-KIT": (
        _line("PW-AB-TITON240", qty=4, primary=1),
    ),
    "PW-AB-B26V-KIT": (
        _line("PW-AB-B26V240", qty=4, primary=1),
    ),
    "LT-AST-NYX8": (
        _line("LT-AST-NYX-FP5", qty=8, primary=1),
    ),
    "LT-AST-HYDRA4": (
        _line("LT-AST-HYDRA-FP6", qty=4, primary=1),
    ),
    "LT-NAN-PAVO30X4": (
        _line("LT-NAN-PAVO30X", qty=4, primary=1),
    ),
    "LT-KINO-FST44": (
        _line("LT-KINO-FS48", qty=4, primary=1, notes="FS-48 tubes; fixture and controller stay with the parent system"),
    ),
    "GR-MSE-APBX-FAM": (
        _line("GR-MSE-APBX-FULL", primary=1),
        _line("GR-MSE-APBX-HALF"),
        _line("GR-MSE-APBX-QTR"),
        _line("GR-MSE-APBX-PAN"),
    ),
    "GR-MSE-4X4FLOP4": (
        _line("GR-MSE-4X4FLOP", qty=4, primary=1),
    ),
    "FIZ-ARRI-HI5": (
        _line("FIZ-ARRI-HI5-HU", primary=1),
        _line("FIZ-ARRI-RIA1"),
        _line("FIZ-ARRI-CMINIRF", qty=3, notes="cforce mini RF motors"),
    ),
    "FIZ-PRESTON-HU4": (
        _line("FIZ-PRESTON-HU4-HU", primary=1),
        _line("FIZ-PRS-MDR4"),
        _line("FIZ-PRS-DM2X", qty=3),
    ),
    "FIZ-PRS-MDR4KIT": (
        _line("FIZ-PRS-MDR4", primary=1),
        _line("FIZ-PRS-DM2X", qty=2),
    ),
    "FIZ-TILTA-NUCLEUSM": (
        _line("FIZ-TILTA-NUCLEUSM-HU", primary=1),
        _line("FIZ-TILTA-NUCLEUSM-MOT", qty=2),
    ),
    "FIZ-TILTA-NANO2": (
        _line("FIZ-TILTA-NANO2-HU", primary=1),
        _line("FIZ-TILTA-NANO2-MOT"),
    ),
    "FIZ-CMO-CPROPLUS": (
        _line("FIZ-CMO-CPROPLUS-HU", primary=1),
        _line("FIZ-CMO-MOTOR", qty=2),
    ),
    "FIZ-TER-RTCTRL3": (
        _line("FIZ-TER-RTCTRL3-HU", primary=1),
    ),
    "VD-TER-BOLT6-XT1500": (
        _line("VD-TER-BOLT6-XT-TX", primary=1),
        _line("VD-TER-BOLT6-XT-RX"),
    ),
    "VD-TER-BOLT6-LT750": (
        _line("VD-TER-BOLT6-LT-TX", primary=1),
        _line("VD-TER-BOLT6-LT-RX"),
    ),
    "VD-HOL-MARS4K": (
        _line("VD-HOL-MARS4K-TX", primary=1),
        _line("VD-HOL-MARS4K-RX"),
    ),
    "AU-SHU-AD1AD2": (
        _line("AU-SHU-AD1", primary=1),
        _line("AU-SHU-AD2"),
    ),
    "DIT-TENT-SYNCE2": (
        _line("DIT-TENT-SYNCE1", qty=2, primary=1),
    ),
    "DIT-DTY-TC1KIT": (
        _line("DIT-DTY-TC1", qty=3, primary=1),
    ),
    "DIT-HOL-SOLIDCOMC1P": (
        _line("DIT-HOL-SOLIDCOM-HS", qty=8, primary=1),
    ),
    "DIT-CLR-FREESPEAK2": (
        _line("DIT-CLR-FSBP", qty=5, primary=1),
    ),
    "DIT-RDL-BOLERO6": (
        _line("DIT-RDL-BOLERO-BP", qty=6, primary=1),
    ),
    "AU-DPA-4099KIT": (
        _line("AU-DPA-4099", qty=4, primary=1),
    ),
    "AU-DTY-THEOSKIT": (
        _line("AU-DTY-THEOS-TX", qty=2, primary=1),
        _line("AU-DTY-THEOS-RX"),
    ),
    "LOC-FLM-DIRCHAIR6": (
        _line("LOC-FLM-PRODIR", qty=6, primary=1),
    ),
    "LOC-LFT-TABLE6PACK": (
        _line("LOC-LFT-TABLE6", qty=6, primary=1),
    ),
    "LOC-LFT-TABLE4PK": (
        _line("LOC-LFT-TABLE6", qty=4, primary=1),
    ),
    "LOC-LFT-CHAIR20PK": (
        _line("LOC-LFT-CHAIR", qty=20, primary=1),
    ),
    "LOC-YJK-RAMP5CH": (
        _line("LOC-YJK-RAMP5", qty=4, primary=1),
    ),
    "LOC-MOT-CP200D12": (
        _line("LOC-MOT-CP200D", qty=12, primary=1),
    ),
    "LOC-MOT-R7-12PK": (
        _line("LOC-MOT-R7", qty=12, primary=1),
    ),
    "LOC-MOT-XPR7550E": (
        _line("LOC-MOT-XPR7550", qty=6, primary=1),
    ),
    "CAT-VOL-CHAFER4": (
        _line("CAT-VOL-CHAFER", qty=4, primary=1),
    ),
    "CS-PRO-GAFF2FLU": (
        _line("CS-PRO-GAFF2FLU1", qty=4, primary=1),
    ),
    "LT-DDO-DLED7KIT": (
        _line("LT-DDO-DLED7", qty=3, primary=1),
    ),
    "SUP-DANA-DOLLY": (
        _line("SUP-DANA-DOLLY-BASE", primary=1),
    ),
    "SUP-DANA-ORIGKIT": (
        _line("SUP-DANA-DOLLY-BASE", primary=1, notes="Original rental kit uses the same dolly chassis"),
    ),
    "GR-MSE-8X8-FRAME": (
        _line("GR-MSE-8X8-FRM", primary=1),
    ),
    "GR-MSE-12X12": (
        _line("GR-MSE-12X12-FRM", primary=1),
    ),
    "GR-MSE-20X20": (
        _line("GR-MSE-20X20-FRM", primary=1),
    ),
    "PW-IGD-ONERACK": (
        _line("PW-IGD-ONEMAX-UNIT", qty=2, primary=1),
    ),
    "SUP-CHP-PW4-FULL": (
        _line("SUP-CHP-SPW4", notes="Super PeeWee IV", primary=1),
        _line("SUP-CHP-RISER3", notes="3 in camera riser"),
        _line("SUP-CHP-RISER6", notes="6 in camera riser"),
        _line("SUP-CHP-RISER12", notes="12 in camera riser"),
        _line("SUP-CHP-SEAT", notes="Mitchell dolly seat"),
        _line("SUP-CHP-TRACKBAR", notes="Tracking bar"),
    ),
}


# Name matches kit/set/combo/pack but the hire SKU is one manufactured product,
# a manufacturer bundle sold as a single order code, or an included-accessory kit.
NOT_COMBINATIONS: dict[str, str] = {
    "DIT-AMB-NANOLOCKIT": "Single NanoLockit timecode box.",
    "DIT-AMB-ACNLS": "Single Lockit slate.",
    "AU-WSY-MTP60": "Single bodypack transmitter.",
    "DIT-TENT-TRACKE": "Single timecode recorder.",
    "PW-IGD-LINK": "Single multi-pack splitter.",
    "PW-ETC-SMARTPACK": "Single touring dimmer.",
    "GR-AVG-A1035CS": "Single combo stand.",
    "GR-MSE-MOMBO": "Single roller stand.",
    "LC-APU-LDOME3": "Single softbox.",
    "LC-APU-SPOTMAX36": "Single projection attachment sold as one SKU.",
    "LC-CHM-S60BANK": "Single lightbank kit for one fixture.",
    "AU-SEN-MKH416": "Microphone with included windshield and clip, not separately hired components.",
    "AU-SHU-AD4D": "Single dual-channel receiver.",
    "AU-DPA-4060KIT": "Single lav with mounts and windscreens.",
    "AU-SCH-MK41": "Single CMC6/MK41 microphone.",
    "AU-RYC-CYCLONE": "Single windshield/blimp system.",
    "AU-RYC-SSHIELDM": "Single windshield/blimp system.",
    "AU-RYC-NS4DB": "Single compact windshield.",
    "GR-AVG-A2030D": "C-stand kit is one stand assembly (base, riser, arm, head).",
    "FIZ-ARRI-HI5-HU": "Hi-5 hand unit basic set is one hand-unit SKU.",
    "DIT-TENT-SYNCE1": "Single SYNC E mkII set.",
    "AU-SHU-AD1": "Single bodypack transmitter.",
    "DIT-HOL-SOLIDCOM-HS": "Single intercom headset.",
    "DIT-CLR-FSBP": "Single FreeSpeak beltpack.",
    "DIT-RDL-BOLERO-BP": "Single Bolero beltpack.",
    "PW-IGD-ONEMAX-UNIT": "Single ONE Max power pack.",
    "AU-DTY-THEOS-TX": "Single Theos transmitter.",
    "RIG-ARRI-BP8": "Bridge plate set is one rigging assembly.",
    "RIG-BT-LEFTFIELD3": "Cage kit is one camera cage assembly.",
    "RIG-CHR-401FX6": "Baseplate kit is one support assembly.",
    "EVF-ARRI-EXT1": "Eyepiece extension kit is one viewfinder accessory.",
    "SUP-STDC-M2VOLT": "Steadicam package hired as one sled system.",
    "SUP-STDC-VOLTGIMBAL": "Volt upgrade hired as one accessory.",
    "SUP-STDC-ARCHER2": "Archer 2 hired as one sled and arm system.",
    "SUP-DJI-RONIN2": "Manufacturer gimbal combo hired as one system.",
    "SUP-DJI-RS4PRO": "Manufacturer gimbal combo hired as one system.",
    "SUP-DJI-INSPIRE3": "Manufacturer drone package hired as one aircraft system.",
    "SUP-MSE-CARMOUNT": "Car rig kit hired as one mount system.",
    "DRN-DJI-MAVIC3PCINE": "Manufacturer drone combo hired as one aircraft system.",
    "DRN-DJI-AVATA2": "Manufacturer FPV kit hired as one aircraft system.",
    "DRN-DJI-RCPLUS": "Manufacturer controller kit hired as one unit.",
    "DRN-AUT-EVO2PROV3": "Manufacturer drone kit hired as one aircraft system.",
    "LOC-SLK-FLATHP": "Starlink kit hired as one internet terminal.",
    "LOC-SLK-GEN3": "Starlink kit hired as one internet terminal.",
    "LOC-SLK-MINI": "Starlink Mini hired as one internet terminal.",
    "LOC-FLM-HMUSTATION": "HMU station hired as one wardrobe set.",
    "FX-MDG-ATMEKIT": "Hazer hired as one effects unit with regulator and case.",
    "LC-ETC-NOMADPUCK": "Nomad Puck hired as one lighting controller.",
    "LT-KINO-FREESTYLE31": "FreeStyle 31 hired as one LED panel system.",
    "LT-NAN-FORZA60C": "Forza 60C hired as one spotlight.",
    "LT-DDO-DLED4BI": "DLED4.1 master kit hired as one focusing LED.",
    "LT-LTG-LMSPEC4": "LiteMat Spectrum 4 hired as one flex fixture.",
    "LT-LTG-LTILE8": "LiteTile hired as one foldable mat.",
    "VD-HOL-PYRO7": "Pyro 7 hired as one transceiver monitor.",
    "CAT-EZUP-SIDEKIT": "Sidewall and weight kit hired with the canopy, not as separate catalogue fixtures.",
    "GR-MAN-143": "Magic arm kit hired as one clamp assembly.",
    "GR-MSE-MENACE": "Menace arm kit hired as one rigging arm.",
    "FLT-ARRI-LMB6X6": "LMB 6x6 Pro set is a matte-box assembly; component order codes were not confirmed in this pass.",
    "DIT-AUT-EXP17": "Teleprompter package hired as one prompting system.",
    "LNS-ARRI-MP-SET": "Brownian Motion Master Prime hire set; individual focal-length order codes were not confirmed in this pass.",
    "LNS-ARRI-UP-SET": "Brownian Motion Ultra Prime hire set; individual focal-length order codes were not confirmed in this pass.",
    "LT-KINO-DIVA401": "Diva-Lite 401 is one fixture with onboard ballast, gel frame, and louver.",
    "LT-KINO-DIVA400": "Diva-Lite 400 is one fixture with onboard ballast.",
    "LT-KINO-SEL30": "Select LED 30 is one LED fixture.",
    "LT-KINO-CEL250": "Celeb 250 is one LED fixture.",
    "SUP-PAN-GARRY": "Garry Wheels are one skateboard wheel set sold under Panther order code 315288.",
    "LC-ARRI-SCRIMSET": "Scrim set hired as one bag of full and half scrims.",
}


def set_contents_for(product_code: str) -> list[dict]:
    from av_rental.catalog_kit_visibility import enrich_content_row

    code = (product_code or "").strip().upper()
    if code not in SET_CONTENTS:
        return []
    products = {}
    try:
        from av_rental.catalog_products import GEAR_PRODUCTS

        products = {row["product_code"]: row for row in GEAR_PRODUCTS}
    except Exception:
        products = {}
    return [
        enrich_content_row(row, products.get(row.get("component_product") or ""))
        for row in SET_CONTENTS[code]
    ]


from av_rental.catalog_power_profiles import grounding_set_contents
from av_rental.catalog_products_power import POWER_SET_CONTENTS

SET_CONTENTS.update(POWER_SET_CONTENTS)
SET_CONTENTS.update(grounding_set_contents())
