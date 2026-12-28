import spotipy
from spotipy.oauth2 import SpotifyOAuth

from configs.config import Config


class SpotifyPlayer:
    def __init__(self):
        self.username = Config.spotify_username
        self.client_id = Config.spotify_client_id
        self.client_secret = Config.spotify_client_secret
        self.redirect_uri = Config.redirect_uri
        self.oauth_object = SpotifyOAuth(
            self.client_id,
            self.client_secret,
            self.redirect_uri,
            scope=(
                "user-read-private user-read-playback-state user-modify-playback-state "
                "playlist-read-private playlist-read-collaborative"
            ),
        )
        self.spotify_object = spotipy.Spotify(auth_manager=self.oauth_object)

    def _device_id(self):
        devices = self.spotify_object.devices()["devices"]
        active_device = next((device for device in devices if device["is_active"]), None)
        device = active_device or next(iter(devices), None)
        if device is None:
            raise RuntimeError("Kein Spotify-Gerät verfügbar. Öffne Spotify auf einem Gerät.")
        return device["id"]

    def search_and_play_song(self, name: str):
        results = self.spotify_object.search(q=name, limit=1, type="track")
        tracks = results["tracks"]["items"]
        if not tracks:
            raise ValueError(f"Kein Spotify-Titel für '{name}' gefunden.")
        self.spotify_object.start_playback(
            device_id=self._device_id(), uris=[tracks[0]["uri"]]
        )

    def play_album_by_name(self, album_name):
        results = self.spotify_object.search(q=album_name, limit=1, type="album")
        albums = results["albums"]["items"]
        if not albums:
            raise ValueError(f"Kein Spotify-Album für '{album_name}' gefunden.")
        self.spotify_object.start_playback(
            device_id=self._device_id(), context_uri=albums[0]["uri"]
        )

    def play_playlist_by_name(self, playlist_name):
        playlists = []
        offset = 0
        while True:
            page = self.spotify_object.current_user_playlists(limit=50, offset=offset)
            playlists.extend(page["items"])
            offset += len(page["items"])
            if not page["items"] or offset >= page["total"]:
                break

        query = playlist_name.casefold()
        exact_matches = [
            playlist for playlist in playlists
            if playlist["name"].casefold() == query
        ]
        matches = exact_matches or [
            playlist for playlist in playlists
            if query in playlist["name"].casefold()
        ]
        if not matches:
            raise ValueError(f"Keine Playlist mit dem Namen '{playlist_name}' gefunden.")
        if len(matches) > 1:
            raise ValueError(
                f"Mehrere Playlists passen zu '{playlist_name}'. Bitte nenne den genauen Namen."
            )
        self.spotify_object.start_playback(
            device_id=self._device_id(), context_uri=matches[0]["uri"]
        )

    def pause_spotify(self):
        self.spotify_object.pause_playback(device_id=self._device_id())

    def start_spotify(self):
        self.spotify_object.start_playback(device_id=self._device_id())

    def skip_spotify(self):
        self.spotify_object.next_track(device_id=self._device_id())

    def back_spotify(self):
        self.spotify_object.previous_track(device_id=self._device_id())

    def volume_spotify(self, new_volume):
        if not 0 <= new_volume <= 100:
            raise ValueError("Die Lautstärke muss zwischen 0 und 100 liegen.")
        self.spotify_object.volume(new_volume, device_id=self._device_id())
