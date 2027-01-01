"""Verified spare and accessory numbers for grip, dolly, crane, and camera-support SKUs."""

from __future__ import annotations

from av_rental.catalog_spare_parts import _sp

FSH = "https://www.jlfisher.com/_files/ugd/9e1783_9b0fac44642946fb97cbfadfc861affc.pdf"
FSH_NEW = "https://www.jlfisher.com/_files/ugd/9e1783_6a6726beca754e29b50e15acad84b4c6.pdf"
FSH_SBWS = "https://www.jlfisher.com/_files/ugd/9e1783_dde79df8793740b38856f36cb4cb7889.pdf"
ARRI_SUP = "https://www.arri.com/resource/blob/73142/cd4f39af26a9501dfc83b70d026e0ffc/6-4-1-support-accessories-data.pdf"
ARRI_SRH = "https://www.arri.com/resource/blob/212420/d886da8d10f6475a01e27249037bd182/8-4-0-stabilized-remote-head-srh-360-and-srh-3-sets-data.pdf"
ARRI_TRI = "https://www.arri.com/resource/blob/281738/db348a0093c9de318855960c86399acf/8-2-1-trinity-2-sets-data.pdf"
ARRI_ART = "https://shop.arri.com/ARTEMIS-2-1.8in-Standard-Post-Basic-Set/KK.0044424"
MSE_TRACK = "https://www.msegrip.com/products/track-sst"
MSE_DOOR = "https://www.msegrip.com/products/doorway-dolly"
CHP_SPW4 = "https://www.chapman-leonard.com/product/super-peewee-iv/"
PAN_FOXY = "https://www.panther.tv/p/foxy-pro"

FISHER = "SUP-FSH-10DOLLY, SUP-FSH-11DOLLY"
SRH = "SUP-ARRI-SRH3, SUP-ARRI-SRH360"
STAB = "SUP-ARRI-TRINITY2, SUP-ARRI-ARTEMIS2, SUP-ARRI-MAXIMA-GM"


