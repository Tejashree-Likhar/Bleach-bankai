"""
Central data store for every Bankai in the project.

Each entry is a dict with:
    id               - unique internal key
    name             - Japanese display name of the Bankai
    name_en          - English translation of the Bankai's name
    user             - the Shinigami who wields it
    description      - short appearance/ability summary shown top-left
    keywords_jp      - distinctive Japanese/romanized words for voice
                        matching. A SINGLE match here is enough to
                        trigger the Bankai (these words are already
                        unique to it).
    keywords_en      - distinctive English words from the translated
                        name. English speech recognition is far more
                        reliable than romanized Japanese, but English
                        words are more likely to be generic, so at
                        least TWO of these must match to trigger.
    primary_color    - main RGB color of the Bankai
    secondary_color  - accent RGB color
    glow_color       - color used for glow / particle effects
    shape            - which procedural-drawing routine to use when no
                        real image file is found (see bankai_renderer.py)
    image_file       - filename expected inside assets/images/. If that
                        file exists it is used instead of the procedural
                        drawing. Drop your own art in with this exact
                        filename to upgrade the visuals later.
"""

BANKAI_LIST = [
    {
        "id": "tensa_zangetsu",
        "name": "Tensa Zangetsu",
        "name_en": "Heaven Chain Slaying Moon",
        "user": "Ichigo Kurosaki",
        "description": (
            "Condenses into a sleek, all-black daito with a manji-shaped "
            "crossguard and a short trailing chain. Ichigo's coat turns "
            "black with a red lining, and his Getsuga Tensho blasts turn "
            "black outlined in deep crimson."
        ),
        "keywords_jp": ["tensa", "zangetsu"],
        "keywords_en": ["heaven", "chain", "slaying", "moon"],
        "primary_color": (12, 12, 14),
        "secondary_color": (170, 20, 20),
        "glow_color": (200, 40, 40),
        "shape": "sword_slim",
        "image_file": "tensa_zangetsu.png",
    },
    {
        "id": "senbonzakura_kageyoshi",
        "name": "Senbonzakura Kageyoshi",
        "name_en": "Vibrant Scape of a Thousand Cherry Blossoms",
        "user": "Byakuya Kuchiki",
        "description": (
            "Two towering rows of giant blades rise from the ground and "
            "shatter into billions of microscopic fragments that swirl "
            "like a massive cloud of cherry blossom petals."
        ),
        "keywords_jp": ["senbonzakura", "kageyoshi"],
        "keywords_en": ["vibrant", "thousand", "cherry", "blossoms"],
        "primary_color": (255, 183, 206),
        "secondary_color": (255, 105, 150),
        "glow_color": (255, 200, 220),
        "shape": "petal_cloud",
        "image_file": "senbonzakura_kageyoshi.png",
    },
    {
        "id": "daiguren_hyorinmaru",
        "name": "Daiguren Hyorinmaru",
        "name_en": "Grand Crimson Lotus Ice Ring",
        "user": "Toshiro Hitsugaya",
        "description": (
            "Ice engulfs the wielder, forming massive ice wings, an ice "
            "tail and a dragon-claw sword hand. Three four-petaled ice "
            "flowers float behind him, marking his time limit."
        ),
        "keywords_jp": ["hyorinmaru", "daiguren"],
        "keywords_en": ["grand", "crimson", "lotus", "ring"],
        "primary_color": (150, 220, 240),
        "secondary_color": (235, 250, 255),
        "glow_color": (190, 235, 250),
        "shape": "ice_dragon",
        "image_file": "daiguren_hyorinmaru.png",
    },
    {
        "id": "kamishini_no_yari",
        "name": "Kamishini no Yari",
        "name_en": "God-Killing Spear",
        "user": "Gin Ichimaru",
        "description": (
            "Looks like an ordinary wakizashi at rest, but can instantly "
            "extend and retract up to 13 kilometres at 500 times the "
            "speed of sound, leaving a flashing white streak in the air."
        ),
        "keywords_jp": ["kamishini", "yari"],
        "keywords_en": ["god", "killing", "spear"],
        "primary_color": (190, 190, 195),
        "secondary_color": (245, 245, 250),
        "glow_color": (255, 255, 255),
        "shape": "needle_streak",
        "image_file": "kamishini_no_yari.png",
    },
    {
        "id": "sou_zabimaru",
        "name": "Sou Zabimaru",
        "name_en": "Twin Kings Snake Tail",
        "user": "Renji Abarai",
        "description": (
            "A skeletal blade paired with a massive bone gauntlet shaped "
            "like a snake skull on the right arm, and a furry pelt on "
            "the left shoulder that can manifest a giant gorilla arm."
        ),
        "keywords_jp": ["zabimaru"],
        "keywords_en": ["twin", "kings", "snake", "tail"],
        "primary_color": (235, 230, 215),
        "secondary_color": (150, 20, 20),
        "glow_color": (210, 160, 100),
        "shape": "skeletal_gauntlet",
        "image_file": "sou_zabimaru.png",
    },
    {
        "id": "hakka_no_togame",
        "name": "Hakka no Togame",
        "name_en": "White Haze Punishment",
        "user": "Rukia Kuchiki",
        "description": (
            "Rukia transforms into a flawless frozen ice maiden in a "
            "flowing white kimono with rigid origami-like patterns and "
            "a crown-like hairpiece. Her sword turns pure white and clear."
        ),
        "keywords_jp": ["hakka", "togame"],
        "keywords_en": ["white", "haze", "punishment"],
        "primary_color": (250, 250, 255),
        "secondary_color": (180, 220, 245),
        "glow_color": (220, 240, 255),
        "shape": "ice_maiden",
        "image_file": "hakka_no_togame.png",
    },
    {
        "id": "katen_kyokotsu_karamatsu_shinju",
        "name": "Katen Kyokotsu: Karamatsu Shinju",
        "name_en": "Bones of Heavenly Blooming Madness: Withered Pine Lovers' Suicide",
        "user": "Shunsui Kyoraku",
        "description": (
            "Ghostly black shadow tendrils erupt from Shunsui's feet as "
            "his dual swords point down, darkening everything around him "
            "into a bleak, theatre-like stage of murky violet and grey."
        ),
        "keywords_jp": ["katen", "kyokotsu", "karamatsu", "shinju"],
        "keywords_en": [
            "bones", "heavenly", "blooming", "madness",
            "withered", "pine", "lovers", "suicide",
        ],
        "primary_color": (35, 20, 45),
        "secondary_color": (90, 60, 110),
        "glow_color": (70, 50, 90),
        "shape": "shadow_stage",
        "image_file": "katen_kyokotsu_karamatsu_shinju.png",
    },
    {
        "id": "kannonbiraki_benihime_aratame",
        "name": "Kannonbiraki Benihime Aratame",
        "name_en": "Goddess of Mercy's Inquisition of the Crimson Princess",
        "user": "Kisuke Urahara",
        "description": (
            "A colossal, mannequin-faced giant woman with wooden puppet "
            "joints manifests behind Urahara, wrapped in a crimson and "
            "gold robe. She can cut open and restitch anything with "
            "glowing crimson thread."
        ),
        "keywords_jp": ["benihime", "aratame", "kannonbiraki"],
        "keywords_en": ["goddess", "mercy", "inquisition", "crimson", "princess"],
        "primary_color": (140, 15, 25),
        "secondary_color": (210, 175, 90),
        "glow_color": (230, 40, 50),
        "shape": "giant_woman",
        "image_file": "kannonbiraki_benihime_aratame.png",
    },
]

BANKAI_BY_ID = {b["id"]: b for b in BANKAI_LIST}
