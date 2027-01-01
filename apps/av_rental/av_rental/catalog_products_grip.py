"""Grip, dolly, crane, and camera-support SKUs for the rental catalogue.

Manufacturer part numbers are included only when a manufacturer page, brochure,
or spare-parts list publishes them. Otherwise the number stays blank and flagged.
"""

from __future__ import annotations

from av_rental.catalog_products_expand import _u, _v
from av_rental.catalog_products_extra import _p

CHP = "https://www.chapman-leonard.com"
FSH = "https://www.jlfisher.com/_files/ugd/9e1783_9b0fac44642946fb97cbfadfc861affc.pdf"
ARRI_SUP = "https://www.arri.com/resource/blob/73142/cd4f39af26a9501dfc83b70d026e0ffc/6-4-1-support-accessories-data.pdf"
ARRI_SRH = "https://www.arri.com/resource/blob/212420/d886da8d10f6475a01e27249037bd182/8-4-0-stabilized-remote-head-srh-360-and-srh-3-sets-data.pdf"
ARRI_TRI = "https://www.arri.com/resource/blob/281738/db348a0093c9de318855960c86399acf/8-2-1-trinity-2-sets-data.pdf"
MSE_TRACK = "https://www.msegrip.com/products/track-sst"
MSE_DOOR = "https://www.msegrip.com/products/doorway-dolly"


def _dolly(code, name, brand, mpn, url, weight, rate, value, specs, verified=True):
    row = _p(code, name, brand, "SUP-STUDIO-DOLLY", mpn, url, "Camera Support", "Mitchell", weight, 0.0, rate, value, specs)
    return _v(row, url) if verified else _u(row, url)


def _jib(code, name, brand, mpn, url, weight, rate, value, specs, verified=True):
    row = _p(code, name, brand, "SUP-JIB-ARM", mpn, url, "Camera Support", "Mitchell / remote head", weight, 0.0, rate, value, specs)
    return _v(row, url) if verified else _u(row, url)


def _grip(code, name, brand, item_type, mpn, url, weight, rate, value, specs, verified=True, consumable=0):
    row = _p(code, name, brand, item_type, mpn, url, "Grip & Support", "Grip", weight, 0.0, rate, value, specs, is_consumable=consumable)
    return _v(row, url) if verified else _u(row, url)


