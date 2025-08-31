import json
from typing import Optional
from datetime import datetime
import argparse

import spotipy
import lyricsgenius

from console import print_colored
from validator import normalize

class SpotifyDB:
    AUTH_DATA_FILE = "spotify_api.json"

    def __init__(self, title: str, artist: str):
        self.title = title
        self.artist = artist

        auth_data = self.get_auth_data()
        if auth_data:
            client_id = auth_data["client_id"]
            client_secret = auth_data["client_secret"]
        else:
            print_colored("\nSpotify DB.", color="BLUE")
            
            client_id = input("Enter your clinet ID: ")
            client_secret = input("Enter your client secret: ")

        if not client_id or not client_secret:
            raise RuntimeError("Uncorrect auth data for Spotify!")        

        self.spotify_api = spotipy.Spotify(
            auth_manager=spotipy.oauth2.SpotifyClientCredentials(
                client_id=client_id,
                client_secret=client_secret
            )
        )

        if self.is_authorized():
            if not auth_data:
                self.save_auth_date(client_id, client_secret)
        else:
            print_colored("Failed to log in to Spotify!", color="YELLOW")

    def save_auth_date(self, client_id: str, client_secret: str) -> None:
        with open(self.AUTH_DATA_FILE, "w", encoding="UTF-8") as f:
            json.dump({"client_id": client_id, "client_secret": client_secret}, f)

    def get_auth_data(self) -> dict:
        try:
            with open(self.AUTH_DATA_FILE, encoding="UTF-8") as f:
                data = json.load(f)
                if data and isinstance(data, dict):
                    return data
        except FileNotFoundError:
            pass
            
        return None
    
    def is_authorized(self) -> bool:
        try:
            with open(".cache", encoding="UTF-8") as f:
                cache_file = json.load(f)
        except FileNotFoundError:
            return True
        if cache_file["access_token"]:
            return True
        else:
            return False

    def search(self) -> dict:
        def unpack_results(search_results) -> dict:
            track = search_results["tracks"]["items"][0]
            
            #with open(f"{self.artist} - {self.title}.json", "w", encoding="UTF-8") as f:
            #    json.dump(track, f, indent=4)

            return {
                "title": track["name"], "artists": track["artists"], "album": track["album"],
                "album_name": track["album"]["name"], "album_images": track["album"]["images"],
                "release_date": track["album"]["release_date"], "popularity": track["popularity"],
                "explicit": track["explicit"], "duration": track["duration_ms"]
            }
        
        query = f"track:{self.title} artist:{self.artist}"

        search_results = self.spotify_api.search(query, 1, type="track")

        if search_results["tracks"]["items"]:
            return unpack_results(search_results)
        else:
            title = normalize(self.title)
            artist = self.artist.split(", ")[0]
            query = f"{title} {artist}"
            search_results = self.spotify_api.search(query, 1)
            
            #with open("data_2.json", "w") as f:
            #    json.dump(search_results["tracks"]["items"], f, indent=4)

            if search_results["tracks"]["items"]:
                return unpack_results(search_results)
            
        return None
    
    def __str__(self):
        return "Spotify"
    
class Genius:
    def __init__(self, title: str, artist: str):
        ...
    def __str__(self):
        return "Genius"
    
class Meta:
    def __init__(self, title: str, artists: str, album_name: str, album_images: list, release_date: str, popularity: int, has_explicit: bool, duration):
        self.title = title

        self.artists = artists
            
        self.artists_names = []
        for artist in artists:
            self.artists_names.append(artist["name"])

        self.artists_str = ", ".join(self.artists_names)

        self.album_name = album_name
        self.album_images = album_images
        
        try:
            self.release_date = datetime.strptime(release_date, "%Y-%m-%d")
        except ValueError:
            try:
                self.release_date = datetime.strptime(release_date, "%Y")
            except Exception:
                self.release_date = None

        self.popularity = popularity
        self.has_explicit = has_explicit
        self.duration_seconds = duration * 1000
    def __str__(self):
        return f"Title: {self.title}\nArtists: {self.artists_str}\nAlbum: {self.album_name}\nRelease_date: {self.release_date.strftime("%Y-%m-%d")}\nPopularity: {self.popularity}\nHas explicit: {"Yes" if self.has_explicit else "No"}"

class MusicDataParser:
    AVAILABLE_SERVICES = {"spotify": SpotifyDB, "genius": Genius}
    DEFAULT_SERVICE = SpotifyDB

    def __init__(self, title: str = "", artist: str = "", service: Optional[str] = None):
        self.title = title
        self.artist = artist

        if service and service.lower() in self.AVAILABLE_SERVICES:
            self.service = self.AVAILABLE_SERVICES[service.lower()]()
            self.auto_pick_service = False
        else:
            self.service = self.DEFAULT_SERVICE(self.title, self.artist)
            self.auto_pick_service = True
        
        self.search_results = None

    def search(self) -> bool:
        self.search_results = self.service.search()

        if self.search_results:
            return True
        else:
            return False
        
    def get_service_name(self) -> str:
        return str(self.service)
    
    def get_meta(self) -> Meta:
        if not self.search_results:
            raise RuntimeError(f"Failed to retrieve data from failed request. {self.artist} - {self.title}.")
        title = self.search_results["title"]

        meta = Meta(
                            title, self.search_results["artists"], self.search_results["album_name"],
                            self.search_results["album_images"], self.search_results["release_date"],
                            self.search_results["popularity"], self.search_results["explicit"], self.search_results["duration"]
        )
    
        return meta
    
def main():
    parser = argparse.ArgumentParser(description="MHunt Data parser")
    parser.add_argument("--title", type=str, help="Track title")
    parser.add_argument("--artist", type=str, help="Track artist")
    parser.add_argument("--service", type=str, help=f"The resource from which the download will be made({", ".join(list(MusicDataParser.AVAILABLE_SERVICES.keys()))})")

    args = parser.parse_args()

    if not args.title:
        args.title = input("Enter track title: ")
    if not args.artist:
        args.artist = input("Enter artist name (or skip): ")
    if not args.service:
        args.service = input(f"Enter service({", ".join(list(MusicDataParser.AVAILABLE_SERVICES.keys()))}): ")

    mdp = MusicDataParser(args.title, args.artist, args.service)
    if mdp.search():
        print_colored("Succesfully completed.", color="GREEN")
        print_colored(f"The data has been recieved from {mdp.get_service_name()}.", color="BLUE")
        print(mdp.get_meta())
    else:
        print_colored(f"Failed to find information about {mdp.artist} - {mdp.title}", color="RED")

if __name__ == "__main__":
    main()