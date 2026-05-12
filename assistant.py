import json
import os
from pathlib import Path

import pyperclip
from openai import OpenAI

from actions import run_action


class PokerBearAssistant:
    def __init__(self, config_path: str = "config.json") -> None:
        self.config = json.loads(Path(config_path).read_text(encoding="utf-8"))
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def maybe_read_clipboard(self) -> str:
        if self.config.get("enable_clipboard_read", False):
            try:
                return pyperclip.paste()
            except Exception:
                return ""
        return ""

    def chat(self, user_text: str) -> str:
        clipboard = self.maybe_read_clipboard()
        system = (
            "You are PokerBear, a safe desktop assistant. "
            "Never suggest malicious behavior."
        )
        context = f"Clipboard (if enabled): {clipboard[:1000]}"

        resp = self.client.chat.completions.create(
            model=self.config.get("model", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": system},
                {"role": "system", "content": context},
                {"role": "user", "content": user_text},
            ],
            temperature=0.4,
        )
        text = resp.choices[0].message.content or ""

        if user_text.startswith("/action "):
            action_name = user_text.replace("/action ", "", 1).strip()
            return run_action(action_name)
        return text
