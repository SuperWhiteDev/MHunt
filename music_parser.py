import requests
import os
from typing import Any, Optional, Literal
from urllib import parse as url_parse
from datetime import datetime
import io
import contextlib

from bs4 import BeautifulSoup

import mutagen
from mutagen.id3 import APIC, ID3, TIT2, TPE1, TALB, TDRC
import yt_dlp

from data_parser import Meta
from console import print_colored

class SearchResult:
    def __init__(self, tracks: list[dict], successful, service: str):
        self.successful = successful
        self.service = service
        self.total = len(tracks)
        self.tracks = tracks

    def get(self, index: int) -> dict:
        return self.tracks[index]

    def __iter__(self):
        return iter(self.tracks)
    def __str__(self):
        return f"Status: {"OK" if self.successful else "Failed"}\nService: {self.service}\nTracks count: {self.total}"

class MP3PartyNet:
    TRACK_URL = "https://mp3party.net/music/"
    DOWNLOAD_URL = "https://dl1.mp3party.net/online/"
    SEARCH_URL = "https://mp3party.net/search?q="

    def __init__(self, id: int = None):
        self.id = id
    
    def download(self, id: int = None) -> bytes:
        if self.id and not id:
            id = self.id

        response = requests.get(self.DOWNLOAD_URL + str(id) + ".mp3")

        response.raise_for_status()

        content = response.content

        return content       
    
    def get_title_and_artist(self, id: int = None) -> tuple[str]:
        if self.id and not id:
            id = self.id

        response = requests.get(self.TRACK_URL + str(id))

        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        description = soup.find("meta", property="og:description")

        if description:
            desc = description.get("content").split(" - ")
            artist = desc[0][8:].strip()
            title = desc[1][:desc[1].find("в mp3")].strip()

            return (artist, title)
        else:
            return None
        
    def search(self, artist: str = "", title: str = "") -> SearchResult:
        search = ""

        if artist:
            search += artist
        if title:
            if artist:
                search += " - "
            search += title
        
        url = self.SEARCH_URL + url_parse.quote(search)
        search_response = requests.get(url)

        search_response.raise_for_status()

        soup = BeautifulSoup(search_response.text, "html.parser")

        search_tracks = soup.find_all("div", class_="track song-item")

        tracks = []

        for track in search_tracks:
            track_info = track.find("div", class_="track__user-panel")

            artists = track_info.get("data-js-artist-name")
            artists = artists.replace(" & ", ", ").replace(" feat. ", ", ")

            title = track_info.get("data-js-song-title")
            

            tracks.append({
                "artist": artists,
                "title": title,
                "id": track.get("data-a-song-id").replace("song-", "")
            })

        return SearchResult(tracks, True if len(tracks) > 0 else False, str(self))
    def __str__(self):
        return "mp3party.net"
    