def _fisher_tree() -> tuple[dict, ...]:
    return (
        _sp("SLT 4-way level head", "SLT", FSH, kind="Mount / Clamp", compatible_with=FISHER),
        _sp("HS hand screw for SLT", "HS", FSH, kind="Mount / Clamp", compatible_with=FISHER),
        _sp("Small seat", "ST", FSH, kind="Accessory", compatible_with=FISHER),
        _sp("Large seat", "S", FSH, kind="Accessory", compatible_with=FISHER),
        _sp("Push posts", "PP", FSH, kind="Accessory", qty=2, compatible_with=FISHER),
        _sp("Low side boards", "LT", FSH, kind="Accessory", qty=2, compatible_with=FISHER),
        _sp("Front boards", "F", FSH, kind="Accessory", qty=2, compatible_with=FISHER),
        _sp("High side board left", "HTL", FSH, kind="Accessory", compatible_with=FISHER),
        _sp("High side board right", "HTR", FSH, kind="Accessory", compatible_with=FISHER),
        _sp("Carry handles", "CH", FSH, kind="Accessory", qty=2, compatible_with=FISHER),
        _sp("Power cord", "PC", FSH, kind="Cable", compatible_with=FISHER),
        _sp("Front pins", "FPIN", FSH, kind="Mount / Clamp", qty=2, compatible_with=FISHER),
        _sp("Knee bumper", "BPR", FSH, kind="Accessory", compatible_with=FISHER),
        _sp("Pneumatic tires large", "TLW", FSH, kind="Consumable", qty=4, compatible_with=FISHER),
        _sp("Pneumatic tires small", "TSW", FSH, kind="Consumable", qty=4, compatible_with=FISHER),
        _sp("Battery box", "PBY", FSH, kind="Power", compatible_with=FISHER),
        _sp("Beam step standing platform", "BST", FSH, kind="Accessory", compatible_with=FISHER),
        _sp("Diving board left", "DTL", FSH, kind="Accessory", compatible_with=FISHER),
        _sp("Diving board right", "DTR", FSH, kind="Accessory", compatible_with=FISHER),
        _sp("Camera riser 3 in", "R3", FSH, kind="Mount / Clamp", compatible_with=FISHER),
        _sp("Camera riser 6 in", "R6", FSH, kind="Mount / Clamp", compatible_with="SUP-FSH-10DOLLY, SUP-FSH-R6"),
        _sp("Camera riser 12 in", "R12", FSH, kind="Mount / Clamp", compatible_with="SUP-FSH-10DOLLY, SUP-FSH-R12"),
        _sp("Heavy duty riser 18 in", "RJ18", FSH, kind="Mount / Clamp", compatible_with=FISHER),
        _sp("Heavy duty riser 24 in", "RJ24", FSH, kind="Mount / Clamp", compatible_with=FISHER),
        _sp("4-way low level head", "LHT", FSH, kind="Mount / Clamp", compatible_with=FISHER),
        _sp("Waffle adapter", "WAT", FSH_NEW, kind="Mount / Clamp", compatible_with=FISHER),
        _sp("75 mm ball adapter", "75A", FSH, kind="Mount / Clamp", compatible_with=FISHER),
        _sp("100 mm ball adapter", "100A", FSH, kind="Mount / Clamp", compatible_with=FISHER),
        _sp("150 mm ball adapter", "150A", FSH, kind="Mount / Clamp", compatible_with=FISHER),
        _sp("Camera offset 10 in", "U", FSH, kind="Mount / Clamp", compatible_with=FISHER),
        _sp("Camera offset 24 in", "TH", FSH, kind="Mount / Clamp", compatible_with=FISHER),
        _sp("Rotating offset", "RO", FSH, kind="Mount / Clamp", compatible_with=FISHER),
        _sp("90 degree camera angle plate", "AP", FSH, kind="Mount / Clamp", compatible_with=FISHER),
        _sp("Round track wheels", "TTW", FSH, kind="Replacement", compatible_with="SUP-FSH-10DOLLY, SUP-FSH-TTW"),
        _sp("Soft wheels", "SWT", FSH, kind="Consumable", compatible_with=FISHER),
        _sp("Skateboard wheels", "SBWS", FSH, kind="Replacement", compatible_with="SUP-FSH-10DOLLY, SUP-FSH-SBWS"),
        _sp("Skateboard wheel sheet part", "10-45-106", FSH_SBWS, kind="Replacement", compatible_with="SUP-FSH-SBWS"),
        _sp("Straight round track 8 ft", "TR", FSH, kind="Accessory", compatible_with="SUP-FSH-TR8"),
        _sp("Curved track 20 ft diameter", "CR", FSH, kind="Accessory", compatible_with="SUP-FSH-CR20"),
        _sp("Track ramp for round track", "RMPR", FSH, kind="Accessory", compatible_with=FISHER),
        _sp("Track wedges", "WED", FSH, kind="Consumable", compatible_with=FISHER),
        _sp("Center mount with RJ12 riser", "CM", FSH, kind="Mount / Clamp", compatible_with=FISHER),
        _sp("Dolly jack", "UDJ", FSH_NEW, kind="Accessory", compatible_with=FISHER),
        _sp("Push bar", "PB", FSH, kind="Accessory", compatible_with=FISHER),
        _sp("Model 23 sectional jib arm", "JIB23", FSH, kind="Accessory", compatible_with="SUP-FSH-23JIB"),
    )


