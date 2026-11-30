"""Conservative information for animal labels available in the COCO model."""

ANIMAL_INFO = {
    "bird": {
        "common_name": "Bird",
        "scientific_name": "Aves",
        "risk": "Use caution",
        "risk_note": "Most birds are not dangerous, but some can defend nests or carry disease.",
        "information": "A broad group of feathered animals. The model cannot identify a bird species.",
    },
    "cat": {
        "common_name": "Cat",
        "scientific_name": "Felidae",
        "risk": "Use caution",
        "risk_note": "A frightened or unfamiliar cat may scratch or bite.",
        "information": "A small member of the cat family; this label does not distinguish domestic and wild cats.",
    },
    "dog": {
        "common_name": "Dog",
        "scientific_name": "Canis lupus familiaris",
        "risk": "Use caution",
        "risk_note": "Any dog can bite, especially if frightened, injured, or protecting something.",
        "information": "A domesticated canine. The model does not infer temperament or vaccination status.",
    },
    "monkey": {
        "common_name": "Monkey",
        "scientific_name": "Primates",
        "risk": "Use caution",
        "risk_note": "Wild monkeys can bite or scratch and may carry disease. Do not feed or approach them.",
        "information": "A broad primate label. The model does not identify the exact species.",
    },
    "tiger": {
        "common_name": "Tiger",
        "scientific_name": "Panthera tigris",
        "risk": "Potentially dangerous",
        "risk_note": "Do not approach. Keep far away and follow local wildlife-authority guidance.",
        "information": "A large wild cat. The classifier's species prediction can still be wrong.",
    },
    "lion": {
        "common_name": "Lion",
        "scientific_name": "Panthera leo",
        "risk": "Potentially dangerous",
        "risk_note": "Do not approach. Keep far away and follow local wildlife-authority guidance.",
        "information": "A large wild cat. The classifier's species prediction can still be wrong.",
    },
    "leopard": {
        "common_name": "Leopard",
        "scientific_name": "Panthera pardus",
        "risk": "Potentially dangerous",
        "risk_note": "Do not approach. Keep far away and follow local wildlife-authority guidance.",
        "information": "A large wild cat. The classifier's species prediction can still be wrong.",
    },
    "deer": {
        "common_name": "Deer",
        "scientific_name": "Cervidae",
        "risk": "Use caution",
        "risk_note": "Keep your distance; deer can kick or charge, especially when cornered or protecting young.",
        "information": "A member of the deer family. This model does not identify the exact deer species.",
    },
    "horse": {
        "common_name": "Horse",
        "scientific_name": "Equus caballus",
        "risk": "Use caution",
        "risk_note": "A large animal can kick or bite if startled or approached.",
        "information": "A large hoofed mammal commonly kept as livestock or a companion animal.",
    },
    "camel": {
        "common_name": "Camel",
        "scientific_name": "Camelus",
        "risk": "Use caution",
        "risk_note": "Keep a safe distance; camels can kick, bite, or spit when stressed.",
        "information": "A large desert-adapted mammal. This model does not distinguish camel species.",
    },
    "sheep": {
        "common_name": "Sheep",
        "scientific_name": "Ovis aries",
        "risk": "Generally lower risk",
        "risk_note": "Usually not dangerous when left undisturbed; keep distance from rams and young.",
        "information": "A domesticated hoofed mammal often raised for wool and meat.",
    },
    "cow": {
        "common_name": "Cattle",
        "scientific_name": "Bos taurus",
        "risk": "Use caution",
        "risk_note": "Cattle can injure people by charging, kicking, or trampling, especially near calves.",
        "information": "A large domesticated bovine. The model does not identify breed or behavior.",
    },
    "elephant": {
        "common_name": "Elephant",
        "scientific_name": "Elephantidae",
        "risk": "Potentially dangerous",
        "risk_note": "Keep far away and follow local wildlife-authority guidance.",
        "information": "A very large wild mammal. The model cannot assess stress, distance, or behavior.",
    },
    "bear": {
        "common_name": "Bear",
        "scientific_name": "Ursidae",
        "risk": "Potentially dangerous",
        "risk_note": "Do not approach. Follow local wildlife-authority guidance and emergency instructions.",
        "information": "A large wild mammal. The model cannot identify the species or assess behavior.",
    },
    "zebra": {
        "common_name": "Zebra",
        "scientific_name": "Equus",
        "risk": "Potentially dangerous",
        "risk_note": "Keep a safe distance; zebras are powerful wild animals and can bite or kick.",
        "information": "A wild African equid. The model cannot identify the species.",
    },
    "giraffe": {
        "common_name": "Giraffe",
        "scientific_name": "Giraffa",
        "risk": "Potentially dangerous",
        "risk_note": "Keep a safe distance; giraffes are large and can deliver powerful kicks.",
        "information": "A tall African hoofed mammal. The model cannot identify the species.",
    },
}

CLASSIFIER_LABEL_TO_ANIMAL = {
    "arabian_camel": "camel",
    "camel": "camel",
    "dromedary": "camel",
    "tiger": "tiger",
    "lion": "lion",
    "leopard": "leopard",
    "snow_leopard": "leopard",
    "zebra": "zebra",
    "african_elephant": "elephant",
    "indian_elephant": "elephant",
    "brown_bear": "bear",
    "american_black_bear": "bear",
    "ice_bear": "bear",
    "sloth_bear": "bear",
    "orangutan": "monkey",
    "gorilla": "monkey",
    "chimpanzee": "monkey",
    "gibbon": "monkey",
    "patas": "monkey",
    "baboon": "monkey",
    "macaque": "monkey",
    "langur": "monkey",
    "colobus": "monkey",
    "proboscis_monkey": "monkey",
    "marmoset": "monkey",
    "howler_monkey": "monkey",
    "spider_monkey": "monkey",
    "squirrel_monkey": "monkey",
}

