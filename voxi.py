# ... deine anderen Imports bleiben ...
import openai as chatgpt
import constants
from configs.config import Config
import speech_recognizer
import spotify_player


class Voxi: 
    def __init__(self):
        self.api_key = Config.open_ai_api_keys
        chatgpt.api_key = self.api_key # Wichtig: API Key setzen
        # self.engine = pyttsx3.init() # Auf Android deaktivieren
        self.speech_recognizer = speech_recognizer.SpeechRecognizer()
        self.spotify_player = spotify_player.SpotifyPlayer()

    def check_for_hey_voxi(self, status_callback):
        try:
            # Nutzt deinen vorhandenen speech_recognizer
            audio = self.speech_recognizer.listen_for_audio()
            audio_to_text = self.speech_recognizer.recognizer.recognize_google(audio, language="de-DE")

            if any(name in audio_to_text.lower() for name in constants.NAMES):
                status_callback("Voxi: Ja? Stell deine Frage!")
                self.respond_to_question(self.speech_recognizer.listen_for_audio(), status_callback)
            else:
                status_callback(f"Voxi: Du hast '{audio_to_text}' gesagt.")
        
        except Exception as e:
            status_callback(f"Fehler: {str(e)}")

    def respond_to_question(self, audio_file, status_callback):
        question = self.speech_recognizer.convert_speech_to_text(audio_file)
        status_callback(f"Frage: {question}")

        # Deine Spotify Logik (Pause, Weiter, etc.) bleibt genau so wie sie ist!
        if 'pause' in question.lower():
            self.spotify_player.pause_spotify()
        # ... (restliche elifs für Spotify) ...
        
        else:
            # ChatGPT Logik
            response = self.generate_response(question)
            status_callback(f"Voxi: {response}")
            self.speak(response)

    def generate_response(self, prompt):
        # Update auf das moderne GPT Modell
        completion = chatgpt.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}]
        )
        return completion.choices[0].message.content

    def speak(self, text):
        print(f"Spreche: {text}")
        # Auf Windows:
        # self.engine.say(text)
        # self.engine.runAndWait()
        # Auf Android wird hier später 'plyer.tts' stehen