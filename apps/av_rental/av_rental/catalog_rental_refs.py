"""Rental-house catalogue references for hire SKUs and kits.

Each URL is a public rental-house listing or catalogue page that stocks the
item or kit. Manufacturer part numbers stay on the product row; these URLs
record where a working rental house lists the gear.
"""

from __future__ import annotations

VMI_CAMERAS = "https://vmi.tv/product-category/camera-hire/"
VMI_LENSES = "https://vmi.tv/product-category/lenses-hire/"
VMI_AVENGER = "https://vmi.tv/manufacturer/avenger/"
SUNBELT_CAMERAS = "https://filmandtv.sunbeltrentals.co.uk/category/equipment/cameras/0ZGSj0000000Xf7OAE"
PANALUX_FORM = "https://www.panavision.com/docs/default-source/forms/panalux-quote-request-form.xlsx"
PANAVISION_OPTICS = "https://en-gb.panavision.com/camera-and-optics/optics"
BROWNIAN_LENSES = "https://www.brownianmotion.co.uk/products/category/lenses"
BROWNIAN_ANGENIEUX = "https://www.brownianmotion.co.uk/products/category/lenses?brand=angenieux"
LENSRENTALS_CP3 = "https://www.lensrentals.com/rent/zeiss-compact-prime-cp.3-cine-6-lens-set-pl"
SHOOTBLUE_SKY = "https://shootblue.tv/product-tag/skypanel/"
CINE_ELECTRIC = "https://cine-electric.ie/film-tv-lighting/"
HIREACAMERA = "https://www.hireacamera.com/cameras/"
CVP_CAMERAS = "https://cvp.com/catalogue/category/cine+cameras"
ARRI_RENTAL_CAMERAS = "https://www.arrirental.com/en/cameras"
ARRI_RENTAL_LENSES = "https://www.arrirental.com/en/lenses"
ARRI_RENTAL_LIGHTING = "https://www.arrirental.com/en/lighting"
CINELEASE_LIGHTING = "https://cinelease.com/services/lighting-grip/"
STAGE_ELECTRICS = "https://www.stage-electrics.co.uk/solutions/lighting/"
LITES = "https://www.lites.be/"

# product_code -> rental-house listing URL
RENTAL_REFERENCE_URLS: dict[str, str] = {
    "CAM-ARRI-ALEXA35": VMI_CAMERAS,
    "CAM-ARRI-MINILF": VMI_CAMERAS,
    "CAM-SONY-VENICE2-8K": VMI_CAMERAS,
    "CAM-SONY-BURANO": VMI_CAMERAS,
    "CAM-SONY-FX9": VMI_CAMERAS,
    "CAM-SONY-FX6": SUNBELT_CAMERAS,
    "CAM-SONY-FX3": SUNBELT_CAMERAS,
    "CAM-ARRI-AMIRA": VMI_CAMERAS,
    "CAM-RED-KOMODOX": VMI_CAMERAS,
    "CAM-RED-VRAPTOR-X": VMI_CAMERAS,
    "CAM-DJI-RONIN4D8K": VMI_CAMERAS,
    "LNS-ARRI-SIGP-SET6": VMI_LENSES,
    "LNS-COOKE-S4I-SET6": VMI_LENSES,
    "LNS-COOKE-ANA-SET5": VMI_LENSES,
    "LNS-ZEISS-SUPREME-SET6": VMI_LENSES,
    "LNS-ZEISS-RADIANCE-SET6": VMI_LENSES,
    "LNS-LEITZ-SLUX-SET6": VMI_LENSES,
    "LNS-ANG-OPTU12X": VMI_LENSES,
    "LNS-ANG-EZ1-3090": BROWNIAN_ANGENIEUX,
    "LNS-ZEISS-CP3-SET5": LENSRENTALS_CP3,
    "LT-ARRI-S60C": SHOOTBLUE_SKY,
    "LT-ARRI-S30C": SHOOTBLUE_SKY,
    "LT-ARRI-S120C": SHOOTBLUE_SKY,
    "LT-ARRI-ORBITER": PANALUX_FORM,
    "LT-ARRI-M18": PANALUX_FORM,
    "LT-AST-TITAN-FP1": CINE_ELECTRIC,
    "LT-AST-HELIOS-FP2": PANALUX_FORM,
    "LT-AST-HYDRA4": PANALUX_FORM,
    "LT-KINO-CELEB450Q": CINE_ELECTRIC,
    "LT-DDO-DLED7KIT": CINE_ELECTRIC,
    "GR-AVG-A2030D": VMI_AVENGER,
    "GR-AVG-A1035CS": VMI_AVENGER,
    "LC-DOP-SBS60": PANALUX_FORM,
    "LC-DOP-SGS60": PANALUX_FORM,
}


def rental_reference_for(product_code: str) -> str:
    return RENTAL_REFERENCE_URLS.get((product_code or "").strip().upper(), "")
