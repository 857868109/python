import pyttsx3
import os
from typing import Optional, List


class TextToSpeech:
    def __init__(self):
        self.engine = pyttsx3.init()
        self._init_properties()

    def _init_properties(self):
        voices = self.engine.getProperty('voices')
        self.engine.setProperty('voice', voices[0].id)
        self.engine.setProperty('rate', 150)
        self.engine.setProperty('volume', 1.0)

    def get_voices(self) -> List[dict]:
        voices = self.engine.getProperty('voices')
        return [{'id': voice.id, 'name': voice.name, 'lang': voice.language} for voice in voices]

    def set_voice(self, voice_id: str):
        self.engine.setProperty('voice', voice_id)

    def set_rate(self, rate: int):
        self.engine.setProperty('rate', rate)

    def set_volume(self, volume: float):
        self.engine.setProperty('volume', volume)

    def speak(self, text: str):
        self.engine.say(text)
        self.engine.runAndWait()

    def save_to_mp3(self, text: str, output_path: str) -> bool:
        try:
            output_dir = os.path.dirname(output_path)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir)

            self.engine.save_to_file(text, output_path)
            self.engine.runAndWait()
            return True
        except Exception as e:
            print(f"Error saving MP3: {e}")
            return False

    def get_current_rate(self) -> int:
        return self.engine.getProperty('rate')

    def get_current_volume(self) -> float:
        return self.engine.getProperty('volume')