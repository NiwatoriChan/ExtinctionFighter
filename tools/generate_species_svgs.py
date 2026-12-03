#!/usr/bin/env python3
"""
tools/generate_species_svgs.py
Generates paleontological anatomical SVG blueprints (side & dorsal silhouettes),
high-detail vector skin/scale/feather/chitin SVG textures, vector bump SVGs,
and crisp roster SVG emblems for all 13 remaining Extinction Kombat 3D fighters,
then rasterizes the texture SVGs into 1024x1024 PBR PNG maps for Blender & GLB.
"""

import math
import os
import random
import subprocess
import sys
try:
    import resvg_py
except ImportError:
    resvg_py = None
from PIL import Image
import io

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SVG_SPECIES_DIR = os.path.join(ROOT, "assets", "svg", "species")
SVG_TEX_DIR = os.path.join(ROOT, "assets", "svg", "textures")
SVG_EMBLEM_DIR = os.path.join(ROOT, "assets", "svg", "emblems")
TEX_PNG_DIR = os.path.join(ROOT, "assets", "textures", "fighters")

for d in (SVG_SPECIES_DIR, SVG_TEX_DIR, SVG_EMBLEM_DIR, TEX_PNG_DIR):
    os.makedirs(d, exist_ok=True)


# Species metadata aligned with js/fighters/*.js
SPECIES_SPECS = {
    "ankylo": {
        "sci": "Ankylosaurus magniventris",
        "primary": "#5a6352",
        "secondary": "#3f463a",
        "dark": "#262b23",
        "belly": "#9a9685",
        "accent": "#7a6f59",
        "pattern": "osteoderm_scutes",
        "side_body": "M 160,340 C 190,220 330,175 500,178 C 660,180 760,225 795,295 C 805,345 770,385 690,395 L 280,398 C 200,395 155,375 160,340 Z",
        "side_head": "M 785,295 C 815,260 885,255 935,290 C 958,310 955,345 925,358 L 800,362 Z",
        "side_tail": "M 168,332 L 70,326 L 35,305 C 18,300 12,332 28,354 C 46,368 72,356 85,346 L 175,355 Z",
        "top_body": "M 170,500 C 210,360 360,315 515,318 C 675,322 765,375 795,500 C 765,625 675,678 515,682 C 360,685 210,640 170,500 Z",
        "extras": [
            "M 795,270 L 760,225 L 818,255 Z",
            "M 792,352 L 758,388 L 815,365 Z",
            "M 230,220 L 210,185 L 255,212 Z",
            "M 340,188 L 325,152 L 368,182 Z",
            "M 465,178 L 455,140 L 495,176 Z",
            "M 595,184 L 590,146 L 625,188 Z",
            "M 705,210 L 705,174 L 734,218 Z",
        ],
    },
    "stegosaurus": {
        "sci": "Stegosaurus stenops",
        "primary": "#6b6a46",
        "secondary": "#4b4a31",
        "dark": "#2d2c1e",
        "belly": "#a9a286",
        "accent": "#8c4a2e",
        "pattern": "tubercles_stripes",
        "side_body": "M 270,340 C 310,190 470,135 615,175 C 725,205 780,275 825,295 C 855,310 855,355 815,375 C 715,405 445,420 295,380 Z",
        "side_head": "M 820,295 C 865,280 925,295 955,320 C 962,334 948,348 915,350 L 825,342 Z",
        "side_tail": "M 275,335 C 205,325 135,295 62,285 L 55,315 C 128,332 200,362 285,375 Z",
        "top_body": "M 265,500 C 325,385 480,355 625,385 C 735,412 795,455 820,500 C 795,545 735,588 625,615 C 480,645 325,615 265,500 Z",
        "extras": [
            # Alternating diamond dermal plates
            "M 340,245 L 325,145 L 385,120 L 415,215 Z",
            "M 425,205 L 415,75 L 488,52 L 512,185 Z",
            "M 520,185 L 522,50 L 598,42 L 608,185 Z",
            "M 615,192 L 635,78 L 702,88 L 692,215 Z",
            "M 702,225 L 732,145 L 778,162 L 758,248 Z",
            # Thagomizer spikes
            "M 85,290 L 22,225 L 112,285 Z",
            "M 118,302 L 62,235 L 146,298 Z",
        ],
    },
    "spinosaurus": {
        "sci": "Spinosaurus aegyptiacus",
        "primary": "#4f5d5e",
        "secondary": "#374244",
        "dark": "#232a2c",
        "belly": "#9c9b8d",
        "accent": "#8c563a",
        "pattern": "aquatic_stripes",
        "side_body": "M 290,340 C 365,245 545,235 685,275 C 745,295 795,285 835,275 L 820,365 C 725,405 465,415 305,375 Z",
        "side_head": "M 815,272 C 865,255 935,262 978,282 C 988,295 982,314 955,318 L 835,326 Z",
        "side_tail": "M 295,335 C 215,310 135,265 45,270 C 20,295 25,355 55,380 C 140,390 220,378 302,372 Z",
        "top_body": "M 295,500 C 375,405 545,390 695,425 C 770,445 815,475 835,500 C 815,525 770,555 695,575 C 545,610 375,595 295,500 Z",
        "extras": [
            # Giant rounded-top dorsal sail
            "M 345,285 C 365,120 445,75 545,78 C 635,82 690,145 710,278 Z",
            # Nasal crest
            "M 865,264 L 885,238 L 912,262 Z",
        ],
    },
    "therizino": {
        "sci": "Therizinosaurus cheloniformis",
        "primary": "#4d4238",
        "secondary": "#332b24",
        "dark": "#1f1a16",
        "belly": "#8b7b67",
        "accent": "#b8aa8c",
        "pattern": "plumage_barbs",
        "side_body": "M 280,390 C 295,255 415,195 545,205 C 635,215 685,295 675,395 C 625,455 375,465 280,390 Z",
        "side_head": "M 645,145 C 685,112 755,112 795,142 C 805,158 790,175 752,178 L 665,175 Z",
        "side_tail": "M 285,365 L 125,385 L 95,412 L 295,418 Z",
        "top_body": "M 285,500 C 315,375 435,345 555,365 C 645,385 685,445 685,500 C 685,555 645,615 555,635 C 435,655 315,625 285,500 Z",
        "extras": [
            # Long S-neck
            "M 595,235 C 615,175 630,135 665,142 L 685,172 C 660,185 650,225 642,265 Z",
            # Giant curved scythe claws
            "M 645,335 C 735,340 825,385 885,465 C 835,435 760,392 650,368 Z",
            "M 645,355 C 725,372 805,425 855,495 C 805,458 742,412 645,382 Z",
            "M 645,372 C 712,398 778,452 820,515 C 775,478 722,428 640,396 Z",
        ],
    },
    "parasaurolophus": {
        "sci": "Parasaurolophus walkeri",
        "primary": "#436552",
        "secondary": "#2a4438",
        "dark": "#1c2d25",
        "belly": "#c2995f",
        "accent": "#c84b28",
        "pattern": "hadrosaur_bands",
        "side_body": "M 275,335 C 335,215 495,195 645,235 C 725,258 765,315 760,370 C 680,415 415,420 285,375 Z",
        "side_head": "M 755,215 C 795,188 875,202 932,236 C 946,250 936,270 898,272 L 772,265 Z",
        "side_tail": "M 280,322 L 55,312 L 42,334 L 285,376 Z",
        "top_body": "M 275,500 C 345,390 505,370 655,405 C 730,425 765,465 765,500 C 765,535 730,575 655,595 C 505,630 345,610 275,500 Z",
        "extras": [
            # Iconic sweeping hollow tubular cranial crest (ROM 768)
            "M 862,208 C 805,168 722,126 635,122 C 608,122 602,146 626,154 C 698,162 768,186 815,216 Z",
        ],
    },
    "apato": {
        "sci": "Apatosaurus ajax",
        "primary": "#615f5c",
        "secondary": "#474542",
        "dark": "#2c2b29",
        "belly": "#9e998e",
        "accent": "#756f64",
        "pattern": "sauropod_spots",
        "side_body": "M 280,335 C 330,190 485,155 615,195 C 690,220 725,285 715,365 C 635,415 395,420 295,380 Z",
        "side_head": "M 865,125 C 898,114 942,126 955,148 C 958,162 935,172 902,168 L 868,158 Z",
        "side_tail": "M 285,330 C 195,315 110,330 22,290 C 12,295 16,308 32,315 C 115,355 200,362 292,372 Z",
        "top_body": "M 280,500 C 345,360 495,335 625,375 C 695,400 725,455 725,500 C 725,545 695,600 625,625 C 495,665 345,640 280,500 Z",
        "extras": [
            # Thick muscular sauropod neck
            "M 665,235 C 735,195 805,150 875,132 L 882,165 C 815,195 755,255 705,315 Z",
        ],
    },
    "postosuchus": {
        "sci": "Postosuchus kirkpatricki",
        "primary": "#6e3c2a",
        "secondary": "#4d291d",
        "dark": "#2d1812",
        "belly": "#a68c76",
        "accent": "#8f623d",
        "pattern": "croc_osteoderms",
        "side_body": "M 275,335 C 345,250 515,245 665,272 C 735,288 765,335 745,375 C 660,405 395,405 285,372 Z",
        "side_head": "M 745,262 C 805,238 895,248 948,278 C 958,298 942,322 895,326 L 758,318 Z",
        "side_tail": "M 280,332 L 45,325 L 40,348 L 285,368 Z",
        "top_body": "M 275,500 C 350,415 515,405 665,435 C 730,452 758,478 758,500 C 758,522 730,548 665,565 C 515,595 350,585 275,500 Z",
        "extras": [
            "M 325,262 L 340,242 L 358,260 Z",
            "M 415,252 L 430,232 L 448,250 Z",
            "M 505,250 L 520,230 L 538,248 Z",
            "M 595,256 L 610,236 L 628,255 Z",
        ],
    },
    "terabird": {
        "sci": "Phorusrhacos longissimus",
        "primary": "#5c4636",
        "secondary": "#3d2e24",
        "dark": "#241b15",
        "belly": "#a49480",
        "accent": "#a88446",
        "pattern": "raptor_feathers",
        "side_body": "M 320,335 C 345,235 465,195 575,215 C 645,230 675,295 655,355 C 595,405 395,405 320,335 Z",
        "side_head": "M 645,112 C 705,86 815,92 878,128 C 895,148 888,188 865,202 C 845,172 805,168 745,170 L 655,162 Z",
        "side_tail": "M 325,315 L 175,275 L 155,312 L 315,345 Z",
        "top_body": "M 315,500 C 355,400 475,380 585,405 C 645,425 675,465 675,500 C 675,535 645,575 585,595 C 475,620 355,600 315,500 Z",
        "extras": [
            # Muscular avian neck & swept crest
            "M 595,230 C 618,175 632,128 655,115 L 685,155 C 668,185 658,225 642,268 Z",
            "M 648,108 L 588,75 L 635,126 Z",
        ],
    },
    "smilodon": {
        "sci": "Smilodon fatalis",
        "primary": "#b88448",
        "secondary": "#85582d",
        "dark": "#422b18",
        "belly": "#d8cbb4",
        "accent": "#9c6c3b",
        "pattern": "feline_rosettes",
        "side_body": "M 265,320 C 325,245 495,215 645,232 C 715,242 745,295 735,352 C 665,388 375,385 275,355 Z",
        "side_head": "M 735,218 C 778,188 848,195 888,232 C 898,255 888,288 848,292 L 745,282 Z",
        "side_tail": "M 268,318 C 215,310 185,325 162,348 L 178,364 C 205,345 232,338 272,345 Z",
        "top_body": "M 265,500 C 335,405 505,380 655,405 C 718,422 748,462 748,500 C 748,538 718,578 655,595 C 505,620 335,595 265,500 Z",
        "extras": [
            # Iconic 7-inch curved upper saber canines
            "M 848,278 C 858,325 848,378 825,412 C 818,372 824,322 828,278 Z",
            "M 862,276 C 872,322 862,372 840,404 C 834,366 840,318 844,276 Z",
        ],
    },
    "giantsloth": {
        "sci": "Megatherium americanum",
        "primary": "#735036",
        "secondary": "#523825",
        "dark": "#332216",
        "belly": "#b29f82",
        "accent": "#8f7d60",
        "pattern": "shaggy_fur",
        "side_body": "M 265,375 C 285,225 415,155 555,175 C 655,195 705,275 685,375 C 625,445 355,455 265,375 Z",
        "side_head": "M 675,185 C 718,155 795,165 835,205 C 845,228 828,255 785,258 L 685,248 Z",
        "side_tail": "M 272,355 L 118,415 L 142,445 L 302,405 Z",
        "top_body": "M 265,500 C 305,355 435,325 565,350 C 655,375 695,440 695,500 C 695,560 655,625 565,650 C 435,675 305,645 265,500 Z",
        "extras": [
            # Massive curved sickle claws
            "M 665,335 C 725,355 775,395 805,455 C 762,430 715,392 655,365 Z",
            "M 665,358 C 718,382 762,422 788,478 C 748,452 708,415 652,388 Z",
        ],
    },
    "pulmonoscorpius": {
        "sci": "Pulmonoscorpius kirktonensis",
        "primary": "#453a47",
        "secondary": "#2e2630",
        "dark": "#1b161d",
        "belly": "#75666e",
        "accent": "#7d4332",
        "pattern": "arachnid_chitin",
        "side_body": "M 325,340 C 385,285 535,282 675,295 C 745,305 785,335 765,372 C 675,395 415,395 325,340 Z",
        "side_head": "M 745,298 C 785,285 835,295 855,325 C 858,342 835,360 785,362 L 745,355 Z",
        "side_tail": "M 332,332 C 255,315 195,245 215,155 C 235,85 325,52 405,78 C 435,92 455,125 435,148 C 405,132 348,125 305,145 C 265,168 258,235 288,285 L 345,315 Z",
        "top_body": "M 320,500 C 385,395 545,385 685,412 C 755,432 795,468 795,500 C 795,532 755,568 685,588 C 545,615 385,605 320,500 Z",
        "extras": [
            # Enlarged pedipalp pincer
            "M 765,315 C 835,275 915,245 965,255 C 935,282 885,295 835,315 C 885,325 935,335 958,358 C 905,365 825,345 765,338 Z",
            # Venomous aculeus stinger tip
            "M 432,128 C 465,125 495,148 485,185 C 465,162 442,150 422,145 Z",
        ],
    },
    "anomalocaris": {
        "sci": "Anomalocaris canadensis",
        "primary": "#3e5c63",
        "secondary": "#283e45",
        "dark": "#18272c",
        "belly": "#8fa19e",
        "accent": "#9e733b",
        "pattern": "cambrian_chitin",
        "side_body": "M 215,325 C 315,278 525,275 715,295 C 775,305 815,332 795,362 C 715,388 385,392 215,348 Z",
        "side_head": "M 765,295 C 815,275 885,285 915,318 C 918,338 892,358 845,362 L 775,355 Z",
        "side_tail": "M 218,325 L 95,255 L 75,285 L 185,345 L 88,368 L 105,392 L 222,348 Z",
        "top_body": "M 215,500 C 325,330 535,315 715,385 C 795,418 845,462 845,500 C 845,538 795,582 715,615 C 535,685 325,670 215,500 Z",
        "extras": [
            # Frontal segmented raptorial appendages with spiny endites
            "M 865,335 C 915,338 955,368 965,415 C 942,402 925,382 905,372 L 885,405 L 875,368 L 855,395 Z",
            # Stalked compound eye
            "M 815,282 C 825,245 848,225 872,225 C 885,228 892,248 878,262 C 862,272 842,272 828,288 Z",
        ],
    },
    "dragon": {
        "sci": "Drak'Zul (Dracorex + Varanus + Patagium)",
        "primary": "#4a4350",
        "secondary": "#5a4b52",
        "dark": "#2b252f",
        "belly": "#8c2222",
        "accent": "#d94e14",
        "pattern": "magma_scales",
        "side_body": "M 265,335 C 335,235 495,215 645,245 C 715,262 745,315 735,368 C 655,405 385,408 275,375 Z",
        "side_head": "M 755,155 C 805,125 895,135 948,175 C 958,195 942,222 895,225 L 772,215 Z",
        "side_tail": "M 272,332 C 175,312 95,338 22,295 L 38,332 C 105,368 188,362 282,372 Z",
        "top_body": "M 265,500 C 335,395 505,375 655,405 C 720,425 748,465 748,500 C 748,535 720,575 655,595 C 505,625 335,605 265,500 Z",
        "extras": [
            # Muscular neck
            "M 665,255 C 705,215 735,175 765,158 L 785,198 C 755,225 732,265 705,305 Z",
            # Dracorex cranial horns
            "M 778,148 L 705,88 L 795,138 Z",
            "M 798,142 L 738,75 L 818,136 Z",
            # Folded bat-wing patagium silhouette
            "M 615,242 L 455,65 L 325,135 L 385,225 L 485,245 Z",
        ],
    },
    "trex": {
        "sci": "Tyrannosaurus rex",
        "primary": "#48523d",
        "secondary": "#2e3628",
        "dark": "#1c211a",
        "belly": "#9e9780",
        "accent": "#9e8c68",
        "pattern": "tyrannosaur_scales",
        "side_body": "M 260,310 C 350,210 535,190 675,235 C 745,258 780,315 765,372 C 675,418 400,425 275,375 Z",
        "side_head": "M 735,165 C 790,115 910,120 965,168 C 972,195 948,238 890,248 L 765,242 Z",
        "side_tail": "M 270,315 C 185,295 100,285 20,275 L 25,305 C 110,335 190,355 280,368 Z",
        "top_body": "M 265,500 C 355,380 545,365 690,415 C 755,440 785,470 785,500 C 785,530 755,560 690,585 C 545,635 355,620 265,500 Z",
        "extras": [
            # Brow lacrimal horns & jugal boss
            "M 790,145 L 828,118 L 855,148 Z",
            # Deep hinged mandible
            "M 768,242 L 938,248 L 912,285 L 758,282 Z",
            # Vestigial didactyl forelimb
            "M 655,355 L 692,415 L 722,428 L 705,392 Z",
        ],
    },
    "pachyrhino": {
        "sci": "Pachyrhinosaurus canadensis",
        "primary": "#734a36",
        "secondary": "#42281c",
        "dark": "#2c1911",
        "belly": "#a38e73",
        "accent": "#a89278",
        "pattern": "tubercles_stripes",
        "side_body": "M 225,335 C 270,210 445,165 625,195 C 735,215 795,270 810,340 C 795,388 710,410 565,412 L 265,395 Z",
        "side_head": "M 775,240 C 835,195 925,215 968,275 C 972,315 942,355 885,362 L 778,348 Z",
        "side_tail": "M 232,332 L 135,345 L 48,378 L 58,398 L 155,378 L 245,375 Z",
        "top_body": "M 230,500 C 285,355 455,320 635,348 C 755,368 805,435 805,500 C 805,565 755,632 635,652 C 455,680 285,645 230,500 Z",
        "extras": [
            # Tall armored parietosquamosal frill with occipital horns
            "M 785,250 C 745,135 660,92 612,125 C 635,195 685,255 752,295 Z",
            "M 642,115 L 592,68 L 668,108 Z",
            # Massive keratinous nasal boss
            "M 865,222 C 895,198 948,208 962,248 L 875,258 Z",
        ],
    },
    "quetzal": {
        "sci": "Quetzalcoatlus northropi",
        "primary": "#52555a",
        "secondary": "#383b40",
        "dark": "#242629",
        "belly": "#a89f90",
        "accent": "#8f7454",
        "pattern": "plumage_barbs",
        "side_body": "M 320,345 C 375,285 485,275 565,305 C 605,322 615,368 575,392 C 505,412 375,408 320,368 Z",
        "side_head": "M 705,135 L 985,175 L 978,195 L 705,192 Z",
        "side_tail": "M 325,348 L 255,355 L 265,372 L 332,368 Z",
        "top_body": "M 320,500 C 375,430 505,415 585,465 C 610,482 615,518 585,535 C 505,585 375,570 320,500 Z",
        "extras": [
            # Elongated rigid azhdarchid neck
            "M 565,318 L 708,142 L 732,175 L 588,358 Z",
            # Cranial sagittal crest
            "M 705,140 L 625,105 L 738,145 Z",
            # Folded wing spar & membrane silhouette
            "M 545,308 L 415,115 L 245,255 L 365,355 L 505,358 Z",
        ],
    },
}


