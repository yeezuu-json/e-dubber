import json
import shutil
from dataclasses import dataclass

from configs.paths import BUNDLED_CONFIG_FILE, CONFIG_FILE


@dataclass
class Config:
    app_name: str
    version: str
    debug: bool
    log_level: str = "INFO"
    gemini_api_key: str = ""
    deepinfra_api_key: str = ""


DEFAULT_CONFIG = Config(
    app_name="E-Dubber",
    version="0.1.0",
    debug=True,
    log_level="INFO"
)


def create_default_config():
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(DEFAULT_CONFIG.__dict__, f, indent=4, ensure_ascii=False)


def create_user_config_from_bundled():
    shutil.copy(BUNDLED_CONFIG_FILE, CONFIG_FILE)

    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        seed = json.load(f)

    seed["gemini_api_key"] = ""
    seed["deepinfra_api_key"] = ""

    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(seed, f, indent=2, ensure_ascii=False)


def ensure_config_file():
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)

    if CONFIG_FILE.is_dir():
        shutil.rmtree(CONFIG_FILE)

    if not CONFIG_FILE.exists() or CONFIG_FILE.stat().st_size == 0:
        if BUNDLED_CONFIG_FILE.exists() and BUNDLED_CONFIG_FILE != CONFIG_FILE:
            try:
                create_user_config_from_bundled()
            except json.JSONDecodeError:
                create_default_config()
        else:
            create_default_config()


def load_config() -> Config:
    ensure_config_file()

    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

    except json.JSONDecodeError:
        create_default_config()

        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

    return Config(**data)