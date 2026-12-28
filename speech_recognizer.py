import speech_recognition as sr
import sounddevice as sd
import numpy as np


class SpeechRecognizer:
    def __init__(self):
        # Der Recognizer ist das "Ohr"
        self.recognizer = sr.Recognizer()
        # Einstellungen für bessere Erkennung
        self.recognizer.pause_threshold = 0.8
        self.recognizer.dynamic_energy_threshold = True

    def listen_for_audio(self, duration=5, sample_rate=16000):
        """
        Nimmt Audio über sounddevice auf (ohne PyAudio) und gibt
        ein SpeechRecognition-AudioData-Objekt zurück.
        """
        print("Höre zu...")
        try:
            # Nimmt 'duration' Sekunden als 16-Bit-Mono-Audio auf
            recording = sd.rec(
                int(duration * sample_rate),
                samplerate=sample_rate,
                channels=1,
                dtype='int16'
            )
            sd.wait()  # Wartet, bis die Aufnahme fertig ist

            # In das Format umwandeln, das SpeechRecognition erwartet
            audio = sr.AudioData(recording.tobytes(), sample_rate, 2)
            return audio
        except Exception as e:
            print(f"Fehler bei der Mikrofonaufnahme: {e}")
            return None

    def convert_speech_to_text(self, audio):
        """
        Wandelt das Audio-Objekt in Text um.
        """
        if audio is None:
            return ""

        try:
            # Nutzt die Google Web API (kostenlos und ohne Key)
            text = self.recognizer.recognize_google(audio, language="de-DE")
            return text
        except sr.UnknownValueError:
            return "Voxi konnte dich nicht verstehen."
        except sr.RequestError as e:
            return f"Fehler bei der Verbindung: {e}"