#!/usr/bin/env python3
"""
mountain_settlement_generator.py
Mountain settlement generator (Resource, Trade Route/Pass, Religious/Cultural).
Includes historical phase, demographics, rain shadow effect, local idiom,
a twist that breaks human-centric assumptions, and an anti-environmental-determinism element.
"""

import argparse
import json
import random
import sys

ARCHETYPES = {
    "resource": {
        "label": "Resource Town",
        "demographics": "Working class, miners, temporary seasonal migrants, and guild masters",
        "resources": [
            "Silver and lead ore",
            "High-altitude rock salt",
            "Rare time-bending quartz crystals",
            "Ancient ironwood-cedar timber",
            "Volcanic glass (obsidian) and sulfur"
        ],
        "lifecycle_states": [
            "Boom Phase: the resource was just discovered; population is surging, with haphazard building and high tension.",
            "Mature Phase: steady output, strong miners' guilds, and local pride built around the resource.",
            "Bust / Ghost Town Phase: the vein ran dry; 75% of the population left, and those who remain are ashamed of the environmental ruin.",
            "Tourism / Transformation Phase: the old mine tunnels became a mountain tourism, healing spa, or refuge economy."
        ]
    },
    "trade": {
        "label": "Trade Route / Pass City",
        "demographics": "Merchant dynasties, caravanserai keepers, customs guards, and multicultural artisans",
        "resources": [
            "Bridge over the main North-South mountain pass",
            "The only winter-free valley gorge between two empires",
            "Caravan crossroads between an inland sea and a high plateau"
        ],
        "lifecycle_states": [
            "Rising Pass: a new trade treaty is rapidly growing customs revenue and prosperity.",
            "Established Metropolis: continuously inhabited for centuries, with a diverse economy and a high standard of living.",
            "Dying Route: caravans stopped because of war, sea trade, or a new portal network; the city is half ruined."
        ]
    },
    "religious": {
        "label": "Religious / Cultural Site",
        "demographics": "Priests, theocratic rulers, pilgrims, healers, and ceremonial artisans",
        "resources": [
            "Sacred peak temple lit at the solar equinox",
            "Mountain monastery seating a matriarchal/theocratic council",
            "Sky observatory and annual spring-return festival ground"
        ],
        "lifecycle_states": [
            "Thriving Pilgrimage Center: the faith's political power is at its peak; people flow naturally toward this spiritual hub.",
            "Split Sect: the old temple's authority has weakened; pilgrims give way to curious travelers.",
            "Abandoned Holy Site: the religious center emptied when the capital moved; only a small guardian order remains."
        ]
    }
}

RAIN_SHADOW_EFFECTS = {
    "windward": {
        "side": "Windward Slope",
        "climate": "Rainy, misty, densely forested, with fertile valley floors.",
        "diet_note": "Forest products, root crops, rich pasture herding, and abundant fresh water."
    },
    "leeward": {
        "side": "Leeward Slope (Rain Shadow)",
        "climate": "Dry and harshly windy, yellow steppe or high-altitude desert; freezing winters.",
        "diet_note": "Hardy herding, dried meat/cheese, and cisterns and terrace irrigation for scarce water."
    }
}

POLITICAL_STANCES = [
    "Semi-independent mountain principality that won high autonomy from the empire (too costly to conquer and hold).",
    "Frontier where guerrilla resistance keeps flaring and central garrisons hold only the main passes.",
    "Coastal mountain state, cut off by land but open to the sea, that built a strong seafaring merchant fleet."
]

NON_HUMAN_TWISTS = [
    "Magic/Technology Twist: old portal stones between cities partly break the cultural isolation the mountains create.",
    "Biological Twist: the local species is adapted to vertical cliffs; flat plains are dangerous and exposed for them.",
    "Ecological Twist: devastating giant storms ravage the plains below, so mountain canyons are civilization's safest refuge.",
    "Classic Human Scale: the mountains are a hard natural border, passable only in summer."
]

ANTI_DETERMINISM_TWISTS = [
    "Migration Legacy: the people migrated from warm plains centuries ago and still revere cats/lions, which never live in the mountains, as sacred myth.",
    "Old War Trauma: architecture and social hierarchy were shaped more by a civil war peace treaty 150 years ago than by mountain conditions.",
    "Neighboring Cultural Influence: although they live in the mountains, their cuisine and legal system are inherited from old coastal trade allies.",
    "Ideological Choice: settled on purpose, not out of necessity, by reformers fleeing the lowland empire's tax and religious laws."
]

LOCAL_IDIOMS = [
    "A rocky hill and a grassy hill are two different hills. (Not everything hard is useless.)",
    "Pay your debt before snow closes the pass. (A warning to act in time.)",
    "Don't trust the cloud until you've seen the far side of the wind. (Rain shadow awareness.)",
    "The road to the summit is never straight. (Advice on patience and indirect strategy.)"
]


def generate_settlement(archetype: str, rain_shadow: str, seed: int | None) -> dict:
    rng = random.Random(seed)
    if archetype == "random":
        archetype = rng.choice(list(ARCHETYPES.keys()))
    if rain_shadow == "random":
        rain_shadow = rng.choice(list(RAIN_SHADOW_EFFECTS.keys()))

    arch = ARCHETYPES[archetype]
    rs = RAIN_SHADOW_EFFECTS[rain_shadow]

    return {
        "archetype_key": archetype,
        "archetype": arch["label"],
        "anchor_driver": rng.choice(arch["resources"]),
        "historical_state": rng.choice(arch["lifecycle_states"]),
        "demographics": arch["demographics"],
        "geography_and_rain_shadow": rs,
        "political_status": rng.choice(POLITICAL_STANCES),
        "assumption_twist": rng.choice(NON_HUMAN_TWISTS),
        "anti_determinism_layer": rng.choice(ANTI_DETERMINISM_TWISTS),
        "local_idiom": rng.choice(LOCAL_IDIOMS)
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generates a mountain settlement draft that follows anti-environmental-determinism principles."
    )
    parser.add_argument("--archetype", choices=["resource", "trade", "religious", "random"], default="random")
    parser.add_argument("--rain-shadow", choices=["windward", "leeward", "random"], default="random")
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()

    res = generate_settlement(args.archetype, args.rain_shadow, args.seed)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
