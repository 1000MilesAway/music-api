import requests

storefront = "RU"
url = f"https://api.music.apple.com/v1/catalog/{storefront}/search"

data = {"term": "james+br"}
headers = {'Authorization': f'Bearer ***REMOVED***'}


def generate_token():
    headers = {
        "alg": "ES256",
        "kid": KEY_ID
    }
    
    payload = {
        "iss": TEAM_ID,
        "iat": int(time.time()),
        "exp": int(time.time()) + 3600  # 1 hour expiration
    }
    
    token = jwt.encode(payload, PRIVATE_KEY, algorithm="ES256", headers=headers)
    return token

def search_apple_music(term, country="us", limit=5, types="songs"):
    # token = generate_token()
    token = "***REMOVED***"
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    params = {
        "term": term,
        "limit": limit,
        "types": types,
        "country": country
    }
    
    url = "https://api.music.apple.com/v1/catalog/{country}/search".format(country=country)
    
    response = requests.get(url, headers=headers, params=params)
    
    if response.status_code == 200:
        return response.json()
    else:
        raise Exception(f"Error {response.status_code}: {response.text}")

# Example usage
results = search_apple_music("The Weeknd", limit=3)
print(results)
resp = requests.get(url, headers=headers, data=data)

print(resp)