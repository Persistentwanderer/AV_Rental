"""Legacy and still-hired lighting fixtures, lamps, and kit components.

Pure Python, zero Frappe imports. Manufacturer part numbers are included only
when a manufacturer page, manual, spare-parts sheet, or the manufacturer's
published price list confirms them.
"""

from __future__ import annotations

from av_rental.catalog_products_expand import _u, _v
from av_rental.catalog_products_extra import _p

KINO_DIVA = "https://kinoflo.com/wp-content/uploads/2022/07/DIV-401-120.pdf"
KINO_4BANK = "https://kinoflo.com/wp-content/uploads/2022/07/3100071-4Bank-Double-Single-Rev-A-01-08-2014.pdf"
KINO_BARFLY = "https://kinoflo.com/wp-content/uploads/2022/07/BAR-200D-230U.pdf"
KINO_IMAGE = "https://kinoflo.com/wp-content/uploads/2022/07/3100035-DMX-Image-85-45-Series-Rev-10-05-2005-Web-Quality.pdf"
KINO_SELECT = "https://kinoflo.com/wp-content/uploads/2022/07/CFX-SL30-1.pdf"
KINO_CELEB = "https://kinoflo.com/wp-content/uploads/2022/07/CEL_250YU-2.pdf"
ARRI_CAT = "https://www.arri.com/resource/blob/389042/3118cf5bae1816dca592dfe62ef93878/arri-lighting-americas-product-catalog-data.pdf"
ARRI_COMPACT = "https://www.arri.com/resource/blob/31426/aee216b285809cc79d32e5b3ce4f548f/arri-compact-575-1200-2500-4000-manual-l02388-de-en-nov2013-data.pdf"
MOLE_BJ = "https://www.mole.com/4131-baby-junior-solarspot"
MOLE_BS = "https://www.mole.com/4191-baby-senior-solarspot"
MOLE_BT = "https://www.mole.com/4181-baby-tener-solarspot"
LOWEL = "https://lowel.com.cn/download/LOWEL%202012.pdf"
DESISTI_1K = "https://www.desisti.it/wp-content/uploads/2017/10/ds_Leonardo_1kw.pdf"
DESISTI_2K = "https://www.desisti.it/leonardo-2kw/"
DESISTI_5K = "https://www.desisti.it/leonardo-5kw/"
STRAND = "https://lightspares.com/pub/media/pdf/[2.Tech%20Data]%20Cantata%20Range.pdf"
DEDO = "https://dedo.lighting/dlh4-classic/"
DEDO_PRICE = "https://www.dedoweigertfilm.de/dwf-en/products/Price-Lists/dedolight-pl.php"
ETC = "https://www.etcconnect.com/workarea/downloadasset.aspx?id=10737459854"


def _lamp(code, name, brand, mpn, url, watts, specs):
    return _v(_p(code, name, brand, "LT-LAMP-HALOGEN", mpn, url, "Lighting", "Lamp", 0.2, watts, 8.0, 40.0, specs), url)


