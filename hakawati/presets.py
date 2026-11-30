"""Ready characters for Hakawati (Free): the original plain white-face stickman, unchanged, plus small additions
(hair, hat, beard, glasses, cane, apron, tie, round belly, skirt, ...). Same body, line weight, face, poses and expressions.

Use in a story:  "actors": {"a": {"x": 0.3, "look": {"preset": "boss"}}}
Any other look key next to "preset" overrides the preset.
"""
PRESETS = {
    "boss": {"belly": 0.9, "mustache": True, "brows": True, "belly_color": [0.78, 0.86, 0.95],
             "hair": {"style": "combover", "color": [0.1, 0.07, 0.05]}, "accessory": ["tie"]},
    "old_man": {"scale": 0.94, "cane": [0.5, 0.33, 0.15], "beard_color": [0.95, 0.95, 0.95], "brows": True,
                "accessory": ["beard"]},
    "minibus_driver": {"mustache": True, "hair": {"style": "short", "color": [0.06, 0.05, 0.05]}, "accessory": ["sunglasses", "scarf"]},
    "chef": {"belly": 0.55, "belly_color": [1, 1, 1], "mustache": True, "brows": True, "accessory": ["chef"]},
    "kid": {"scale": 0.7, "blush": True, "hair": {"style": "mohawk", "color": [0.35, 0.2, 0.1]}},
    "doctor": {"hair": {"style": "short", "color": [0.08, 0.06, 0.05]}, "accessory": ["stethoscope", "glasses"]},
    "police": {"mustache": True, "accessory": ["police_cap"]},
    "shopkeeper": {"belly": 0.6, "belly_color": [0.12, 0.45, 0.3], "mustache": True, "hair": {"style": "combover", "color": [0.55, 0.55, 0.55]},
                   "accessory": ["glasses"]},
    "hijab_girl": {"blush": True, "scarf_color": [0.1, 0.55, 0.55], "skirt": [0.1, 0.55, 0.55], "accessory": ["hijab"]},
    "elderly_woman": {"scale": 0.93, "blush": True, "brows": True, "cane": [0.4, 0.28, 0.14], "skirt": [0.45, 0.28, 0.5],
                      "hair": {"style": "bun", "color": [0.75, 0.75, 0.75]}, "accessory": ["glasses"]},
    "teacher": {"blush": True, "skirt": [0.55, 0.12, 0.2], "hair": {"style": "bun", "color": [0.3, 0.18, 0.1]}, "accessory": ["glasses"]},
}
