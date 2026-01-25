import os
from dotenv import load_dotenv, find_dotenv
from dataclasses import dataclass

load_dotenv(find_dotenv())
@dataclass(frozen=True)
class Config:
    """
    Class for configs
    """
    
    open_ai_api_keys: str = os.getenv('OPENAI_API_KEY')
    spotify_username: str = os.getenv('SPOTIFY_USERNAME')
    spotify_client_id: str = os.getenv('SPOTIFY_CLIENT_ID')
    spotify_client_secret: str = os.getenv('SPOTIFY_CLIENT_SECRET')
    redirect_uri: str = os.getenv('REDIRECT_URI')
    