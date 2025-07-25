import requests
from urllib.parse import quote
import re

proxies = {
    "http": "http://127.0.0.1:2080",
    "https": "http://127.0.0.1:2080"
}

CLIENT_ID = "***REMOVED***"
CLIENT_SECRET = "***REMOVED***"

def get_access_token():
    """Get a fresh access token from Spotify"""
    AUTH_URL = "https://accounts.spotify.com/api/token"
    auth_response = requests.post(AUTH_URL, {
        'grant_type': 'client_credentials',
        'client_id': CLIENT_ID,
        'client_secret': CLIENT_SECRET,
    }, proxies=proxies)
    
    auth_response.raise_for_status()
    return auth_response.json()['access_token']

def get_track_info_from_url(track_url: str):
    """
    Extract track information (name, artist, album) from a Spotify track URL
    Returns a dictionary with track info or None if invalid URL/request fails
    """
    # Extract track ID from URL
    track_id = None
    if 'spotify.com/track/' in track_url:
        parts = track_url.split('spotify.com/track/')
        track_id = parts[1].split('?')[0].split('/')[0]
    elif 'spotify:track:' in track_url:
        track_id = track_url.split('spotify:track:')[1]
    
    if not track_id:
        return None
    
    headers = {
        'Authorization': f'Bearer {get_access_token()}'
    }
    
    try:
        resp = requests.get(
            url=f"https://api.spotify.com/v1/tracks/{track_id}",
            headers=headers,
            proxies=proxies
        )
        resp.raise_for_status()
        track_data = resp.json()
        
        return {
            'name': track_data['name'],
            'artists': [artist['name'] for artist in track_data['artists']],
            'album': track_data['album']['name'],
            'release_date': track_data['album']['release_date'],
            'duration_ms': track_data['duration_ms'],
            'popularity': track_data['popularity'],
            'url': track_data['external_urls']['spotify'],
            'uri': track_data['uri']
        }
        
    except requests.exceptions.RequestException as e:
        print(f"Error fetching track info: {e}")
        return None

def find_best_track_match(track: str, artist: str, album: str = None):
    """
    Search for a track and return the best match with details
    Returns a dictionary with track info or None if no match found
    """
    headers = {
        'Authorization': f'Bearer {get_access_token()}'
    }
    
    # Build the search query
    query_parts = []
    if track:
        query_parts.append(f"track:{quote(track)}")
    if artist:
        query_parts.append(f"artist:{quote(artist)}")
    if album:
        query_parts.append(f"album:{quote(album)}")
    
    query = "%20".join(query_parts)
    
    try:
        resp = requests.get(
            url=f"https://api.spotify.com/v1/search?q={query}&type=track&limit=5",
            headers=headers,
            proxies=proxies
        )
        resp.raise_for_status()
        data = resp.json()
        
        tracks = data.get('tracks', {}).get('items', [])
        if not tracks:
            return None
            
        # Find the best match by comparing artist and track name
        def match_score(t):
            score = 0
            # Check if artist name matches (case insensitive)
            if any(artist.lower() in a['name'].lower() for a in t['artists']):
                score += 1
            # Check if track name is similar
            if re.sub(r'[\.]', '', track.lower()) in re.sub(r'[\.]', '', t['name'].lower()):
            # if track.lower() in t['name'].lower():
                score += 1
            # If album was provided, check for album match
            if album and any(album.lower() in t['album']['name'].lower() for a in t['artists']):
                score += 1

            score += t['popularity'] * 0.01
            return score
            
        # Sort tracks by match score (highest first)
        best_match = max(tracks, key=match_score)
        
        return {
            'url': best_match['external_urls']['spotify'],
            'uri': best_match['uri'],
            'name': best_match['name'],
            'artists': [a['name'] for a in best_match['artists']],
            'album': best_match['album']['name'],
            'duration_ms': best_match['duration_ms'],
            'popularity': best_match['popularity']
        }
        
    except requests.exceptions.RequestException as e:
        print(f"Error searching tracks: {e}")
        return None

def search_tracks(track: str, artist: str):
    track_info = find_best_track_match(track, artist)
    if track_info:
        # print(f"Found track: {track_info['name']} by {', '.join(track_info['artists'])}")
        # print(f"Spotify URL: {track_info['url']}")
        return track_info["url"]
    else:
        return