from __future__ import annotations

import json
import math
import secrets
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, request, send_from_directory

BASE_DIR = Path(__file__).resolve().parent
WORDLIST_DIR = BASE_DIR / "wordlists"

app = Flask(__name__, static_folder="static", static_url_path="")


def load_wordlist(language: str) -> dict[str, list[str]]:
    file_path = WORDLIST_DIR / f"{language}.json"
    if not file_path.exists():
        raise ValueError(f"Unsupported language: {language}")

    with file_path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, dict):
        raise ValueError("Invalid wordlist format")

    return data


def choose_words(words: list[str], count: int) -> list[str]:
    return [words[secrets.randbelow(len(words))] for _ in range(count)]


def apply_capitalization(words: list[str], style: str) -> list[str]:
    if style == "none":
        return words
    if style == "first":
        return [w.capitalize() if i == 0 else w for i, w in enumerate(words)]
    if style == "all":
        return [w.capitalize() for w in words]
    if style == "random":
        return [w.capitalize() if secrets.randbelow(2) else w for w in words]
    return words


def append_random_suffix(passphrase: str, include_numbers: bool, include_specials: bool, include_emoji: bool) -> str:
    suffix_parts = []

    if include_numbers:
        suffix_parts.append(str(secrets.randbelow(10)))

    if include_specials:
        specials = "!@#$%^&*"
        suffix_parts.append(specials[secrets.randbelow(len(specials))])

    if include_emoji:
        emojis = ["🔒", "🛡️", "✨", "🚀", "🌙", "⚙️"]
        suffix_parts.append(emojis[secrets.randbelow(len(emojis))])

    if not suffix_parts:
        return passphrase

    return f"{passphrase}{''.join(suffix_parts)}"


def calculate_entropy(word_pool_size: int, word_count: int, include_numbers: bool, include_specials: bool, include_emoji: bool) -> float:
    base_entropy = word_count * math.log2(max(word_pool_size, 1))
    extra_entropy = 0.0

    if include_numbers:
        extra_entropy += math.log2(10)
    if include_specials:
        extra_entropy += math.log2(8)
    if include_emoji:
        extra_entropy += math.log2(6)

    return round(base_entropy + extra_entropy, 2)


def compliance(entropy: float, length: int) -> dict[str, bool]:
    return {
        "nist_like": entropy >= 40 and length >= 12,
        "owasp_like": entropy >= 50 and length >= 14,
    }


@app.get("/api/options")
def get_options() -> Any:
    languages = [f.stem for f in WORDLIST_DIR.glob("*.json")]
    return jsonify(
        {
            "languages": languages,
            "themes": ["generic", "nature", "technology"],
            "separators": ["-", " ", "_"],
            "capitalization": ["none", "first", "all", "random"],
        }
    )


@app.post("/api/generate")
def generate() -> Any:
    payload = request.get_json(silent=True) or {}

    language = payload.get("language", "english")
    theme = payload.get("theme", "generic")
    word_count = int(payload.get("word_count", 4))
    separator = payload.get("separator", "-")
    use_separator = bool(payload.get("use_separator", True))
    capitalization_style = payload.get("capitalization", "none")
    include_numbers = bool(payload.get("include_numbers", False))
    include_specials = bool(payload.get("include_specials", False))
    include_emoji = bool(payload.get("include_emoji", False))

    if word_count < 3 or word_count > 5:
        return jsonify({"error": "word_count must be between 3 and 5"}), 400

    try:
        wordlist = load_wordlist(language)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    if theme not in wordlist:
        return jsonify({"error": f"Theme '{theme}' unavailable for {language}"}), 400

    chosen = choose_words(wordlist[theme], word_count)
    chosen = apply_capitalization(chosen, capitalization_style)
    joiner = separator if use_separator else ""
    passphrase = joiner.join(chosen)
    passphrase = append_random_suffix(passphrase, include_numbers, include_specials, include_emoji)

    entropy = calculate_entropy(
        word_pool_size=len(wordlist[theme]),
        word_count=word_count,
        include_numbers=include_numbers,
        include_specials=include_specials,
        include_emoji=include_emoji,
    )

    response = {
        "passphrase": passphrase,
        "entropy_bits": entropy,
        "length": len(passphrase),
        "why_secure": [
            f"Randomly selected {word_count} words from a vetted theme list.",
            f"Estimated entropy: {entropy} bits.",
            "Generated with cryptographic randomness and never persisted.",
        ],
        "compliance": compliance(entropy, len(passphrase)),
    }

    return jsonify(response)


@app.post("/api/analyze")
def analyze() -> Any:
    payload = request.get_json(silent=True) or {}
    passphrase = payload.get("passphrase", "")

    if not isinstance(passphrase, str) or not passphrase:
        return jsonify({"error": "passphrase is required"}), 400

    charspace = 0
    if any(c.islower() for c in passphrase):
        charspace += 26
    if any(c.isupper() for c in passphrase):
        charspace += 26
    if any(c.isdigit() for c in passphrase):
        charspace += 10
    if any(c in "!@#$%^&*_- " for c in passphrase):
        charspace += 12
    if any(ord(c) > 127 for c in passphrase):
        charspace += 32

    entropy = round(len(passphrase) * math.log2(max(charspace, 1)), 2)

    return jsonify(
        {
            "entropy_bits": entropy,
            "length": len(passphrase),
            "compliance": compliance(entropy, len(passphrase)),
        }
    )


@app.get("/")
def root() -> Any:
    return send_from_directory("static", "index.html")


@app.get("/manifest.webmanifest")
def manifest() -> Any:
    return send_from_directory("static", "manifest.webmanifest")


@app.get("/service-worker.js")
def service_worker() -> Any:
    return send_from_directory("static", "service-worker.js")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
