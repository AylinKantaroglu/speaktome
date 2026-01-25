import spotipy
import sys
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.dirname(SCRIPT_DIR))

from configs.config import Config
from spotipy.oauth2 import SpotifyOAuth

class SpotifyPlayer:
    """
    Class SpotifyPlayer
    """

    def __init__(self):
        """
        Constructor using Spotify API and spotipy library
        """
        self.username = Config.spotify_username
        self.client_id = Config.spotify_client_id
        self.client_secret = Config.spotify_client_secret
        self.redirect_uri = Config.redirect_uri
        self.oauth_object = SpotifyOAuth(self.client_id, self.client_secret, self.redirect_uri, scope='user-read-private,user-read-playback-state,user-modify-playback-state')
        self.auth_manager = spotipy.Spotify(auth_manager=self.oauth_object)
        self.token_dict = self.oauth_object.get_access_token()
        self.token = self.token_dict['access_token']
        self.spotify_object = spotipy.Spotify(auth=self.token)
        self.user_name = self.spotify_object.current_user()

    def search_and_play_song(self, name: str):
        """
        Function to search given song
        :param name: Name of the song 
        """

        song = name
        song = song.replace(' ', '+')
        print(song)

        results = self.spotify_object.search(q=song, limit=1, type='track')
        track_uri = results['tracks']['items'][0]['uri']
        self.spotify_object.start_playback(uris=[track_uri])
    
    def play_album_by_name(self, album_name):
        
        results = self.spotify_object.search(q=album_name, limit=1, type='album')
        if 'albums' in results and 'items' in results['albums'] and len(results['albums']['items']) > 0:
            album_uri = results['albums']['items'][0]['uri']
            self.spotify_object.start_playback(context_uri=album_uri)

    def pause_spotify(self):
        try:
            devices = self.auth_manager.devices()
            for device in devices['devices']:
                self.auth_manager.pause_playback(device['id'])
        except Exception as e:
            print(f"Fehler beim pausieren von Spotify: {e}")

    def start_spotify(self):
        try:
            devices = self.auth_manager.devices()
            for device in devices['devices']:
                self.auth_manager.start_playback(device['id'])
        except Exception as e:
            print(f"Fehler beim fortsetzten {e}")

    def skip_spotify(self):
        try:
            devices = self.auth_manager.devices()
            for device in devices['devices']:
                self.auth_manager.next_track(device['id'])
        except Exception as e:
            print(f"Fehler beim Überspringen zum nächsten Titel: {e}")
    
    def back_spotify(self):
        try:
            devices = self.auth_manager.devices()
            for device in devices['devices']:
                if device['is_active']:
                    self.auth_manager.previous_track(device['id'])
        except Exception as e :
            print(f"Fehler beim zurückgehen zum vorherigen Titel:{e}")
    
    def volume_spotify(self, new_volume):
        try:
            devices = self.auth_manager.devices()
            for device in devices['devices']:
                current_volume = current_volume / 10
                self.auth_manager.volume(new_volume, device['id'])
        except Exception as e:
            print("Fehler beim Ändern der Laustärke: {e}")