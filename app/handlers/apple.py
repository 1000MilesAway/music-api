import requests
import os

proxy = "http://127.0.0.1:2080"

os.environ['http_proxy'] = proxy
os.environ['HTTP_PROXY'] = proxy
os.environ['https_proxy'] = proxy
os.environ['HTTPS_PROXY'] = proxy

url = "https://api.music.apple.com/v1/catalog/us/search?types=songs,albums,artists&term=beach+bunny"

resp = requests.get(url=url, headers=headers)

print(resp)
#########################
### TO BE IMPLEMENTED ###
#########################