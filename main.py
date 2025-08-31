import os
import argparse

from music_parser import MusicParser
from data_parser import MusicDataParser

from console import print_colored

MUSIC_FOLDER = "music"
COVERS_FOLDER = "cover_images"

def create_music_folder():
    os.makedirs(MUSIC_FOLDER, exist_ok=True)
    os.makedirs(COVERS_FOLDER, exist_ok=True)

def download_track(track: dict, service: str) -> None:
    mp = MusicParser(track["title"], track["artist"], service=service)

    if mp.download_mp3(id=track["id"]):
        mdp = MusicDataParser(track["title"], track["artist"])
        
        if not mdp.search():
            print_colored(f"Failed to find more information about track {mp.artist} - {mp.title}.", color="YELLOW")
            meta = None
        else:
            meta = mdp.get_meta()
            mp.title = meta.title
            mp.artist = meta.artists_str

        mp.title = mp.title.replace("\"", "").replace("'", "").replace("?", "")

        if mp.save_mp3(MUSIC_FOLDER, meta=meta):
            print_colored(f"Succusfully saved {mp.artist} - {mp.title} to {MUSIC_FOLDER} folder.", color="GREEN")
        if meta:
            cover_image = mp.get_cover_image()
            if not cover_image:
                mp.download_cover_img(meta.album_images[0].get("url"))
            
            cover_image = mp.get_cover_image()
            if cover_image:
                with open(os.path.join(COVERS_FOLDER, f"{mp.artist} - {mp.title}.jpg"), "wb") as f:
                    f.write(cover_image)
            else:
                print_colored(f"Failed to save cover image for {mp.artist} - {mp.title}!", color="RED")
    else:
        print_colored(f"Failed to download {mp.artist} - {mp.title}!", color="RED")

def main(): 
    parser = argparse.ArgumentParser(description="MHunt")
    parser.add_argument("--title", type=str, help="Track title")
    parser.add_argument("--artist", type=str, help="Track artist")
    parser.add_argument("--service", type=str, help=f"The resource from which the download will be made({", ".join(list(MusicParser.AVAILABLE_SERVICES.keys()))})")

    args = parser.parse_args()

    if not args.title:
        args.title = input("Enter track title: ")
    if not args.artist:
        args.artist = input("Enter artist name (or skip): ")
    if not args.service:
        args.service = input(f"Enter service({", ".join(list(MusicParser.AVAILABLE_SERVICES.keys()))}): ")

    create_music_folder()
    
    mp = MusicParser(args.title, args.artist, args.service)

    search_results = mp.find()
    if search_results.total > 0:
        print_colored(f"Succesfully founded {search_results.total}.", color="GREEN")
        
        if search_results.total > 1:
            if input("Download all founded tracks? [Y/n]: ").strip().lower() == "y":
                for track in search_results:
                    download_track(track, args.service)
            else:
                for i, track in enumerate(search_results):
                    print(f"{i+1}. {track["artist"]} - {track["title"]}.")

                try:
                    index = int(input("Choose one of these tracks to download(enter number): "))
                except ValueError:
                    index = -1

                if 0 < index < search_results.total+1:
                    download_track(search_results.get(index-1), args.service)
                else:
                    print_colored("Uncorrect track index!", color="RED")
        else:
            download_track(search_results.get(0), args.service)
    else:
        print_colored(f"Failed to found any track!", color="RED")

if __name__ == "__main__":
    main()