def build_species_blueprint_svg(fid, spec):
    extras_paths = "\n    ".join(
        f'<path d="{d}" fill="{spec["accent"]}" fill-opacity="0.82" stroke="{spec["dark"]}" stroke-width="3"/>'
        for d in spec["extras"]
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 768" width="1024" height="768">
  <defs>
    <linearGradient id="bodyGrad_{fid}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{spec["dark"]}"/>
      <stop offset="45%" stop-color="{spec["primary"]}"/>
      <stop offset="100%" stop-color="{spec["belly"]}"/>
    </linearGradient>
    <linearGradient id="accentGrad_{fid}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{spec["accent"]}"/>
      <stop offset="100%" stop-color="{spec["secondary"]}"/>
    </linearGradient>
  </defs>
  <!-- Anatomical Reference Sheet: {spec["sci"]} -->
  <g id="layer-body-side">
    <path d="{spec["side_body"]}" fill="url(#bodyGrad_{fid})" stroke="{spec["dark"]}" stroke-width="4"/>
  </g>
  <g id="layer-head-profile">
    <path d="{spec["side_head"]}" fill="{spec["primary"]}" stroke="{spec["dark"]}" stroke-width="4"/>
  </g>
  <g id="layer-tail-profile">
    <path d="{spec["side_tail"]}" fill="{spec["secondary"]}" stroke="{spec["dark"]}" stroke-width="4"/>
  </g>
  <g id="layer-appendages">
    {extras_paths}
  </g>
  <g id="layer-body-top" transform="translate(0, 120) scale(1, 0.72)">
    <path d="{spec["top_body"]}" fill="{spec["primary"]}" fill-opacity="0.28" stroke="{spec["accent"]}" stroke-width="2" stroke-dasharray="8 6"/>
  </g>
</svg>
'''


def build_emblem_svg(fid, spec):
    extras_paths = "\n    ".join(
        f'<path d="{d}" fill="{spec["accent"]}"/>'
        for d in spec["extras"]
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 512" width="512" height="256">
  <defs>
    <linearGradient id="emblem_{fid}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{spec["accent"]}"/>
      <stop offset="55%" stop-color="{spec["primary"]}"/>
      <stop offset="100%" stop-color="{spec["secondary"]}"/>
    </linearGradient>
  </defs>
  <g transform="translate(0, -15)">
    <path d="{spec["side_tail"]}" fill="{spec["secondary"]}"/>
    <path d="{spec["side_body"]}" fill="url(#emblem_{fid})"/>
    <path d="{spec["side_head"]}" fill="{spec["primary"]}"/>
    {extras_paths}
  </g>
</svg>
'''


def hex_to_rgba(hex_str, alpha=1.0):
    h = hex_str.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{alpha:.3f})"


