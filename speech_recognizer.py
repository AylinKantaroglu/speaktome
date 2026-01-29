import speech_recognition as sr


class SpeechRecognizer:
    def __init__(self):
        # Der Recognizer ist das "Ohr"
        self.recognizer = sr.Recognizer()
        # Einstellungen für bessere Erkennung
        self.recognizer.pause_threshold = 0.8 
        self.recognizer.dynamic_energy_threshold = True

    def listen_for_audio(self):
        """
        Öffnet das Mikrofon und nimmt Audio auf.
        """
        with sr.Microphone() as source:
            print("Höre zu...")
            # Passt sich an Umgebungsgeräusche an
            self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
            try:
                # Nimmt auf, bis eine Pause entsteht
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                return audio
            except sr.WaitTimeoutError:
                print("Niemand hat etwas gesagt.")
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