LEGACY_GEAR_PRODUCTS = (
    # Kino Flo fluorescent and later LED fixtures still on rental shelves
    _v(_p("LT-KINO-DIVA401", "Kino Flo Diva-Lite 401", "Kino Flo", "LT-PANEL-2X1", "DIV-401-230",
          KINO_DIVA, "Lighting", "Kino Mount / 16mm", 5.9, 220.0, 45.0, 1800.0,
          "Legacy 4-lamp Diva-Lite. Uses 55W KF32/KF55 compact lamps. 230VAC hire version."),
       KINO_DIVA),
    _v(_p("LT-KINO-DIVA400", "Kino Flo Diva-Lite 400 Universal", "Kino Flo", "LT-PANEL-2X1", "DIV-400-230U",
          "https://kinoflo.com/wp-content/uploads/2022/07/DIV-400-230.pdf", "Lighting", "Kino Mount / 16mm", 5.9, 220.0, 42.0, 1600.0,
          "Earlier Diva-Lite 400 universal. Same KF32/KF55 compact lamps as the 401."),
       "https://kinoflo.com/wp-content/uploads/2022/07/DIV-400-230.pdf"),
    _v(_p("LT-KINO-CFX4804", "Kino Flo 4ft 4Bank Fixture", "Kino Flo", "LT-PANEL-4X1", "CFX-4804",
          KINO_4BANK, "Lighting", "Kino 41 mount", 6.5, 300.0, 38.0, 900.0,
          "4ft 4Bank fixture shell. Ballast, harness, and lamps are separate hire lines."),
       KINO_4BANK),
    _v(_p("LT-KINO-CFX4802", "Kino Flo 4ft Double Fixture", "Kino Flo", "LT-PANEL-2X1", "CFX-4802",
          KINO_4BANK, "Lighting", "Kino 41 mount", 4.0, 150.0, 28.0, 650.0,
          "4ft Double fixture. Uses HAR-4802 harness and 4ft True Match lamps."),
       KINO_4BANK),
    _v(_p("LT-KINO-CFX2404", "Kino Flo 2ft 4Bank Fixture", "Kino Flo", "LT-PANEL-2X1", "CFX-2404",
          KINO_4BANK, "Lighting", "Kino 41 mount", 4.2, 160.0, 32.0, 750.0,
          "2ft 4Bank fixture. Uses HAR-2404 harness and 2ft True Match lamps."),
       KINO_4BANK),
    _v(_p("LT-KINO-BAL427", "Kino Flo 4Bank Ballast BAL-427 230U", "Kino Flo", "LT-PANEL-4X1", "BAL-427-230U",
          "https://kinoflo.com/wp-content/uploads/2022/07/BAL-427-230U.pdf", "Lighting", "Floor / MTP-BAL", 2.2, 300.0, 22.0, 780.0,
          "Universal 4Bank ballast for 4ft and 2ft fixtures."),
       "https://kinoflo.com/wp-content/uploads/2022/07/BAL-427-230U.pdf"),
    _v(_p("LT-KINO-BAL455", "Kino Flo Select/DMX 4Bank Ballast BAL-455", "Kino Flo", "LT-PANEL-4X1", "BAL-455-230",
          "https://kinoflo.com/wp-content/uploads/2022/07/BAL-455-230.pdf", "Lighting", "Floor", 3.1, 300.0, 28.0, 980.0,
          "Select/DMX 4Bank ballast, 230VAC."),
       "https://kinoflo.com/wp-content/uploads/2022/07/BAL-455-230.pdf"),
    _v(_p("LT-KINO-BAR200", "Kino Flo BarFly 200D", "Kino Flo", "LT-PANEL-1X1", "BAR-200D-230U",
          KINO_BARFLY, "Lighting", "Kino Mount", 2.4, 110.0, 28.0, 720.0,
          "BarFly 200D. Spare sheet lists 55Q-K32 and 55Q-K55 quad lamps."),
       KINO_BARFLY),
    _v(_p("LT-KINO-IMG85", "Kino Flo Image 85 DMX", "Kino Flo", "LT-PANEL-4X1", "IMG-85X-230",
          KINO_IMAGE, "Lighting", "Yoke / MTP-I80", 18.0, 600.0, 55.0, 2200.0,
          "Image 85 yoke-mount DMX fixture. Uses 4ft 800mA True Match lamps."),
       KINO_IMAGE),
    _u(_p("LT-KINO-IMG87", "Kino Flo Image 87", "Kino Flo", "LT-PANEL-4X1", "",
          KINO_IMAGE, "Lighting", "Yoke", 18.0, 600.0, 55.0, 2200.0,
          "Image 87 is named on the Kino Flo lamp page as a 4ft 800mA fixture. Fixture order code not confirmed."),
       "https://shop.kinoflo.com/4bank/r-488-k55-s"),
    _v(_p("LT-KINO-SEL30", "Kino Flo Select LED 30", "Kino Flo", "LT-PANEL-2X1", "CFX-SL30",
          KINO_SELECT, "Lighting", "Kino Mount", 5.5, 150.0, 48.0, 2400.0,
          "Select LED 30 complete fixture. LED panel, not KF55 tubes."),
       KINO_SELECT),
    _v(_p("LT-KINO-CEL250", "Kino Flo Celeb 250 DMX Yoke", "Kino Flo", "LT-PANEL-2X1", "CEL-250YU",
          KINO_CELEB, "Lighting", "Yoke", 8.0, 150.0, 55.0, 2800.0,
          "Celeb 250 yoke mount. Discontinued March 2023; still hired from existing stock."),
       KINO_CELEB),
    _u(_p("LT-KINO-4BANK-SYS", "Kino Flo 4ft 4Bank System", "Kino Flo", "LT-PANEL-4X1", "",
          KINO_4BANK, "Lighting", "Kino 41 mount", 12.0, 300.0, 65.0, 1900.0,
          "Kino Flo system: fixture, ballast, extension, and lamps. System order code not published as one number."),
       KINO_4BANK),
    _lamp("LT-KINO-KF55C", "Kino Flo 55W KF55 Compact Lamp", "Kino Flo", "55C-K55", KINO_DIVA, 55.0,
          "55W Kino KF55 Compact, 2G11. Diva-Lite 400/401 lamp."),
    _lamp("LT-KINO-KF32C", "Kino Flo 55W KF32 Compact Lamp", "Kino Flo", "55C-K32", KINO_DIVA, 55.0,
          "55W Kino KF32 Compact, 2G11. Diva-Lite 400/401 lamp."),
    _lamp("LT-KINO-KF55-4", "Kino Flo 4ft KF55 True Match Lamp", "Kino Flo", "488-K55-S", KINO_4BANK, 75.0,
          "4ft Kino KF55 safety-coated True Match lamp for 4Bank, Double, Single, and Image."),
    _lamp("LT-KINO-KF32-4", "Kino Flo 4ft KF32 True Match Lamp", "Kino Flo", "488-K32-S", KINO_4BANK, 75.0,
          "4ft Kino KF32 safety-coated True Match lamp."),
    _lamp("LT-KINO-KF55-2", "Kino Flo 2ft KF55 True Match Lamp", "Kino Flo", "242-K55-S", KINO_4BANK, 40.0,
          "2ft Kino KF55 safety-coated True Match lamp."),
    _lamp("LT-KINO-KF55Q", "Kino Flo 55W KF55 Quad Lamp", "Kino Flo", "55Q-K55", KINO_BARFLY, 55.0,
          "55W Kino KF55 Quad lamp for BarFly 200."),

    # ARRI tungsten and open-face
    _v(_p("LT-ARRI-150", "ARRI 150 Fresnel", "ARRI", "LT-TUNGSTEN-FRESNEL", "L1.79360.E",
          ARRI_CAT, "Lighting", "16mm socket", 1.6, 150.0, 12.0, 420.0,
          "ARRI 150 with line dimmer, 220V. Legacy Junior fresnel."), ARRI_CAT),
    _v(_p("LT-ARRI-300P", "ARRI 300 Plus Fresnel", "ARRI", "LT-TUNGSTEN-FRESNEL", "L1.79200.A",
          "https://www.arri.com/en/lighting/daylight-tungsten/tungsten/arri-junior/arri-300-plus",
          "Lighting", "16mm socket", 2.0, 300.0, 16.0, 680.0,
          "ARRI 300 Plus MAN. Lamps CP81 FSL 230V / FKW 120V."), ARRI_CAT),
    _v(_p("LT-ARRI-650P", "ARRI 650 Plus Fresnel", "ARRI", "LT-TUNGSTEN-FRESNEL", "L1.79400.A",
          "https://www.arri.com/en/lighting/daylight-tungsten/tungsten/arri-junior/arri-650-plus",
          "Lighting", "16mm socket", 3.0, 650.0, 18.0, 820.0,
          "ARRI 650 Plus MAN. Lamps CP89 FRL 230V / FRK 120V."), ARRI_CAT),
    _v(_p("LT-ARRI-T1", "ARRI True Blue T1 Fresnel", "ARRI", "LT-TUNGSTEN-FRESNEL", "L1.39610.A",
          ARRI_CAT, "Lighting", "28mm spigot", 6.5, 1000.0, 28.0, 1600.0,
          "True Blue T1 MAN. 1000W EGT lamp."), ARRI_CAT),
    _v(_p("LT-ARRI-T2", "ARRI True Blue T2 Fresnel", "ARRI", "LT-TUNGSTEN-FRESNEL", "L1.41250.A",
          "https://www.arri.com/en/lighting/daylight-tungsten/tungsten/true-blue-t/t2",
          "Lighting", "28mm spigot", 8.5, 2000.0, 36.0, 2100.0,
          "True Blue T2 MAN. 2000W CYX lamp at 120V; FKK at 230V."), ARRI_CAT),
    _v(_p("LT-ARRI-T5", "ARRI True Blue T5 Fresnel", "ARRI", "LT-TUNGSTEN-FRESNEL", "L1.40000.A",
          ARRI_CAT, "Lighting", "28mm spigot", 14.0, 5000.0, 55.0, 3200.0,
          "True Blue T5 MAN. 5000W DPY lamp."), ARRI_CAT),
    _v(_p("LT-ARRI-T12", "ARRI Studio T12 Fresnel", "ARRI", "LT-TUNGSTEN-FRESNEL", "L1.82120.A",
          ARRI_CAT, "Lighting", "28mm spigot", 22.0, 12000.0, 85.0, 5400.0,
          "Studio T12 MAN. 10000W DTY or 12000W KP-120 lamp."), ARRI_CAT),
    _v(_p("LT-ARRI-T24", "ARRI Studio T24 Fresnel", "ARRI", "LT-TUNGSTEN-FRESNEL", "L1.82270.G",
          ARRI_CAT, "Lighting", "28mm spigot", 38.0, 24000.0, 140.0, 8900.0,
          "Studio T24 MAN. 20000W BCM or 24000W KP-240 lamp."), ARRI_CAT),
    _v(_p("LT-ARRI-AL750", "ARRI ARRILITE 750 Plus Open Face", "ARRI", "LT-TUNGSTEN-FRESNEL", "L1.36700.A",
          ARRI_CAT, "Lighting", "16mm socket", 2.4, 750.0, 16.0, 620.0,
          "ARRILITE 750 Plus open-face. 750W or 575W HPL lamp."), ARRI_CAT),
    _v(_p("LT-ARRI-AL2000", "ARRI ARRILITE 2000 Plus Open Face", "ARRI", "LT-TUNGSTEN-FRESNEL", "L1.36500.A",
          ARRI_CAT, "Lighting", "28mm spigot", 4.5, 2000.0, 24.0, 980.0,
          "ARRILITE 2000 Plus open-face. 2000W FEY lamp."), ARRI_CAT),

    # Legacy Compact HMI. Exact head order codes are published only as a family pattern.
    _u(_p("LT-ARRI-C575", "ARRI Compact 575 HMI", "ARRI", "LT-FRESNEL-HMI", "",
          ARRI_COMPACT, "Lighting", "28mm spigot", 7.5, 575.0, 45.0, 2800.0,
          "Compact 575 daylight head. Manual identifies the family as L1.7377x.x; exact suffix not confirmed."),
       ARRI_COMPACT),
    _u(_p("LT-ARRI-C1200", "ARRI Compact 1200 HMI", "ARRI", "LT-FRESNEL-HMI", "",
          ARRI_COMPACT, "Lighting", "28mm spigot", 9.0, 1200.0, 55.0, 3400.0,
          "Compact 1200 daylight head. Manual identifies the family as L1.737xx.x; exact suffix not confirmed."),
       ARRI_COMPACT),
    _u(_p("LT-ARRI-C2500", "ARRI Compact 2500 HMI", "ARRI", "LT-FRESNEL-HMI", "",
          ARRI_COMPACT, "Lighting", "28mm spigot", 14.8, 2500.0, 75.0, 4800.0,
          "Compact 2500 daylight head. Manual identifies the family as L1.736xx.x; exact suffix not confirmed."),
       ARRI_COMPACT),
    _u(_p("LT-ARRI-C4000", "ARRI Compact 4000 HMI", "ARRI", "LT-FRESNEL-HMI", "",
          ARRI_COMPACT, "Lighting", "28mm spigot", 21.6, 4000.0, 95.0, 6200.0,
          "Compact 4000 daylight head. Manual identifies the family as L1.740xx.x; exact suffix not confirmed."),
       ARRI_COMPACT),

    # Mole-Richardson
    _v(_p("LT-MOLE-4131", "Mole-Richardson Baby Junior Solarspot 2K", "Mole-Richardson", "LT-TUNGSTEN-FRESNEL", "4131",
          MOLE_BJ, "Lighting", "28mm junior pin", 7.5, 2000.0, 32.0, 1450.0,
          "Type 4131 Baby Junior, 6in Fresnel, medium bipost."), MOLE_BJ),
    _v(_p("LT-MOLE-4191", "Mole-Richardson Baby Senior Solarspot 5K", "Mole-Richardson", "LT-TUNGSTEN-FRESNEL", "4191",
          MOLE_BS, "Lighting", "28mm junior pin", 15.3, 5000.0, 48.0, 2400.0,
          "Type 4191 Baby Senior, 9-7/8in Fresnel, G38 mogul bipost."), MOLE_BS),
    _v(_p("LT-MOLE-4181", "Mole-Richardson Baby Tener Solarspot 10K", "Mole-Richardson", "LT-TUNGSTEN-FRESNEL", "4181",
          MOLE_BT, "Lighting", "28mm junior pin", 23.8, 10000.0, 75.0, 4200.0,
          "Type 4181 Baby Tener, 14in Fresnel, G38 mogul bipost."), MOLE_BT),

    # Lowel
    _v(_p("LT-LOW-TOTA", "Lowel Tota-light", "Lowel", "LT-TUNGSTEN-FRESNEL", "T1-10",
          LOWEL, "Lighting", "Tota clamp", 0.6, 750.0, 12.0, 280.0,
          "Tota-light T1-10. Broad open-face tungsten."), LOWEL),
    _v(_p("LT-LOW-OMNI", "Lowel Omni-light", "Lowel", "LT-TUNGSTEN-FRESNEL", "O1-10",
          LOWEL, "Lighting", "Omni mount", 1.1, 500.0, 14.0, 340.0,
          "Omni-light O1-10. Focusable open-face tungsten."), LOWEL),
    _v(_p("LT-LOW-RIFA88", "Lowel Rifa-lite 88", "Lowel", "LC-MOD-SOFTBOX", "LC-88",
          LOWEL, "Lighting", "Stand mount", 2.4, 1000.0, 22.0, 520.0,
          "Rifa-lite 88 soft light. Parts book lists LC-88."), LOWEL),

    # De Sisti
    _v(_p("LT-DES-LEO1K", "De Sisti Leonardo 1kW Fresnel", "De Sisti", "LT-TUNGSTEN-FRESNEL", "310.110",
          DESISTI_1K, "Lighting", "28mm spigot", 8.0, 1000.0, 28.0, 1600.0,
          "Leonardo 1kW manual, G22. Model 310.110."), DESISTI_1K),
    _u(_p("LT-DES-LEO2K", "De Sisti Leonardo 2kW Fresnel", "De Sisti", "LT-TUNGSTEN-FRESNEL", "",
          DESISTI_2K, "Lighting", "28mm spigot", 12.0, 2000.0, 38.0, 2200.0,
          "Leonardo 2kW manual. Fixture order number not printed on the product page."), DESISTI_2K),
    _u(_p("LT-DES-LEO5K", "De Sisti Leonardo 5kW Fresnel", "De Sisti", "LT-TUNGSTEN-FRESNEL", "",
          DESISTI_5K, "Lighting", "28mm spigot", 16.0, 5000.0, 55.0, 3400.0,
          "Leonardo 5kW manual. Fixture order number not printed on the product page."), DESISTI_5K),

    # Strand Cantata
    _v(_p("LT-STR-CANF", "Strand Cantata F Fresnel", "Strand", "LT-TUNGSTEN-FRESNEL", "12033",
          STRAND, "Lighting", "28mm spigot", 5.8, 1200.0, 22.0, 980.0,
          "Cantata F, 230V, T29 lamp, Schuko. Strand catalogue number 12033."), STRAND),
    _v(_p("LT-STR-CAN1832", "Strand Cantata 18/32 Profile", "Strand", "LT-ELLIPSOIDAL", "12064",
          STRAND, "Lighting", "28mm spigot", 7.7, 1200.0, 24.0, 1100.0,
          "Cantata 18/32 profile, 240V, T29 lamp. Strand catalogue number 12064."), STRAND),
    _lamp("LT-STR-T29", "Strand T29 1200W Lamp 230V", "Strand", "41293", STRAND, 1200.0,
          "Strand T29 1200W 230V GX9.5 lamp for Cantata."),

    # Dedolight classic
    _v(_p("LT-DDO-DLH4", "Dedolight DLH4 Focusing Head", "Dedolight", "LT-TUNGSTEN-FRESNEL", "DLH4",
          DEDO, "Lighting", "16mm socket", 0.56, 150.0, 18.0, 620.0,
          "Classic DLH4 head. 12V 100W or 24V 150W lamp, external supply."), DEDO),
    _lamp("LT-DDO-DL150NB", "Dedolight DL150-NB 150W Lamp", "Dedolight", "DL150-NB", DEDO_PRICE, 150.0,
          "150W 24V G6.35 non-blackened lamp for DLH4."),
    _v(_p("LT-DDO-DT24", "Dedolight DT24-1 Power Supply", "Dedolight", "LT-TUNGSTEN-FRESNEL", "DT24-1",
          DEDO, "Lighting", "Floor", 1.4, 150.0, 16.0, 480.0,
          "DT24-1 24V supply for DLH4."), DEDO),
    _u(_p("LT-DDO-DLH4KIT", "Dedolight DLH4 24V Kit", "Dedolight", "LT-TUNGSTEN-FRESNEL", "",
          DEDO_PRICE, "Lighting", "16mm socket", 3.2, 150.0, 36.0, 1100.0,
          "SETDLH4-24-G is the UK kit code on the Dedo Weigert price list. Hired here as the DLH4 kit."),
       DEDO_PRICE),

    # ETC tungsten Source Four. Body order code varies by barrel; spare parts are from the assembly guide.
    _u(_p("LT-ETC-S4-26", "ETC Source Four 26 Degree Tungsten", "ETC", "LT-ELLIPSOIDAL", "",
          ETC, "Lighting", "C-clamp", 7.5, 750.0, 18.0, 720.0,
          "Source Four ellipsoidal with 26 degree lens tube. Fixture order code not confirmed in this pass."),
       ETC),
)
