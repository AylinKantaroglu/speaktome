import unittest

import spotify_player
import voxi


class FakeSpeechRecognizer:
    def __init__(self, question):
        self.question = question

    def convert_speech_to_text(self, audio):
        return self.question


class FakeWakeWordRecognizer:
    def recognize_google(self, audio, language):
        return "Spiele meine Playlist Fokus"


class FakeSpotifyPlayer:
    def __init__(self):
        self.calls = []

    def __getattr__(self, name):
        if name.endswith("_spotify") or name.startswith(("play_", "search_")):
            return lambda *args: self.calls.append((name, args))
        raise AttributeError(name)


def make_voxi(question):
    assistant = voxi.Voxi.__new__(voxi.Voxi)
    assistant.speech_recognizer = FakeSpeechRecognizer(question)
    assistant.spotify_player = FakeSpotifyPlayer()
    return assistant


class VoxiCommandTests(unittest.TestCase):
    def test_playlist_voice_command_plays_named_playlist(self):
        for question in (
            "Spiele meine Playlist Fokus",
            "Starte Playlist Fokus",
        ):
            with self.subTest(question=question):
                assistant = make_voxi(question)

                assistant.respond_to_question(None, lambda status: None)

                self.assertEqual(
                    assistant.spotify_player.calls,
                    [("play_playlist_by_name", ("fokus",))],
                )

    def test_button_command_does_not_require_wake_word(self):
        assistant = make_voxi("unused")
        assistant.speech_recognizer.listen_for_audio = lambda: object()
        assistant.speech_recognizer.recognizer = FakeWakeWordRecognizer()

        assistant.check_for_hey_voxi(lambda status: None)

        self.assertEqual(
            assistant.spotify_player.calls,
            [("play_playlist_by_name", ("fokus",))],
        )

    def test_playback_voice_commands(self):
        cases = [
            ("Nächster Titel", ("skip_spotify", ())),
            ("Gehe einen Titel zurück", ("back_spotify", ())),
            ("Spotify bitte pausieren", ("pause_spotify", ())),
            ("Spiel weiter", ("start_spotify", ())),
        ]

        for question, expected_call in cases:
            with self.subTest(question=question):
                assistant = make_voxi(question)

                assistant.respond_to_question(None, lambda status: None)

                self.assertEqual(assistant.spotify_player.calls, [expected_call])

    def test_playlist_playback_uses_matching_playlist_and_active_device(self):
        player = spotify_player.SpotifyPlayer.__new__(spotify_player.SpotifyPlayer)

        class FakeSpotify:
            def current_user_playlists(self, limit, offset):
                return {
                    "items": [
                        {"name": "Fokus", "uri": "spotify:playlist:fokus"},
                        {"name": "Fokus alt", "uri": "spotify:playlist:alt"},
                    ],
                    "total": 2,
                }

            def devices(self):
                return {
                    "devices": [
                        {"id": "speaker", "is_active": False},
                        {"id": "phone", "is_active": True},
                    ]
                }

            def start_playback(self, **kwargs):
                self.playback = kwargs

        player.spotify_object = FakeSpotify()
        player.play_playlist_by_name("Fokus")

        self.assertEqual(
            player.spotify_object.playback,
            {
                "device_id": "phone",
                "context_uri": "spotify:playlist:fokus",
            },
        )