class Youtube:
    def __init__(self, type: Literal["mp3", "mp4"] = "mp3"):
        self.type = type

    def download(self, url: str) -> bytes | None:
        print("Downloading from youtube:", url)
        ydl_opts = {
            'noplaylist': True,
            'quiet': True,
            'outtmpl': '-',
            'format': 'bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
        }
        
        buffer = io.BytesIO()
        try:
            with open(os.devnull, 'wb') as f:
                with contextlib.redirect_stdout(f):
                    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                        ydl.download([url])

            temp_filename = "temp_audio_file"
            
            ydl_opts['outtmpl'] = temp_filename
            ydl_opts['quiet'] = True

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            
            with open(f"{temp_filename}.mp3", "rb") as f:
                audio_bytes = f.read()
            
            os.remove(f"{temp_filename}.mp3")
            
            return audio_bytes

        except Exception as e:
            print(f"Failed to download {self.type}: {e}")
            return None
        
    def get_title_and_artist(self, url: str) -> tuple[str]:
        ydl_opts = {
            'quiet': True,
            'extract_flat': True,
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                artist = info.get('uploader') or info.get('channel') or ""
                
                clip_title = info.get('title') or ""
                title_parts = clip_title.split(" - ")
                if title_parts == 1:
                    title = title_parts[0]
                else:
                    title = title_parts[1].replace("(Official Video)", "").replace("(Official Audio)", "")
                
                return (artist, title)
        except Exception as e:
            print(f"Failed to get information from url {url}. Error: {e}")
            return None
    def search(self, artist: str = "", title: str = "") -> SearchResult:
        search = ""

        if artist:
            search += artist
        if title:
            if artist:
                search += " - "
            search += title
        
        if self.type == "mp3":
            search += " Official Audio"
        elif self.type == "mp4":
            search += " Official Video"

        tracks = []

        ydl_opts = {
            'quiet': True,
            'extract_flat': True,
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Явно выполняем поиск с помощью ydl.extract_info()
                info = ydl.extract_info(f"ytsearch10:{search}", download=False)
                
                for entry in info.get('entries', []):
                    # Проверяем, что запись является видео
                    if entry.get('_type') == 'url' and 'url' in entry and 'title' in entry:
                        
                        # Используем имя пользователя для ключа 'artist'
                        uploader_name = entry.get('uploader') or entry.get('channel') or "Unknown"

                        # Оставляем логику для 'title' из вашего старого кода
                        track_title = entry['title']
                        if title and title in track_title:
                            track_title = title.capitalize()

                        tracks.append({
                            "artist": uploader_name.strip(),
                            "title": track_title.strip(),
                            "id": entry['url']
                        })
        except Exception as e:
            print(f"Error while searching on YouTube: {e}")

        return SearchResult(tracks, True if len(tracks) > 0 else False, str(self))
    def __str__(self):
        return "YouTube"
    
class MusicParser:
    DEFAULT_SERVICE = MP3PartyNet
    AVAILABLE_SERVICES = {"mp3party.net": MP3PartyNet, "youtube": Youtube}

    def __init__(self, title: str = "", artist: str = "", service: str = None):
        self.title = title
        self.artist = artist

        if service and service.lower() in self.AVAILABLE_SERVICES:
            self.service = self.AVAILABLE_SERVICES[service.lower()]()
            self.auto_pick_service = False
        else:
            self.service = self.DEFAULT_SERVICE()
            self.auto_pick_service = True
        
        self.search_results = None

        # Data such as mp3 track and .jpg image
        self.track = None
        self.cover_image = None

    def __select_another_service(self, picked_services: list):
        for service_name, service_class in self.AVAILABLE_SERVICES.items():
            if service_name not in picked_services:
                self.service = service_class()
                picked_services.append(service_name)
                return True

        return False

    def find(self) -> SearchResult:
        self.search_results = self.service.search(self.artist, self.title)

        if not self.search_results.successful:
            print("Switching the service.")
            picked_services = [str(self.service)]

            while True:
                if self.__select_another_service(picked_services):
                    self.search_results = self.service.search(self.artist, self.title)
                    if self.search_results.successful:
                        break
                    else:
                        continue
                else:
                    break
    
        return self.search_results
    
    def downalod_and_save_all(self, path_to: str) -> int:
        for track in self.search_results:
            self.artist = track["artist"]
            self.title = track["title"]
            if self.download_mp3(id=track["id"]):
                self.save_mp3(path_to, meta=track.get("meta"))
    
    def download_mp3(self, id: Any = None) -> bool:
        if not self.service:
            raise RuntimeError("You need to find some track first!")
        
        try:
            self.track = self.service.download(id)
        except Exception as e:
            print_colored(f"Failed to download from {str(self.service)} track {self.artist} - {self.title}. Error: {e}", color="YELLOW")
        else:
            try:
                info = self.service.get_title_and_artist(id)
                if info is not None:
                    if not self.artist:
                        self.artist = info[0]
                    if not self.title:
                        self.title = info[1]
            except Exception as e:
                print_colored(f"Failed to get information from {str(self.service)} about track {self.artist} - {self.title}. Error: {e}", color="YELLOW")
        if self.track:
            return True
        else:
            print_colored(f"Failed to download track: {self.title=}, {self.artist=}!", color="RED")
            return False
        
    def download_cover_img(self, url: str) -> bool:
        response = requests.get(url)

        response.raise_for_status()

        self.cover_image = { "type": response.headers.get("Content-Type"), "data": response.content }

        return True
    
    def save_mp3(self, path_to: str, file_name: Optional[str] = None, meta: Meta = None) -> bool:
        if not file_name:
            file_name = f"{self.artist.capitalize()} - {self.title.capitalize()}.mp3"
        if not self.track:
            raise RuntimeError("You need to download track first!")

        try:
            path_to_file = os.path.join(path_to, file_name)
            with open(path_to_file, "wb") as f:
                f.write(self.track)

            if meta:
                self.set_meta_for_mp3(path_to_file, meta)

            return True
        except Exception as e:
            print_colored(f"Failed to save track {file_name} to folder {path_to}. Error: {e}", color="RED")
            return False
    
    def get_cover_image(self) -> Optional[bytes]:
        if self.cover_image:
            return self.cover_image["data"]
        else:
            return None
    def get_cover_image_type(self) -> Optional[str]:
        if self.cover_image:
            return self.cover_image["type"]
        else:
            return None

    def set_meta_for_mp3(self, path: str, meta: Meta) -> None:
        try:
            audio = ID3(path)

            # Clear all old ID3 tags before writing new ones
            audio.delete()
            audio.save()

            # creating a new object for recording
            audio = ID3(path)
            
            audio.add(TIT2(encoding=3, text=meta.title))
            audio.add(TPE1(encoding=3, text=meta.artists_str))
            audio.add(TALB(encoding=3, text=meta.album_name))
            audio.add(TDRC(encoding=3, text=meta.release_date.strftime("%Y-%m-%d")))

            cover_image_url = meta.album_images[0].get("url")
            if cover_image_url:
                image_data = self.get_cover_image()
                if not image_data:
                    self.download_cover_img(cover_image_url)
                
                image_data = self.get_cover_image()
                if image_data:
                    mime_type = self.get_cover_image_type()

                    audio.add(
                        APIC(
                            encoding=3, # UTF-8
                            mime=mime_type,
                            type=3, # Front Cover
                            desc=u"Cover",
                            data=image_data
                        )
                    )
            
            # Saving all changes.
            audio.save(v2_version=3)    
        except Exception as e:
            print_colored(f"Failed to set metadata for {path}. Error: {e}", color="YELLOW")