GRIP_SPARES: dict[str, tuple[dict, ...]] = {
    "SUP-FSH-10DOLLY": _fisher_tree(),
    "SUP-FSH-11DOLLY": (
        _sp("Round track wheels for Model 11", "TTW", FSH_NEW, kind="Replacement", compatible_with="SUP-FSH-10DOLLY"),
        _sp("Dolly jack", "UDJ", FSH_NEW, kind="Accessory", compatible_with="SUP-FSH-10DOLLY"),
        _sp("Waffle adapter", "WAT", FSH_NEW, kind="Mount / Clamp", compatible_with="SUP-FSH-10DOLLY"),
    ),
    "SUP-FSH-23JIB": (
        _sp("Model 23 sectional jib arm", "JIB23", FSH, kind="Replacement", compatible_with="SUP-FSH-10DOLLY"),
        _sp("Center mount with RJ12 riser", "CM", FSH, kind="Mount / Clamp", compatible_with="SUP-FSH-10DOLLY"),
    ),
    "RIG-ARRI-BP8": (
        _sp("Bridge Plate BP-8 19 mm", "K2.0031436", ARRI_SUP, kind="Replacement"),
        _sp("Bridge Plate Set BP-8 19 mm", "K2.47090.0", ARRI_SUP, kind="Replacement"),
        _sp("Lens Support LS-9 for 19 mm rods", "K2.47227.0", ARRI_SUP, kind="Mount / Clamp"),
        _sp("Rod Support Bracket RSB-19", "K2.0000440", ARRI_SUP, kind="Mount / Clamp"),
        _sp("Bottom dovetail plate 12 in", "K2.0015896", ARRI_SUP, kind="Mount / Clamp", compatible_with="RIG-ARRI-DOVETAIL12"),
    ),
    "RIG-ARRI-BP9": (
        _sp("Bridge Plate Set BP-9 15 mm", "K2.47091.0", ARRI_SUP, kind="Replacement"),
        _sp("Lens Support LS-10 for 15 mm rods", "K2.47228.0", ARRI_SUP, kind="Mount / Clamp"),
        _sp("Rod Support Bracket RSB-15", "K2.0000437", ARRI_SUP, kind="Mount / Clamp"),
        _sp("Lightweight Lens Support LLS-1", "K2.0017029", ARRI_SUP, kind="Mount / Clamp"),
        _sp("Bottom dovetail plate 12 in", "K2.0015896", ARRI_SUP, kind="Mount / Clamp", compatible_with="RIG-ARRI-DOVETAIL12"),
    ),
    "RIG-ARRI-DOVETAIL12": (
        _sp("Bottom dovetail plate 18 in", "K2.0015950", ARRI_SUP, kind="Replacement", compatible_with="RIG-ARRI-DOVETAIL18"),
        _sp("Bottom dovetail plate 24 in", "K2.0015952", ARRI_SUP, kind="Replacement"),
        _sp("Bottom dovetail plate 6 in", "K2.0020427", ARRI_SUP, kind="Replacement"),
        _sp("Quick Release HD Baseplate", "K2.47796.0", ARRI_SUP, kind="Mount / Clamp"),
        _sp("Support Rod Holder 19 mm", "K2.47798.0", ARRI_SUP, kind="Mount / Clamp"),
        _sp("Support Rod Holder 15 mm", "K2.47799.0", ARRI_SUP, kind="Mount / Clamp"),
    ),
    "RIG-ARRI-DOVETAIL18": (
        _sp("Bottom dovetail plate 12 in", "K2.0015896", ARRI_SUP, kind="Replacement", compatible_with="RIG-ARRI-DOVETAIL12"),
        _sp("Bottom dovetail plate 24 in", "K2.0015952", ARRI_SUP, kind="Replacement"),
    ),
    "RIG-ARRI-RMB3": (
        _sp("Rod Mounting Bracket RMB-9", "K2.0049530", ARRI_SUP, kind="Mount / Clamp"),
        _sp("15 mm reduction insert", "K2.66255.0", ARRI_SUP, kind="Mount / Clamp"),
        _sp("Rosette Extension REX-40", "K2.0049430", ARRI_SUP, kind="Mount / Clamp"),
        _sp("Rod Clamp for REX-40", "K2.0048099", ARRI_SUP, kind="Mount / Clamp"),
    ),
    "RIG-ARRI-CSP1": (
        _sp("Camera Shoulder Pad CSP-1", "K2.0006807", ARRI_SUP, kind="Replacement"),
        _sp("Universal Shoulder Pad USP-2", "K2.66209.0", ARRI_SUP, kind="Accessory"),
        _sp("Quick Release Plate QRP-1", "K2.0000399", ARRI_SUP, kind="Mount / Clamp", compatible_with="RIG-ARRI-QRP1"),
    ),
    "RIG-ARRI-QRP1": (
        _sp("Quick Release HD Baseplate", "K2.47796.0", ARRI_SUP, kind="Mount / Clamp", compatible_with="RIG-ARRI-DOVETAIL12"),
    ),
    "SUP-ARRI-SRH3": (
        _sp("RCP-2 remote control, standard joystick", "K2.0037288", ARRI_SRH, kind="Accessory", compatible_with=SRH),
        _sp("CSS Short QL Plate 200 mm", "K2.0019295", ARRI_SRH, kind="Mount / Clamp", compatible_with=STAB),
        _sp("SRH Mitchell Mount", "K2.0019298", ARRI_SRH, kind="Mount / Clamp", compatible_with=SRH),
        _sp("SRH FS CAN Bus Cable 10 m", "K2.0019302", ARRI_SRH, kind="Cable", compatible_with=SRH),
        _sp("SRH battery power cable 12/24 V 0.5 m", "K2.0019306", ARRI_SRH, kind="Cable", compatible_with=SRH),
        _sp("SRH battery power cable 24 V 10 m", "K2.0021427", ARRI_SRH, kind="Cable", compatible_with=SRH),
        _sp("SRH battery power cable 12 V 10 m", "K2.0021428", ARRI_SRH, kind="Cable", compatible_with=SRH),
        _sp("Tool for Mitchell Mount", "K2.0037208", ARRI_SRH, kind="Accessory", compatible_with=SRH),
        _sp("Case for SRH-3", "K2.0016285", ARRI_SRH, kind="Case / Foam"),
        _sp("Slip Ring Upgrade for SRH-3 pan axis", "K2.0037422", "https://www.arri.com/en/cine-systems/camera-stabilizer-systems/legacy/stabilized-remote-heads/srh-3", kind="Replacement"),
    ),
    "SUP-ARRI-SRH360": (
        _sp("RCP-2 remote control, standard joystick", "K2.0037288", ARRI_SRH, kind="Accessory", compatible_with=SRH),
        _sp("SRH Mitchell Mount", "K2.0019298", ARRI_SRH, kind="Mount / Clamp", compatible_with=SRH),
        _sp("SRH FS CAN Bus Cable 10 m", "K2.0019302", ARRI_SRH, kind="Cable", compatible_with=SRH),
        _sp("CSS Short QL Plate 200 mm", "K2.0019295", ARRI_SRH, kind="Mount / Clamp", compatible_with=STAB),
    ),
    "SUP-ARRI-TRINITY2": (
        _sp("TRH-2 TRINITY 2 Head", "K2.0042636", ARRI_TRI, kind="Replacement"),
        _sp("TRH-2 Ring Main Cable", "K2.0042631", ARRI_TRI, kind="Cable"),
        _sp("DUB-3 Dovetail Utility Base", "K2.0040347", ARRI_TRI, kind="Mount / Clamp"),
        _sp("SAM-Zero stabilizer adapter mount", "K2.0041201", ARRI_TRI, kind="Mount / Clamp", compatible_with="SUP-ARRI-ARTEMIS2"),
        _sp("ARTEMIS gimbal 1.8 in", "K2.0010493", ARRI_TRI, kind="Replacement", compatible_with="SUP-ARRI-ARTEMIS2"),
        _sp("ARTEMIS carbon center post 1.8 in", "K2.0010489", ARRI_TRI, kind="Replacement", compatible_with="SUP-ARRI-ARTEMIS2"),
        _sp("TST-2 ARTEMIS top stage", "K2.0038249", ARRI_TRI, kind="Replacement", compatible_with="SUP-ARRI-ARTEMIS2"),
        _sp("BHM-2 battery hanger module", "K2.0037739", ARRI_TRI, kind="Power", compatible_with="SUP-ARRI-ARTEMIS2"),
        _sp("BMS-2 battery mounting base", "K2.0039300", ARRI_TRI, kind="Power", qty=2, compatible_with="SUP-ARRI-ARTEMIS2"),
        _sp("TPD-2 TRINITY pendulum", "K2.0036377", ARRI_TRI, kind="Replacement"),
        _sp("RCP-3 remote control panel", "K2.0041090", ARRI_TRI, kind="Accessory"),
        _sp("Counterweight CW-1 150 g", "K2.0033569", ARRI_TRI, kind="Accessory", qty=4),
        _sp("Support rods 305 mm 19 mm", "K2.0041327", ARRI_TRI, kind="Mount / Clamp", compatible_with="SUP-ARRI-ARTEMIS2"),
        _sp("Gold Mount for BMS-2 set", "K0.0044355", ARRI_TRI, kind="Power", compatible_with="SUP-ARRI-ARTEMIS2"),
        _sp("V-Mount for BMS-2 set", "K0.0044356", ARRI_TRI, kind="Power", compatible_with="SUP-ARRI-ARTEMIS2"),
        _sp("B-Mount for BMS-2 set", "K0.0044357", ARRI_TRI, kind="Power", compatible_with="SUP-ARRI-ARTEMIS2"),
        _sp("Master Grip TRINITY 2 one controller", "K0.0044362", ARRI_TRI, kind="Accessory"),
        _sp("TRINITY Skater", "K2.0049637", ARRI_TRI, kind="Accessory"),
    ),
    "SUP-ARRI-ARTEMIS2": (
        _sp("SAM-Zero stabilizer adapter mount", "K2.0041201", ARRI_ART, kind="Mount / Clamp", compatible_with="SUP-ARRI-TRINITY2"),
        _sp("ARTEMIS gimbal 1.8 in", "K2.0010493", ARRI_ART, kind="Replacement", compatible_with="SUP-ARRI-TRINITY2"),
        _sp("ARTEMIS carbon center post 1.8 in", "K2.0010489", ARRI_ART, kind="Replacement", compatible_with="SUP-ARRI-TRINITY2"),
        _sp("TST-2 ARTEMIS top stage", "K2.0038249", ARRI_ART, kind="Replacement", compatible_with="SUP-ARRI-TRINITY2"),
        _sp("BST-2 ARTEMIS 2 bottom stage", "K2.0039975", ARRI_ART, kind="Replacement"),
        _sp("BHM-2 battery hanger module", "K2.0037739", ARRI_ART, kind="Power", compatible_with="SUP-ARRI-TRINITY2"),
        _sp("BMS-2 battery mounting base", "K2.0039300", ARRI_ART, kind="Power", qty=2, compatible_with="SUP-ARRI-TRINITY2"),
        _sp("Gold Mount for BMS-2 set", "K0.0044355", ARRI_ART, kind="Power", compatible_with="SUP-ARRI-TRINITY2"),
        _sp("V-Mount for BMS-2 set", "K0.0044356", ARRI_ART, kind="Power", compatible_with="SUP-ARRI-TRINITY2"),
        _sp("B-Mount for BMS-2 set", "K0.0044357", ARRI_ART, kind="Power", compatible_with="SUP-ARRI-TRINITY2"),
    ),
    "SUP-ARRI-MAXIMA-GM": (
        _sp("MAXIMA handheld pro set V-Mount", "K0.0013399", "https://www.arri.com/en/cine-systems/camera-stabilizer-systems/legacy/maxima", kind="Replacement"),
        _sp("CSS Short QL Plate 200 mm", "K2.0019295", ARRI_SRH, kind="Mount / Clamp", compatible_with=SRH),
    ),
    "SUP-MSE-DOORWAY": (
        _sp("Doorway dolly", "395100", MSE_DOOR, kind="Replacement"),
        _sp("Hot Buttons combination track wheels", "395001", "https://www.msegrip.com/products/hot-buttons", kind="Replacement", compatible_with="SUP-MSE-HOTBTN"),
        _sp("Lazy Suzy", "415152", MSE_DOOR, kind="Accessory"),
        _sp("Bazooka", "377702", MSE_DOOR, kind="Mount / Clamp"),
        _sp("Doorway dolly steel tube 12 in", "395000-18B", "https://www.msegrip.com/products/pn-395000-18b-dwd-tb-st-1-0d-12-0-chrome", kind="Replacement"),
        _sp("Track wedge", "399734", MSE_TRACK, kind="Consumable", compatible_with="GR-MSE-WEDGE"),
    ),
    "SUP-MSE-TRACK8": (
        _sp("Straight track 4 ft", "397070", MSE_TRACK, kind="Replacement", compatible_with="SUP-MSE-TRACK4"),
        _sp("Straight track 10 ft", "397067", MSE_TRACK, kind="Replacement", compatible_with="SUP-MSE-TRACK10"),
        _sp("Curved track 20 ft diameter", "397059", MSE_TRACK, kind="Replacement", compatible_with="SUP-MSE-CURVE20"),
        _sp("Track wedge", "399734", MSE_TRACK, kind="Consumable", compatible_with="GR-MSE-WEDGE"),
    ),
    "GR-MSE-APBX-FULL": (
        _sp("Track wedge", "399734", "https://www.msegrip.com/products/wedges", kind="Consumable", compatible_with="GR-MSE-WEDGE"),
    ),
    "SUP-CHP-SPW4": (
        _sp("Super PeeWee IV dolly", "1670", CHP_SPW4, kind="Replacement"),
        _sp("Full Package PeeWee IV", "01671", "https://www.chapman-leonard.com/product/full-package-peewee-iv/", kind="Accessory", compatible_with="SUP-CHP-PW4-FULL"),
    ),
    "SUP-CHP-PW4-FULL": (
        _sp("Super PeeWee IV dolly", "1670", CHP_SPW4, kind="Replacement", compatible_with="SUP-CHP-SPW4"),
    ),
    "SUP-CHP-HYB5": (
        _sp("Hybrid V dolly", "2360", "https://www.chapman-leonard.com/product/hybrid-v/", kind="Replacement"),
    ),
    "SUP-CHP-HUS5": (
        _sp("Hustler V dolly", "21010", "https://www.chapman-leonard.com/product/hustler-v/", kind="Replacement"),
    ),
    "SUP-PAN-FOXY": (
        _sp("Matrix Adapter for Foxy", "314642", PAN_FOXY, kind="Mount / Clamp", compatible_with="SUP-PAN-MATRIX"),
    ),
    "SUP-PAN-EVO": (
        _sp("Garry Wheels skateboard set", "315288", "https://www.panther.tv/product/315288", kind="Replacement", compatible_with="SUP-PAN-GARRY"),
    ),
    "SUP-PAN-TWISTER": (
        _sp("Go Kart wheels for Twister", "204809", "https://www.panther.tv/p/twister", kind="Replacement"),
        _sp("Garry Wheels skateboard set", "315288", "https://www.panther.tv/product/315288", kind="Accessory", compatible_with="SUP-PAN-GARRY"),
    ),
    "SUP-OCON-2575D": (
        _sp("Large pan handle", "2575-107", "https://www.ocon.com/products/support-accessories/large-pan-handle-for-2065-2575-120ex/", kind="Accessory"),
    ),
}
