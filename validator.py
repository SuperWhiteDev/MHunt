import re
from rapidfuzz import fuzz

from console import print_colored
    

def normalize(text: str) -> str:
    text = text.lower()
    text = re.sub(r"\(.*?\)|\[.*?\]", "", text)
    return re.sub(r"\s+", " ", text).strip()

def compare_titles(req_title: str, resp_title: str) -> bool:
    req_norm = normalize(req_title)
    resp_norm = normalize(resp_title)
    
    if req_norm == resp_norm:
        return True
    
    if fuzz.ratio(req_norm, resp_norm) >= 85:
        return True
    return False

def compare_artists(req_artists: str, resp_artists: list) -> bool:
    req_list = re.split(r"[,&/]| ft\.| feat\.| featuring ", req_artists, flags=re.I)
    req_list = [normalize(a) for a in req_list if a.strip()]
    resp_list = [normalize(a) for a in resp_artists]

    for ra in req_list:
        for rb in resp_list:
            if fuzz.ratio(ra, rb) >= 85:
                return True
    return False

def validate(req_title : str, req_artists_names : str, resp_title : str, resp_artist_names : str) -> bool:
    res = compare_titles(req_title, resp_title) and compare_artists(req_artists_names, resp_artist_names)
    
    #if res:
    #    print_colored(f"Validating, {req_title=} == {resp_title=}. {req_artists_names=} == {resp_artist_names=}", color="GREEN")
    #else:
    #    print_colored(f"Validating, {req_title=} == {resp_title=}. {req_artists_names=} == {resp_artist_names=}", color="RED")
    return res