GRIP_GEAR_PRODUCTS = (
    # Chapman/Leonard dollies and cranes. SKUs below are the numbers printed on the manufacturer pages.
    _dolly("SUP-CHP-SPW4", "Chapman/Leonard Super PeeWee IV", "Chapman/Leonard", "1670",
           f"{CHP}/product/super-peewee-iv/", 134.0, 450.0, 78000.0,
           "Three-mode steering; 350 lb payload; 24.5 in tubular or 880 mm track."),
    _dolly("SUP-CHP-SPW3P", "Chapman/Leonard Super PeeWee III+", "Chapman/Leonard", "16610",
           f"{CHP}/product/super-peewee-iii/", 127.0, 380.0, 62000.0,
           "250 lb payload; 4 lifts per charge; 24.5 in or 880 mm track."),
    _dolly("SUP-CHP-SPW5", "Chapman/Leonard Super PeeWee V", "Chapman/Leonard", "17701",
           f"{CHP}/product/super-peewee-v/", 134.0, 480.0, 82000.0,
           "5 Series dolly with lithium battery, heater, and three-mode steering."),
    _dolly("SUP-CHP-HYB5", "Chapman/Leonard Hybrid V", "Chapman/Leonard", "2360",
           f"{CHP}/product/hybrid-v/", 160.0, 520.0, 88000.0,
           "Hybrid V dolly with lithium battery, USB and XLR power, and integrated heater."),
    _dolly("SUP-CHP-HUS5", "Chapman/Leonard Hustler V", "Chapman/Leonard", "21010",
           f"{CHP}/product/hustler-v/", 180.0, 540.0, 92000.0,
           "Hustler V 5 Series dolly with lithium battery and accessory cart."),
    _jib("SUP-CHP-TITAN2", "Chapman/Leonard Titan II mobile crane", "Chapman/Leonard", "6420",
         f"{CHP}/product/titan-ii/", 0.0, 1800.0, 420000.0,
         "Six-wheel steering and drive mobile crane with auto-level arm."),
    _jib("SUP-CHP-ELECTRA2", "Chapman/Leonard Electra II / Nike stage crane", "Chapman/Leonard", "3410",
         f"{CHP}/product/electra-ii/", 0.0, 950.0, 160000.0,
         "Electric stage crane with 360 degree arm swing and hydraulic chassis."),
    _jib("SUP-CHP-ZEUS", "Chapman/Leonard Zeus stage crane", "Chapman/Leonard", "3710",
         f"{CHP}/product/zeus", 2177.0, 1100.0, 190000.0,
         "Eight-tyre electric stage crane; 1,300 lb payload; 16 ft 2 in lens height with 12 in riser."),
    _dolly("SUP-CHP-SPW4P", "Chapman/Leonard Super PeeWee IV+", "Chapman/Leonard", "",
           f"{CHP}/product/super-peewee-iv-plus/", 134.0, 460.0, 80000.0,
           "Super PeeWee IV+ with clutch steering column and aluminium side boards.", verified=False),
    _dolly("SUP-CHP-HYB3", "Chapman/Leonard Hybrid III", "Chapman/Leonard", "",
           f"{CHP}/product/hybrid-iii/", 150.0, 470.0, 76000.0,
           "Hybrid III with hydraulic oil heater and universal stop valve. Page lists a 700 lb payload.", verified=False),
    _dolly("SUP-CHP-HYB4", "Chapman/Leonard Hybrid IV", "Chapman/Leonard", "",
           f"{CHP}/product/hybrid-iv/", 155.0, 490.0, 80000.0,
           "Hybrid IV dolly. Manufacturer page did not publish a SKU.", verified=False),
    _dolly("SUP-CHP-HUS4", "Chapman/Leonard Hustler IV", "Chapman/Leonard", "",
           f"{CHP}/product/hustler-iv/", 170.0, 500.0, 84000.0,
           "Hustler IV dolly. Manufacturer page did not publish a SKU.", verified=False),
    _dolly("SUP-CHP-COBRA", "Chapman/Leonard Cobra dolly", "Chapman/Leonard", "",
           f"{CHP}/product/cobra/", 90.0, 280.0, 42000.0,
           "Compact Cobra dolly for 16 in track. Manufacturer page did not publish a SKU.", verified=False),
    _dolly("SUP-CHP-SIDEWINDER", "Chapman/Leonard Sidewinder", "Chapman/Leonard", "",
           f"{CHP}/product/sidewinder/", 0.0, 780.0, 140000.0,
           "Eight-wheel electric dolly with hydraulic floor locks. Manufacturer page did not publish a SKU.", verified=False),
    _jib("SUP-CHP-LENNY3", "Chapman/Leonard Lenny Arm III", "Chapman/Leonard", "",
         f"{CHP}/product/lenny-arm-iii", 42.0, 220.0, 16000.0,
         "Lenny Arm III with 5 ft aluminium sections. Manufacturer page did not publish a SKU.", verified=False),
    _jib("SUP-CHP-LENNYMINI", "Chapman/Leonard Lenny Mini", "Chapman/Leonard", "",
         f"{CHP}/product/lenny-mini", 18.0, 140.0, 9000.0,
         "Compact Lenny Mini crane arm. Manufacturer page did not publish a SKU.", verified=False),
    _jib("SUP-CHP-LENNY2P", "Chapman/Leonard Lenny Arm II Plus", "Chapman/Leonard", "",
         f"{CHP}/product/lenny-arm-ii-plus", 28.0, 180.0, 12000.0,
         "Lenny Arm II Plus, under 12 in square, 4 ft sections. Manufacturer page did not publish a SKU.", verified=False),
    _v(_p("SUP-CHP-PW4-FULL", "Chapman/Leonard Full Package PeeWee IV", "Chapman/Leonard", "SUP-STUDIO-DOLLY", "01671",
          f"{CHP}/product/full-package-peewee-iv/", "Camera Support", "Mitchell", 134.0, 0.0, 520.0, 86000.0,
          "Full PeeWee IV accessory package built around the Super PeeWee IV."),
       f"{CHP}/product/full-package-peewee-iv/"),
    _u(_p("SUP-CHP-RISER12", "Chapman/Leonard 12 in camera riser", "Chapman/Leonard", "SUP-HIHAT", "",
          f"{CHP}/product-category/camera-dollies/", "Camera Support", "Mitchell", 4.0, 0.0, 18.0, 420.0,
          "12 in camera riser listed on the Chapman dolly catalogue. No separate SKU was published."),
       f"{CHP}/product-category/camera-dollies/"),
    _u(_p("SUP-CHP-RISER3", "Chapman/Leonard 3 in camera riser", "Chapman/Leonard", "SUP-HIHAT", "",
          f"{CHP}/product-category/camera-dollies/", "Camera Support", "Mitchell", 2.0, 0.0, 12.0, 280.0,
          "3 in camera riser listed on the Chapman dolly catalogue. No separate SKU was published."),
       f"{CHP}/product-category/camera-dollies/"),
    _u(_p("SUP-CHP-RISER6", "Chapman/Leonard 6 in camera riser", "Chapman/Leonard", "SUP-HIHAT", "",
          f"{CHP}/product-category/camera-dollies/", "Camera Support", "Mitchell", 2.5, 0.0, 14.0, 320.0,
          "6 in camera riser listed on the Chapman dolly catalogue. No separate SKU was published."),
       f"{CHP}/product-category/camera-dollies/"),
    _u(_p("SUP-CHP-SEAT", "Chapman/Leonard Mitchell dolly seat", "Chapman/Leonard", "SUP-SLIDER-DOLLY", "",
          f"{CHP}/product/super-peewee-iv/", "Camera Support", "Mitchell", 6.0, 0.0, 16.0, 380.0,
          "Castle-ring Mitchell dolly seat with locking pin, listed in the Super PeeWee IV rental package."),
       f"{CHP}/product/super-peewee-iv/"),
    _u(_p("SUP-CHP-TRACKBAR", "Chapman/Leonard tracking bar SPW IV", "Chapman/Leonard", "SUP-SLIDER-DOLLY", "",
          f"{CHP}/product/super-peewee-iv/", "Camera Support", "Dolly chassis", 5.0, 0.0, 14.0, 340.0,
          "Tracking bar listed in the Super PeeWee IV standard rental package."),
       f"{CHP}/product/super-peewee-iv/"),
    _u(_p("SUP-CHP-BATT5", "Chapman/Leonard 5 Series lithium battery", "Chapman/Leonard", "SUP-STUDIO-DOLLY", "",
          f"{CHP}/product/hybrid-v/", "Camera Support", "Dolly chassis", 8.0, 0.0, 35.0, 1800.0,
          "Lithium battery listed in the Hybrid V and Hustler V standard packages."),
       f"{CHP}/product/hybrid-v/"),

    # J.L. Fisher accessories published in the Model 10 brochure.
    _v(_p("SUP-FSH-R12", "J.L. Fisher R12 camera riser 12 in", "J.L. Fisher", "SUP-HIHAT", "R12",
          FSH, "Camera Support", "Mitchell", 3.5, 0.0, 16.0, 380.0, "12 in camera riser from the Model 10 brochure."), FSH),
    _v(_p("SUP-FSH-R6", "J.L. Fisher R6 camera riser 6 in", "J.L. Fisher", "SUP-HIHAT", "R6",
          FSH, "Camera Support", "Mitchell", 2.4, 0.0, 14.0, 320.0, "6 in camera riser from the Model 10 brochure."), FSH),
    _v(_p("SUP-FSH-TTW", "J.L. Fisher TTW round track wheels", "J.L. Fisher", "SUP-STUDIO-DOLLY", "TTW",
          FSH, "Camera Support", "Round track", 18.0, 0.0, 45.0, 2400.0, "Round track wheel set for the Model 10."), FSH),
    _v(_p("SUP-FSH-SBWS", "J.L. Fisher SBWS skateboard wheels", "J.L. Fisher", "SUP-STUDIO-DOLLY", "SBWS",
          FSH, "Camera Support", "Round track", 22.0, 0.0, 55.0, 3200.0, "Fully articulated skateboard wheels, part 10-45-106 on the Fisher sheet."), FSH),
    _v(_p("SUP-FSH-TR8", "J.L. Fisher TR 8 ft straight round track", "J.L. Fisher", "SUP-SLIDER-DOLLY", "TR",
          FSH, "Camera Support", "24.5 in track", 13.7, 0.0, 28.0, 680.0, "8 ft straight round track section, 24.5 in centres."), FSH),
    _v(_p("SUP-FSH-CR20", "J.L. Fisher CR 20 ft curved track section", "J.L. Fisher", "SUP-SLIDER-DOLLY", "CR",
          FSH, "Camera Support", "24.5 in track", 13.2, 0.0, 32.0, 820.0, "Curved track section for a 20 ft diameter circle."), FSH),

    # ARRI camera support and stabilised systems.
    _v(_p("RIG-ARRI-BP9", "ARRI BP-9 15 mm studio bridge plate", "ARRI", "RIG-BRIDGE-PLATE", "K2.0031435",
          "https://shop.arri.com/Bridge-Plate-BP-9/K2.0031435", "Camera Rigging", "15 mm studio", 0.9, 0.0, 18.0, 900.0,
          "Bridge plate BP-9 for 15 mm studio rods."),
       "https://www.arri.com/en/cine-systems/mechanical-accessories/camera-support-systems/camera-independent-accessories/bridge-plates"),
    _v(_p("RIG-ARRI-DOVETAIL18", "ARRI bottom dovetail plate 18 in", "ARRI", "RIG-DOVETAIL", "K2.0015950",
          ARRI_SUP, "Camera Rigging", "ARRI dovetail", 1.4, 0.0, 16.0, 620.0, "Bottom dovetail plate 450 mm / 18 in."), ARRI_SUP),
    _v(_p("RIG-ARRI-QRP1", "ARRI QRP-1 quick release plate", "ARRI", "RIG-DOVETAIL", "K2.0000399",
          ARRI_SUP, "Camera Rigging", "ARRI dovetail", 0.4, 0.0, 12.0, 280.0, "Quick release plate QRP-1."), ARRI_SUP),
    _v(_p("SUP-ARRI-SRH3", "ARRI SRH-3 stabilised remote head", "ARRI", "SUP-REMOTE-HEAD", "K2.0037204",
          ARRI_SRH, "Camera Support", "Mitchell", 18.0, 120.0, 650.0, 48000.0,
          "SRH-3 stabilised remote head, no radio, head only."), ARRI_SRH),
    _v(_p("SUP-ARRI-SRH360", "ARRI SRH-360 stabilised remote head", "ARRI", "SUP-REMOTE-HEAD", "K2.0037203",
          ARRI_SRH, "Camera Support", "Mitchell", 22.0, 140.0, 720.0, 54000.0,
          "SRH-360 stabilised remote head, no radio."), ARRI_SRH),
    _v(_p("SUP-ARRI-TRINITY2", "ARRI TRINITY 2 basic system", "ARRI", "SUP-STEADICAM", "KK.0044429",
          "https://shop.arri.com/TRINITY-2-Basic-Set/KK.0044429", "Camera Support", "SAM plate", 16.0, 80.0, 890.0, 72000.0,
          "TRINITY 2 basic set. Battery, joystick, and monitor sets are ordered separately."),
       "https://shop.arri.com/TRINITY-2-Basic-Set/KK.0044429"),
    _v(_p("SUP-ARRI-ARTEMIS2", "ARRI ARTEMIS 2 standard post basic system", "ARRI", "SUP-STEADICAM", "KK.0044424",
          "https://shop.arri.com/ARTEMIS-2-1.8in-Standard-Post-Basic-Set/KK.0044424", "Camera Support", "SAM plate", 12.0, 60.0, 620.0, 28000.0,
          "ARTEMIS 2 1.8 in standard post basic set. Battery mount set is ordered separately."),
       "https://shop.arri.com/ARTEMIS-2-1.8in-Standard-Post-Basic-Set/KK.0044424"),
    _v(_p("SUP-ARRI-MAXIMA-GM", "ARRI MAXIMA handheld Gold Mount", "ARRI", "SUP-GIMBAL", "K0.0013398",
          "https://www.arri.com/en/cine-systems/camera-stabilizer-systems/legacy/maxima", "Camera Support", "SAM plate", 7.5, 40.0, 280.0, 18000.0,
          "MAXIMA handheld pro set, Gold Mount, payload up to 30 kg."),
       "https://www.arri.com/en/cine-systems/camera-stabilizer-systems/legacy/maxima"),

    # Matthews track, doorway accessories, clamps, wedges, sandbags.
    _v(_p("SUP-MSE-TRACK4", "Matthews stainless straight track 4 ft", "Matthews", "SUP-SLIDER-DOLLY", "397070",
          MSE_TRACK, "Camera Support", "24.5 in track", 10.2, 0.0, 22.0, 420.0, "Stainless steel straight track, 4 ft section."), MSE_TRACK),
    _v(_p("SUP-MSE-TRACK8", "Matthews stainless straight track 8 ft", "Matthews", "SUP-SLIDER-DOLLY", "397065",
          MSE_TRACK, "Camera Support", "24.5 in track", 16.3, 0.0, 28.0, 560.0, "Stainless steel straight track, 8 ft section."), MSE_TRACK),
    _v(_p("SUP-MSE-TRACK10", "Matthews stainless straight track 10 ft", "Matthews", "SUP-SLIDER-DOLLY", "397067",
          MSE_TRACK, "Camera Support", "24.5 in track", 18.1, 0.0, 32.0, 640.0, "Stainless steel straight track, 10 ft section."), MSE_TRACK),
    _v(_p("SUP-MSE-CURVE20", "Matthews stainless curved track 8 ft, 20 ft diameter", "Matthews", "SUP-SLIDER-DOLLY", "397059",
          MSE_TRACK, "Camera Support", "24.5 in track", 13.8, 0.0, 36.0, 780.0, "Curved track section for a 20 ft diameter circle."), MSE_TRACK),
    _v(_p("SUP-MSE-CURVE10", "Matthews stainless curved track 90 degree, 10 ft diameter", "Matthews", "SUP-SLIDER-DOLLY", "397080",
          MSE_TRACK, "Camera Support", "24.5 in track", 10.4, 0.0, 34.0, 720.0, "Tight-radius 90 degree curve for a 10 ft diameter circle."), MSE_TRACK),
    _v(_p("SUP-MSE-HOTBTN", "Matthews Hot Buttons track wheels", "Matthews", "SUP-DOORWAY-DOLLY", "395001",
          "https://www.msegrip.com/products/hot-buttons", "Camera Support", "Doorway dolly axle", 4.0, 0.0, 18.0, 260.0,
          "Combination track and stage wheels for the doorway dolly."),
       "https://www.msegrip.com/products/hot-buttons"),
    _grip("GR-MSE-WEDGE", "Matthews track wedge", "Matthews", "GR-APPLEBOX", "399734",
          "https://www.msegrip.com/products/wedges", 0.23, 2.0, 6.0, "Track wedge for levelling dolly track.", consumable=1),
    _grip("GR-MSE-SAND20", "Matthews saddle sandbag 20 lb", "Matthews", "GR-SANDBAG", "299700",
          "https://www.msegrip.com/products/sandbags", 9.1, 4.0, 43.0, "20 lb saddle sandbag."),
    _grip("GR-MSE-SAND35", "Matthews saddle sandbag 35 lb", "Matthews", "GR-SANDBAG", "299705",
          "https://www.msegrip.com/products/sandbags", 15.9, 5.0, 81.0, "35 lb saddle sandbag."),
    _grip("GR-MSE-MAFER", "Matthews Super Mafer clamp with pin", "Matthews", "GR-CLAMP-SUPER", "541004",
          "https://www.msegrip.com/products/super-mafer-with-pin", 0.45, 4.0, 58.0, "Super Mafer clamp with baby pin."),
    _grip("GR-MSE-MATH3", "Matthews 3 in centre-jaw Matthellini clamp", "Matthews", "GR-CLAMP-SUPER", "420101",
          "https://www.msegrip.com/products/2-end-jaw-matthellini", 0.7, 5.0, 74.0,
          "Cardellini-pattern Matthellini, 3 in centre jaw."),
    _grip("GR-MSE-MATH6", "Matthews 6 in end-jaw Matthellini clamp", "Matthews", "GR-CLAMP-SUPER", "420210",
          "https://www.msegrip.com/products/6-end-jaw-matthellini", 0.9, 5.0, 74.0,
          "Cardellini-pattern Matthellini, 6 in end jaw."),

    # Panther. Model names are published; numeric codes only where the shop page shows them.
    _dolly("SUP-PAN-EVO", "Panther Evolution dolly", "Panther", "",
           "https://www.panther.tv/refurbished-equipment/evolution-dolly", 120.0, 420.0, 70000.0,
           "Evolution dolly with studio wheels, track wheels, handset, and batteries.", verified=False),
    _dolly("SUP-PAN-STYPE", "Panther S-Type EVO scissor dolly", "Panther", "",
           "https://www.panther.tv/p/s-type-evo", 67.0, 480.0, 82000.0,
           "Electro-mechanical scissor dolly with detachable arm.", verified=False),
    _dolly("SUP-PAN-BUDDY", "Panther Buddy Plus dolly", "Panther", "",
           "https://www.panther.tv/p/buddy-plus", 90.0, 260.0, 28000.0,
           "Buddy Plus platform dolly with combi wheels.", verified=False),
    _dolly("SUP-PAN-TWISTER", "Panther Twister doorway dolly", "Panther", "",
           "https://www.panther.tv/p/twister", 55.0, 180.0, 16000.0,
           "Twister doorway dolly with front, rear, and round steering.", verified=False),
    _jib("SUP-PAN-FOXY", "Panther Foxy Pro crane", "Panther", "",
         "https://www.panther.tv/p/foxy-pro", 0.0, 640.0, 78000.0,
         "Foxy Pro modular crane, platform or remote.", verified=False),
    _v(_p("SUP-PAN-GARRY", "Panther Garry Wheels skateboard set", "Panther", "SUP-STUDIO-DOLLY", "315288",
          "https://www.panther.tv/product/315288", "Camera Support", "Dolly wheels 178-275 mm", 14.0, 0.0, 65.0, 2800.0,
          "Garry / Boogie wheels for industry-standard dollies."),
       "https://www.panther.tv/product/315288"),
    _v(_p("SUP-PAN-MATRIX", "Panther Matrix Adapter for Foxy", "Panther", "SUP-JIB-ARM", "314642",
          "https://www.panther.tv/p/foxy-pro", "Camera Support", "Foxy nose mount", 3.0, 0.0, 28.0, 900.0,
          "Matrix Adapter, 45 degree camera repositioning on Foxy cranes."),
       "https://www.panther.tv/p/foxy-pro"),

    # Technocrane / Supertechno. Spec sheets publish model names, not order codes.
    _jib("SUP-TEC-TC22", "Technocrane 22 telescopic crane", "Technocrane", "",
         "https://www.supertechno.com/files/1871-tc-22-overview-2026.pdf", 364.0, 780.0, 140000.0,
         "Lens height 6.7 m; telescopic extent 4.72 m; camera weight 13 kg.", verified=False),
    _jib("SUP-TEC-ST30", "Supertechno 30 telescopic crane", "Technocrane", "",
         "https://www.supertechno.com/files/1873-st-30-overview-2026.pdf", 1350.0, 980.0, 210000.0,
         "Lens height 9.2 m; telescopic extent 6.87 m; camera weight 35 kg.", verified=False),
    _jib("SUP-TEC-ST50", "Supertechno 50 telescopic crane", "Technocrane", "",
         "https://www.supertechno.com", 0.0, 1200.0, 260000.0,
         "Supertechno 50 class crane listed by Technocrane. Spec sheet order code was not published.", verified=False),

    # MovieBird.
    _jib("SUP-MB-MB45", "MovieBird MB45 telescopic crane", "MovieBird", "",
         "https://moviebird.com/cranes-2/crane-mb45/", 563.0, 860.0, 150000.0,
         "45 ft reach; 50 kg nose load; can shorten to 35 ft.", verified=False),
    _jib("SUP-MB-MB35", "MovieBird MB35 telescopic crane", "MovieBird", "",
         "https://moviebird.com/cranes-2/crane-mb45/", 0.0, 720.0, 120000.0,
         "MB35 shares the MB45 dolly footprint. Manufacturer page names the model only.", verified=False),
    _jib("SUP-MB-MB52", "MovieBird MB52 telescopic crane", "MovieBird", "",
         "https://moviebird.com/wp-content/uploads/2019/01/moviebird_mb45_instruction-manual_us.pdf", 0.0, 940.0, 170000.0,
         "MB-52 named in the MovieBird instruction manual. No order code published there.", verified=False),

    # ServiceVision Scorpio.
    _jib("SUP-SV-S23", "ServiceVision Scorpio 23 telescopic crane", "ServiceVision", "",
         "https://www.servicevision.es/en/sales/cranes-and-heads/", 0.0, 740.0, 130000.0,
         "Scorpio 23 ft telescopic crane.", verified=False),
    _jib("SUP-SV-S45", "ServiceVision Scorpio 45 telescopic crane", "ServiceVision", "",
         "https://www.servicevision.es/en/product-category/grips-en/telescopic-cranes/scorpio-45-en/", 0.0, 920.0, 175000.0,
         "Scorpio 45 ft telescopic crane.", verified=False),
    _jib("SUP-SV-S55", "ServiceVision Scorpio 55 telescopic crane", "ServiceVision", "",
         "https://www.servicevision.es/en/product/grips-en/telescopic-cranes/scorpio-55/", 1516.0, 1040.0, 195000.0,
         "Scorpio 55; 16.75 m maximum length; 40 kg payload at 55 ft.", verified=False),

    # Grip Factory Munich.
    _jib("SUP-GFM-GFJIB", "Grip Factory Munich GF-Jib", "Grip Factory Munich", "",
         "https://www.gripfactory.com", 42.0, 160.0, 14000.0,
         "GF-Jib telescopic jib arm, about 60 kg retracted payload.", verified=False),
    _jib("SUP-GFM-GF8", "Grip Factory Munich GF-8 crane", "Grip Factory Munich", "",
         "https://www.gripfactory.com/products/cranes/gf-8", 0.0, 420.0, 48000.0,
         "GF-8 modular crane; remote height 9.3 m; 50 kg remote payload.", verified=False),
    _jib("SUP-GFM-GF16", "Grip Factory Munich GF-16 crane", "Grip Factory Munich", "",
         "https://www.gripfactory.com/products/cranes/gf-16", 0.0, 680.0, 86000.0,
         "GF-16 modular crane; remote height 15.3 m; 85 kg payload.", verified=False),

    # Egripment. Model codes are printed in the manufacturer crane pages and brochure.
    _jib("SUP-EGR-TDT60", "Egripment TDT 6.0 remote crane", "Egripment", "TDT 6.0",
         "https://egripment.com/products/cranes/tdt/", 0.0, 380.0, 32000.0,
         "TDT modular remote crane built from 1.5 m arm sections."),
    _jib("SUP-EGR-SVJ04", "Egripment Super Javelin MK II SVJ04", "Egripment", "SVJ04",
         "https://egripment.com/products/cranes/super-javelin-mk-ii/", 0.0, 520.0, 54000.0,
         "Super Javelin MK II configuration SVJ04."),
    _jib("SUP-EGR-SK03", "Egripment SkyKing SK03", "Egripment", "SK03",
         "https://egripment.com/products/classics/skyking/", 0.0, 560.0, 62000.0,
         "SkyKing modular crane configuration SK03."),

    # Extra heads for brands already in the catalogue.
    _u(_p("SUP-RB-ATLAS50", "Ronford-Baker Atlas 50 fluid head", "Ronford-Baker", "SUP-HEAD-HEAVY", "",
          "https://www.ronfordbaker.co.uk/products/fluid-heads/atlas-50/", "Camera Support", "150 mm / Mitchell", 11.0, 0.0, 140.0, 14500.0,
          "Atlas 50 fluid head, plus and minus 90 degree tilt. Manufacturer page did not publish an order code."),
       "https://www.ronfordbaker.co.uk/products/fluid-heads/atlas-50/"),
    _u(_p("SUP-RB-ATLAS7", "Ronford-Baker Atlas 7 fluid head", "Ronford-Baker", "SUP-HEAD-MID", "",
          "https://www.ronfordbaker.co.uk/products/fluid-heads/", "Camera Support", "100 mm / 150 mm", 6.5, 0.0, 95.0, 8200.0,
          "Atlas 7 fluid head named on the Ronford-Baker fluid-head index."),
       "https://www.ronfordbaker.co.uk/products/fluid-heads/"),
    _u(_p("SUP-CAR-MAXIMA5", "Cartoni Maxima 5.0 fluid head", "Cartoni", "SUP-HEAD-HEAVY", "",
          "https://www.cartoni.com", "Camera Support", "Mitchell / 150 mm", 9.0, 0.0, 110.0, 9800.0,
          "Cartoni Maxima-range head. The public site did not publish a confirmed order code in this pass."),
       "https://www.cartoni.com"),
)
