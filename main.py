import customtkinter as ctk

from assistant import PokerBearAssistant
from voice import VoiceEngine


class App(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self.title("PokerBear Assistant")
        self.geometry("700x500")

        self.assistant = PokerBearAssistant()
        self.voice = VoiceEngine()

        self.output = ctk.CTkTextbox(self, width=660, height=360)
        self.output.pack(padx=20, pady=(20, 10))

        self.entry = ctk.CTkEntry(self, width=520)
        self.entry.pack(side="left", padx=(20, 10), pady=10)

        send_btn = ctk.CTkButton(self, text="Send", command=self.on_send)
        send_btn.pack(side="left", padx=10, pady=10)

        speak_btn = ctk.CTkButton(self, text="Speak reply", command=self.on_speak)
        speak_btn.pack(side="left", padx=10, pady=10)

    def on_send(self) -> None:
        text = self.entry.get().strip()
        if not text:
            return
        self.output.insert("end", f"You: {text}\n")
        reply = self.assistant.chat(text)
        self.output.insert("end", f"PokerBear: {reply}\n\n")
        self.entry.delete(0, "end")

    def on_speak(self) -> None:
        content = self.output.get("1.0", "end").strip().splitlines()
        if not content:
            return
        self.voice.speak(content[-1])


if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    app = App()
    app.mainloop()
