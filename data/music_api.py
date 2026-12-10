import requests

def search_music(song_name):
    url = "https://itunes.apple.com/search"

    params = {
        "term": song_name,
        "entity": "song",
        "country": "IN",
        "limit": 10
    }

    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()

    return response.json().get("results", [])