def build_skin_texture_svgs(fid, spec):
    """Generates both an Albedo vector SVG and a Bump/Height vector SVG (1024x1024)."""
    rng = random.Random(sum(ord(c) for c in fid) * 97 + 1337)
    size = 1024
    pat = spec["pattern"]

    # Smooth natural countershaded gradient across U (0/1 = dorsal ridge, 0.5 = ventral belly)
    albedo_elems = [
        f'''<defs>
  <linearGradient id="cs_{fid}" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="{spec["dark"]}"/>
    <stop offset="16%" stop-color="{spec["secondary"]}"/>
    <stop offset="34%" stop-color="{spec["primary"]}"/>
    <stop offset="46%" stop-color="{spec["belly"]}"/>
    <stop offset="54%" stop-color="{spec["belly"]}"/>
    <stop offset="66%" stop-color="{spec["primary"]}"/>
    <stop offset="84%" stop-color="{spec["secondary"]}"/>
    <stop offset="100%" stop-color="{spec["dark"]}"/>
  </linearGradient>
</defs>
<rect width="1024" height="1024" fill="url(#cs_{fid})"/>'''
    ]

    bump_elems = [
        '<rect width="1024" height="1024" fill="#7c7c7c"/>'
    ]

    if pat in ("osteoderm_scutes", "croc_osteoderms", "magma_scales"):
        cols, rows = (28, 28) if pat == "osteoderm_scutes" else (32, 32)
        cw, ch = size / cols, size / rows
        for gy in range(rows):
            for gx in range(cols):
                cx = (gx + 0.35 + rng.random() * 0.30) * cw
                cy = (gy + 0.35 + rng.random() * 0.30) * ch
                rx = cw * (0.45 + rng.random() * 0.10)
                ry = ch * (0.44 + rng.random() * 0.10)
                sides = 5 + rng.randint(0, 2)
                rot = rng.random() * math.pi * 2
                pts = []
                for s in range(sides):
                    a = rot + (s / sides) * math.pi * 2
                    rm = 0.88 + rng.random() * 0.20
                    pts.append(f"{cx + math.cos(a)*rx*rm:.1f},{cy + math.sin(a)*ry*rm:.1f}")
                poly = " ".join(pts)
                u = cx / size
                is_dorsal = u < 0.24 or u > 0.76
                if pat == "magma_scales":
                    fill_col = spec["accent"] if (is_dorsal and rng.random() > 0.68) else (spec["dark"] if rng.random() > 0.45 else spec["primary"])
                    alpha = 0.55 if is_dorsal else 0.32
                    stroke_col = spec["accent"] if (is_dorsal and rng.random() > 0.7) else spec["dark"]
                    stroke_a = 0.65
                else:
                    if is_dorsal and rng.random() > 0.65:
                        fill_col = spec["dark"]
                        alpha = 0.30
                    elif rng.random() > 0.78:
                        fill_col = spec["accent"]
                        alpha = 0.18
                    elif rng.random() > 0.45:
                        fill_col = spec["secondary"]
                        alpha = 0.24
                    else:
                        fill_col = spec["primary"]
                        alpha = 0.20
                    stroke_col = spec["dark"]
                    stroke_a = 0.42
                albedo_elems.append(
                    f'<polygon points="{poly}" fill="{hex_to_rgba(fill_col, alpha)}" stroke="{hex_to_rgba(stroke_col, stroke_a)}" stroke-width="1.8"/>'
                )
                b_lum = rng.randint(155, 224) if is_dorsal else rng.randint(112, 175)
                bump_elems.append(
                    f'<polygon points="{poly}" fill="rgb({b_lum},{b_lum},{b_lum})" stroke="#2a2a2a" stroke-width="2.2"/>'
                )

    elif pat in ("aquatic_stripes", "hadrosaur_bands", "tubercles_stripes", "tyrannosaur_scales"):
        # Organic broken camouflage mottling & natural weathered flank patches (no rigid stacked rings)
        for s in range(26):
            yc = (s + rng.random() * 0.85) * (size / 26.0)
            for side in (0, 1):
                if rng.random() < 0.22:
                    continue
                u_pos = (0.08 + rng.random() * 0.20) if side == 0 else (0.92 - rng.random() * 0.20)
                cx = size * u_pos
                rx_band = 55 + rng.random() * 110
                ry_band = 14 + rng.random() * 22
                ang = (rng.random() - 0.5) * 32
                col = spec["dark"] if rng.random() > 0.30 else spec["secondary"]
                albedo_elems.append(
                    f'<ellipse cx="{cx:.1f}" cy="{yc:.1f}" rx="{rx_band:.1f}" ry="{ry_band:.1f}" transform="rotate({ang:.1f} {cx:.1f} {yc:.1f})" fill="{hex_to_rgba(col, 0.22)}"/>'
                )
                if rng.random() > 0.45:
                    dx = cx + (28 if side == 0 else -28)
                    albedo_elems.append(
                        f'<ellipse cx="{dx:.1f}" cy="{yc + 6:.1f}" rx="{rx_band*0.48:.1f}" ry="{ry_band*0.52:.1f}" transform="rotate({ang:.1f} {dx:.1f} {yc+6:.1f})" fill="{hex_to_rgba(spec["accent"], 0.14)}"/>'
                    )
        # Subtle pebbled reptilian tubercles across the hide
        for _ in range(2800):
            x = rng.random() * size
            y = rng.random() * size
            r = 2.2 + rng.random() * 4.4
            b_lum = rng.randint(115, 202)
            bump_elems.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="rgb({b_lum},{b_lum},{b_lum})" stroke="#404040" stroke-width="0.7"/>')
            if rng.random() > 0.52:
                col = spec["dark"] if rng.random() > 0.35 else spec["secondary"]
                albedo_elems.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{hex_to_rgba(col, 0.12)}" stroke="{hex_to_rgba(spec["dark"], 0.14)}" stroke-width="0.5"/>')

    elif pat in ("plumage_barbs", "raptor_feathers", "shaggy_fur"):
        # Overlapping layered natural feather vanes / shaggy fur locks
        count = 2300 if pat != "shaggy_fur" else 2600
        for _ in range(count):
            x = rng.random() * size
            y = rng.random() * size
            w = 7 + rng.random() * 10
            h = 30 + rng.random() * 38
            ang = (rng.random() - 0.5) * 14
            roll = rng.random()
            if roll > 0.86:
                col = spec["belly"]
                alpha = 0.14
            elif roll > 0.44:
                col = spec["secondary"]
                alpha = 0.32
            else:
                col = spec["primary"]
                alpha = 0.30
            albedo_elems.append(
                f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{w*0.5:.1f}" ry="{h*0.5:.1f}" transform="rotate({ang:.1f} {x:.1f} {y:.1f})" fill="{hex_to_rgba(col, alpha)}" stroke="{hex_to_rgba(spec["dark"], 0.24)}" stroke-width="0.9"/>'
            )
            b_lum = rng.randint(120, 212)
            bump_elems.append(
                f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{w*0.45:.1f}" ry="{h*0.45:.1f}" transform="rotate({ang:.1f} {x:.1f} {y:.1f})" fill="rgb({b_lum},{b_lum},{b_lum})" stroke="#383838" stroke-width="0.9"/>'
            )

    elif pat == "feline_rosettes":
        # Natural irregular broken jaguar/Pleistocene cat rosettes + fine fur strokes
        for _ in range(240):
            u = rng.random()
            if 0.38 < u < 0.62:
                continue
            cx = u * size
            cy = rng.random() * size
            rx = 11 + rng.random() * 17
            ry = rx * (0.78 + rng.random() * 0.42)
            rot_r = rng.random() * math.pi * 2
            albedo_elems.append(
                f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx*0.72:.1f}" ry="{ry*0.72:.1f}" transform="rotate({math.degrees(rot_r):.1f} {cx:.1f} {cy:.1f})" fill="{hex_to_rgba(spec["accent"], 0.30)}"/>'
            )
            n_petals = rng.randint(3, 5)
            for p_idx in range(n_petals):
                a0 = rot_r + (p_idx / n_petals) * math.pi * 2 + (rng.random() - 0.5) * 0.35
                px = cx + math.cos(a0) * rx
                py = cy + math.sin(a0) * ry
                pw = rx * (0.34 + rng.random() * 0.22)
                ph = ry * (0.16 + rng.random() * 0.12)
                pang = math.degrees(a0) + 90
                albedo_elems.append(
                    f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{pw:.1f}" ry="{ph:.1f}" transform="rotate({pang:.1f} {px:.1f} {py:.1f})" fill="{hex_to_rgba(spec["dark"], 0.64)}"/>'
                )
            if rng.random() > 0.45:
                dx = cx + (rng.random() - 0.5) * rx * 0.45
                dy = cy + (rng.random() - 0.5) * ry * 0.45
                albedo_elems.append(f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="{1.8 + rng.random()*2.0:.1f}" fill="{hex_to_rgba(spec["dark"], 0.60)}"/>')
        for _ in range(2000):
            x = rng.random() * size
            y = rng.random() * size
            l = 9 + rng.random() * 14
            b_lum = rng.randint(110, 185)
            bump_elems.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x+1.5:.1f}" y2="{y+l:.1f}" stroke="rgb({b_lum},{b_lum},{b_lum})" stroke-width="1.5"/>')

    elif pat == "sauropod_spots":
        # Reticulated elephantine hide cells + weathered dermal creases (natural stone-grey/taupe)
        cols, rows = 36, 36
        cw, ch = size / cols, size / rows
        for gy in range(rows):
            for gx in range(cols):
                cx = (gx + 0.3 + rng.random() * 0.4) * cw
                cy = (gy + 0.3 + rng.random() * 0.4) * ch
                r = cw * (0.42 + rng.random() * 0.14)
                u = cx / size
                is_dorsal = u < 0.26 or u > 0.74
                b_lum = rng.randint(120, 195) if is_dorsal else rng.randint(105, 175)
                bump_elems.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="rgb({b_lum},{b_lum},{b_lum})" stroke="#343434" stroke-width="1.4"/>')
                if rng.random() > 0.35:
                    col = spec["dark"] if (is_dorsal and rng.random() > 0.5) else spec["secondary"]
                    albedo_elems.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r*0.92:.1f}" fill="{hex_to_rgba(col, 0.18)}" stroke="{hex_to_rgba(spec["dark"], 0.26)}" stroke-width="1.1"/>')
        # Large weathered skin wrinkle folds across flanks
        for _ in range(90):
            x = rng.random() * size
            y = rng.random() * size
            rx = 18 + rng.random() * 35
            ry = 6 + rng.random() * 10
            ang = (rng.random() - 0.5) * 20
            albedo_elems.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" transform="rotate({ang:.1f} {x:.1f} {y:.1f})" fill="{hex_to_rgba(spec["dark"], 0.12)}"/>')

    elif pat == "cambrian_chitin":
        # Natural Burgess-Shale chitin plates with transverse gill-blade striations & muted ochre/slate mottling
        for y in range(0, size, 64):
            albedo_elems.append(f'<rect x="0" y="{y}" width="1024" height="5" fill="{hex_to_rgba(spec["dark"], 0.55)}"/>')
            albedo_elems.append(f'<rect x="0" y="{y+5}" width="1024" height="5" fill="{hex_to_rgba("#6d8a8e", 0.34)}"/>')
            albedo_elems.append(f'<rect x="0" y="{y+10}" width="1024" height="3" fill="{hex_to_rgba(spec["accent"], 0.28)}"/>')
            bump_elems.append(f'<rect x="0" y="{y}" width="1024" height="6" fill="#323232"/>')
            bump_elems.append(f'<rect x="0" y="{y+6}" width="1024" height="6" fill="#e4e4e4"/>')
        for x in range(0, size, 14):
            albedo_elems.append(f'<line x1="{x}" y1="0" x2="{x}" y2="1024" stroke="{hex_to_rgba("#7a9596", 0.14)}" stroke-width="2.0"/>')
            bump_elems.append(f'<line x1="{x}" y1="0" x2="{x}" y2="1024" stroke="#b8b8b8" stroke-width="1.8"/>')
        for _ in range(850):
            x = rng.random() * size
            y = rng.random() * size
            r = 2.5 + rng.random() * 8.5
            is_amber = rng.random() > 0.52
            col = spec["accent"] if is_amber else spec["dark"]
            alpha = 0.28 if is_amber else 0.26
            albedo_elems.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{hex_to_rgba(col, alpha)}" stroke="{hex_to_rgba(spec["dark"], 0.22)}" stroke-width="0.8"/>')
            b_lum = rng.randint(145, 225)
            bump_elems.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="rgb({b_lum},{b_lum},{b_lum})"/>')

    elif pat == "arachnid_chitin":
        # Segmented chitin plates, subtle cuticle sutures & dark tuberculate ridges
        for y in range(0, size, 64):
            albedo_elems.append(f'<rect x="0" y="{y}" width="1024" height="8" fill="{hex_to_rgba(spec["dark"], 0.55)}"/>')
            albedo_elems.append(f'<rect x="0" y="{y+8}" width="1024" height="4" fill="{hex_to_rgba(spec["accent"], 0.26)}"/>')
            bump_elems.append(f'<rect x="0" y="{y}" width="1024" height="8" fill="#3a3a3a"/>')
            bump_elems.append(f'<rect x="0" y="{y+8}" width="1024" height="6" fill="#d8d8d8"/>')
        for _ in range(900):
            x = rng.random() * size
            y = rng.random() * size
            r = 2.5 + rng.random() * 6.5
            col = spec["dark"] if rng.random() > 0.35 else spec["secondary"]
            albedo_elems.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{hex_to_rgba(col, 0.26)}" stroke="{hex_to_rgba(spec["dark"], 0.24)}" stroke-width="0.7"/>')
            b_lum = rng.randint(135, 220)
            bump_elems.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="rgb({b_lum},{b_lum},{b_lum})"/>')

    albedo_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">\n'
        + "\n".join(albedo_elems)
        + "\n</svg>\n"
    )
    bump_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">\n'
        + "\n".join(bump_elems)
        + "\n</svg>\n"
    )
    return albedo_svg, bump_svg


