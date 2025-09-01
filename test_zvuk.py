import requests
import json

url = "https://zvuk.com/api/v1/graphql"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:142.0) Gecko/20100101 Firefox/142.0",
    "Accept": "application/graphql-response+json, application/json",
    # "Accept-Language": "ru-RU,ru;q=0.8,en-US;q=0.5,en;q=0.3",
    # "Accept-Encoding": "gzip, deflate, br, zstd",
    # "Referer": "https://zvuk.com/search?query=Tame%20Impala",
    # "baggage": "sentry-environment=prod,sentry-release=v3.3.2,sentry-public_key=7ae636c5bc59b269cc1a5ba0069124c0,sentry-trace_id=61bdcad22d578e6beb201fb3e27294ae,sentry-transaction=HTTP%20POST,sentry-sampled=true",
    # "content-type": "application/json",
    # "sentry-trace": "61bdcad22d578e6beb201fb3e27294ae-5fe403fd3cf93950-1",
    # "traceparent": "00-61bdcad22d578e6beb201fb3e27294ae-5fe403fd3cf93950-01",
    # "x-app-name": "web-zvuk-service-desktop-app",
    "x-auth-token": "068b17f0bd6f47a88000c5662eaf93b4",
    # "Origin": "https://zvuk.com",
    # "Connection": "keep-alive",
    # "Cookie": "spid=1755855736147_dd61757a0bc3fb2dbdde77dd4b602ce9_cdug2fwwvskdfxcm; spsc=1756465647578_83fede4060022a06c0e172a647985aad_.F0tyz1BVwhj3hGU-dObrsyU8agFTFyk-MXJuT6SSaZ16XiqCxRLm07s7kxMHiftZ; session_id=yyBaQshjQb; device_id=c2034d6e-794e-40c2-a9bf-dd1cc0022ca4; user_id=1134877223; adtech_uid=32af7329-08a4-4221-9466-b1678ed9676f%3Azvuk.com; top100_id=t1.7736356.1125993434.1755855737933; t3_sid_7736356=s1.1533172777.1756462828897.1756465662418.3.32.3.1..; auth=068b17f0bd6f47a88000c5662eaf93b4; al_s=true; auth_type=v1; al_le=1756460767734; isBffProxy=true; isBffCache=true; isBffRedis=true; sa_subscription=YWJvYmEgaW4gYW5vdGhlciBjYXN0bGU=; ip=90.189.209.13; country_code=RU; city_name=Novosibirsk; _sa=SA1.c4925bd9-15e9-4deb-b990-14a5db002e33.1756462834; wisource=10; uan=5; access_token=068b17f0bd6f47a88000c5662eaf93b4; refresh_token=068b17f0bd8127b680008a4db79191ab; uxs_uid=dc50c200-84c1-11f0-8a0c-0f8e0a6ed9df; _sas=SA1.c4925bd9-15e9-4deb-b990-14a5db002e33.1756462834.1756465646",
    # "Sec-Fetch-Dest": "empty",
    # "Sec-Fetch-Mode": "cors",
    # "Sec-Fetch-Site": "same-origin",
    # "Priority": "u=4",
    # "TE": "trailers"
}

data = {
    "query": "query getSearchAutocomplete($query: String!) { searchAutocomplete(limit: 5, query: $query) { content } }",
    "variables": {"query": "tame impala"},
    "operationName": "getSearchAutocomplete"
}

response = requests.post(url, headers=headers, json=data)

print("Status Code:", response.status_code)
html_content = response.text
file_path = "output.html"
with open(file_path, "w", encoding="utf-16") as file:
    file.write(html_content)
print("Response:", response.json())