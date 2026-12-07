import time, requests

def get_token(token_url):
    # Mock token endpoint - client credentials
    r = requests.post(token_url, data={"grant_type": "client_credentials"})
    if r.status_code == 200:
        return r.json().get("access_token")
    return "dummy-token"

def fetch_all(url, api_key=None, token_url=None):
    all_data = []
    page = 1
    token = get_token(token_url) if token_url else None
    while True:
        headers = {}
        if api_key:
            headers["X-API-Key"] = api_key
        if token:
            headers["Authorization"] = f"Bearer {token}"
        r = requests.get(f"{url}?page={page}&per_page=5", headers=headers)
        if r.status_code == 401 and token_url:
            token = get_token(token_url)  # refresh token on 401
            continue
        r.raise_for_status()
        if r.headers.get("X-RateLimit-Remaining") == "0":
            time.sleep(1)  # sleep when rate limit hit
        body = r.json()
        data = body.get("data", body)
        if not data:
            break
        all_data.extend(data)
        if len(data) < 5:
            break
        page += 1
    return all_data