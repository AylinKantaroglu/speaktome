import re

import openai as chatgpt
import constants
import speech_recognizer
import spotify_player
from configs.config import Config


class Voxi:
    def __init__(self):
        self.api_key = Config.open_ai_api_keys
        chatgpt.api_key = self.api_key
        self.speech_recognizer = speech_recognizer.SpeechRecognizer()
        self.spotify_player = spotify_player.SpotifyPlayer()

    def check_for_hey_voxi(self, status_callback):
        try:
            audio = self.speech_recognizer.listen_for_audio()
            if audio is None:
                status_callback("Voxi: Ich konnte nichts aufnehmen. Bitte prüfe dein Mikrofon.")
                return

            audio_to_text = self.speech_recognizer.recognizer.recognize_google(
                audio, language="de-DE"
            )
            if any(name in audio_to_text.lower() for name in constants.NAMES):
                status_callback("Voxi: Ja? Stell deine Frage!")
                question_audio = self.speech_recognizer.listen_for_audio()
                self.respond_to_question(question_audio, status_callback)
            else:
                self.respond_to_question(audio, status_callback, question=audio_to_text)
        except Exception as error:
            status_callback(f"Fehler: {error}")

    def respond_to_question(self, audio_file, status_callback, question=None):
        if question is None:
            question = self.speech_recognizer.convert_speech_to_text(audio_file)
        status_callback(f"Frage: {question}")
        if not question or question.startswith(
            ("Voxi konnte dich nicht verstehen.", "Fehler bei der Verbindung:")
        ):
            return

        command = re.sub(r"[^\w\s]", " ", question.lower())
        command = " ".join(command.split())

        if re.search(r"\b(pause|pausier\w*|stop|stopp|halte an)\b", command):
            self.spotify_player.pause_spotify()
            status_callback("Voxi: Spotify pausiert.")
        elif re.search(r"\b(nächste\w*|nächster\w*|skip|überspring\w*)\b", command):
            self.spotify_player.skip_spotify()
            status_callback("Voxi: Nächster Titel.")
        elif re.search(r"\b(zurück|vorherige\w*|voriger\w*)\b", command):
            self.spotify_player.back_spotify()
            status_callback("Voxi: Vorheriger Titel.")
        else:
            playlist_match = re.search(
                r"\b(?:spiel(?:e)?|starte|öffne)?\s*(?:meine\s+)?playlist"
                r"(?:\s+mit)?(?:\s+(.+))?$",
                command,
            )
            album_match = re.search(
                r"\b(?:spiel(?:e)?|starte)\s+album\s+(.+)$", command
            )
            song_match = re.search(
                r"\b(?:spiel(?:e)?|starte)\s+(?:(?:den|das)\s+)?"
                r"(?:(?:song|lied|titel)\s+)?(.+)$",
                command,
            )

            if playlist_match:
                playlist_name = playlist_match.group(1)
                if playlist_name:
                    self.spotify_player.play_playlist_by_name(playlist_name)
                    status_callback(f"Voxi: Playlist '{playlist_name}' wird abgespielt.")
                else:
                    status_callback("Voxi: Nenne bitte den Namen der Playlist.")
            elif album_match:
                album_name = album_match.group(1)
                self.spotify_player.play_album_by_name(album_name)
                status_callback(f"Voxi: Album '{album_name}' wird abgespielt.")
            elif re.fullmatch(
                r"(?:spotify\s+)?(?:weiter|fortsetzen|start\w*|abspielen)"
                r"|start\w*\s+spotify"
                r"|spiel(?:e)?\s+weiter|mach\s+weiter|setz(?:e)?\s+fort",
                command,
            ):
                self.spotify_player.start_spotify()
                status_callback("Voxi: Spotify läuft weiter.")
            elif song_match:
                song_name = song_match.group(1)
                self.spotify_player.search_and_play_song(song_name)
                status_callback(f"Voxi: Suche '{song_name}' auf Spotify.")
            else:
                response = self.generate_response(question)
                status_callback(f"Voxi: {response}")
                self.speak(response)

    def generate_response(self, prompt):
        completion = chatgpt.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
        )
        return completion.choices[0].message.content

    def speak(self, text):
        print(f"Spreche: {text}")
