
import json
import os

CONFIG_FILE = "config.json"


def load_config():
    if not os.path.exists(CONFIG_FILE):
        raise FileNotFoundError("config.json not found")

    with open(CONFIG_FILE, "r", encoding="utf-8") as file:
        config = json.load(file)

    required_sections = ["disk", "folder", "large_file"]

    for section in required_sections:
        if section not in config:
            raise ValueError(f"Missing section: {section}")

    return config