def rasterize_svg_to_png(svg_str, out_png_path):
    if resvg_py is not None:
        png_bytes = resvg_py.svg_to_bytes(svg_string=svg_str, width=1024, height=1024)
        img = Image.open(io.BytesIO(png_bytes)).convert("RGB")
        img.save(out_png_path, format="PNG", optimize=True)
    else:
        proc = subprocess.run(
            ["rsvg-convert", "-w", "1024", "-h", "1024", "-f", "png", "-"],
            input=svg_str.encode("utf-8"),
            stdout=subprocess.PIPE,
            check=True,
        )
        img = Image.open(io.BytesIO(proc.stdout)).convert("RGB")
        img.save(out_png_path, format="PNG", optimize=True)


def main():
    only = set(sys.argv[1:]) if len(sys.argv) > 1 else None
    for fid, spec in SPECIES_SPECS.items():
        if only and fid not in only:
            continue
        blueprint_svg = build_species_blueprint_svg(fid, spec)
        with open(os.path.join(SVG_SPECIES_DIR, f"{fid}.svg"), "w", encoding="utf-8") as f:
            f.write(blueprint_svg)

        emblem_svg = build_emblem_svg(fid, spec)
        with open(os.path.join(SVG_EMBLEM_DIR, f"{fid}.svg"), "w", encoding="utf-8") as f:
            f.write(emblem_svg)

        albedo_svg, bump_svg = build_skin_texture_svgs(fid, spec)
        with open(os.path.join(SVG_TEX_DIR, f"{fid}_skin.svg"), "w", encoding="utf-8") as f:
            f.write(albedo_svg)
        with open(os.path.join(SVG_TEX_DIR, f"{fid}_bump.svg"), "w", encoding="utf-8") as f:
            f.write(bump_svg)

        rasterize_svg_to_png(albedo_svg, os.path.join(TEX_PNG_DIR, f"{fid}_albedo.png"))
        rasterize_svg_to_png(bump_svg, os.path.join(TEX_PNG_DIR, f"{fid}_bump.png"))
        print(f"[SVG+PBR OK] {fid} ({spec['sci']})")


if __name__ == "__main__":
    main()