ANIMAL_PROMPTS_BY_GROUP = {
    "mammal": (
        "deer", "white-tailed deer", "red deer", "roe deer", "mule deer", "fallow deer",
        "elk", "moose", "reindeer", "antelope", "gazelle", "impala", "bison", "buffalo",
        "wild boar", "bear", "polar bear", "tiger", "lion", "leopard", "cheetah", "jaguar",
        "lynx", "wolf", "fox", "coyote", "hyena", "elephant", "rhinoceros", "hippopotamus",
        "giraffe", "zebra", "camel", "horse", "cow", "sheep", "goat", "dog", "cat", "rabbit",
        "hare", "monkey", "gorilla", "chimpanzee", "orangutan", "kangaroo", "koala", "raccoon",
        "squirrel", "skunk", "otter", "beaver", "badger", "mongoose", "porcupine", "hedgehog",
        "sloth", "armadillo", "anteater", "bat",
    ),
    "bird": (
        "eagle", "hawk", "owl", "vulture", "falcon", "crow", "raven", "parrot", "peacock",
        "flamingo", "stork", "heron", "crane", "ostrich", "emu", "penguin", "duck", "goose",
        "swan", "turkey", "chicken", "pheasant", "quail", "sparrow", "finch", "woodpecker",
        "kingfisher", "pigeon", "seagull",
    ),
    "reptile": (
        "crocodile", "alligator", "snake", "cobra", "python", "viper", "rattlesnake", "turtle",
        "tortoise", "lizard", "gecko", "iguana", "chameleon", "monitor lizard", "komodo dragon",
    ),
    "amphibian": ("frog", "toad", "salamander", "newt"),
    "invertebrate": (
        "butterfly", "moth", "bee", "wasp", "hornet", "ant", "beetle", "dragonfly",
        "grasshopper", "cricket", "mosquito", "fly", "spider", "scorpion", "tarantula", "tick",
        "centipede", "millipede",
    ),
}

ANIMAL_GROUP_BY_LABEL = {
    label.lower(): group
    for group, labels in ANIMAL_PROMPTS_BY_GROUP.items()
    for label in labels
}

DETECTOR_LABEL_TO_ANIMAL = {
    "deer": "deer",
    "white-tailed deer": "deer",
    "white tailed deer": "deer",
    "red deer": "deer",
    "roe deer": "deer",
    "mule deer": "deer",
    "fallow deer": "deer",
    "elk": "deer",
    "moose": "deer",
    "reindeer": "deer",
    "monkey": "monkey",
    "macaque": "monkey",
    "baboon": "monkey",
    "patas": "monkey",
    "langur": "monkey",
    "colobus": "monkey",
    "proboscis monkey": "monkey",
    "marmoset": "monkey",
    "howler monkey": "monkey",
    "spider monkey": "monkey",
    "squirrel monkey": "monkey",
    "gorilla": "monkey",
    "chimpanzee": "monkey",
    "orangutan": "monkey",
}


def classifier_animal_label(class_id: int, label: str) -> str | None:
    """Map ImageNet animal classes to supported broad profiles."""
    if 151 <= class_id <= 268:
        return "dog"
    if 281 <= class_id <= 285:
        return "cat"
    return CLASSIFIER_LABEL_TO_ANIMAL.get(label.lower().replace(" ", "_"))


def detector_animal_label(label: str) -> str | None:
    """Map open-vocabulary prompts and aliases to a supported animal profile."""
    normalized = label.lower().replace("_", " ").strip()
    if normalized in DETECTOR_LABEL_TO_ANIMAL:
        return DETECTOR_LABEL_TO_ANIMAL[normalized]
    if normalized in ANIMAL_INFO or normalized in ANIMAL_GROUP_BY_LABEL:
        return normalized
    return None


def describe_animal(label: str) -> dict:
    """Return a known animal profile, or an explicit unknown profile."""
    profile = ANIMAL_INFO.get(label.lower())
    if profile is not None:
        return profile
    group = ANIMAL_GROUP_BY_LABEL.get(label.lower())
    group_guidance = {
        "mammal": "The species and behavior are unverified. Keep a safe distance.",
        "bird": "The species is unverified. Avoid handling it and keep a respectful distance.",
        "reptile": "Some reptiles are venomous or dangerous. Do not handle it; keep a safe distance.",
        "amphibian": "Some amphibians can be toxic. Do not touch it; keep a safe distance.",
        "invertebrate": "Some invertebrates bite or sting. Do not handle it; keep a safe distance.",
    }
    if group is not None:
        return {
            "common_name": label.title(),
            "scientific_name": "Not identified",
            "risk": "Unknown",
            "risk_note": group_guidance[group],
            "information": f"A possible {group} detected; the exact species is not verified.",
        }
    return {
        "common_name": label.title(),
        "scientific_name": "Not identified",
        "risk": "Unknown",
        "risk_note": "This model has no reliable safety profile for this label. Keep a safe distance.",
        "information": "The detected label is not covered by the current animal information catalog.",
    }
