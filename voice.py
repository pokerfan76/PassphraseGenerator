import pyttsx3


class VoiceEngine:
    def __init__(self) -> None:
        self.engine = pyttsx3.init()

    def speak(self, text: str) -> None:
        self.engine.say(text)
        self.engine.runAndWait()

    def transcribe_once(self) -> str:
        """
        Placeholder for speech-to-text.
        Replace with faster-whisper or Windows Speech SDK integration.
        """
        return ""
