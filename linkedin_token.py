# get_linkedin_token.py
import requests
import os
from dotenv import load_dotenv

load_dotenv()

CLIENT_ID     = os.getenv("LINKEDIN_CLIENT_ID")
CLIENT_SECRET = os.getenv("LINKEDIN_CLIENT_SECRET")
REDIRECT_URI  = "http://localhost:8080/callback"
SCOPE         = "openid profile w_member_social"

# Step 1: Print auth URL — open this in browser
auth_url = (
    f"https://www.linkedin.com/oauth/v2/authorization"
    f"?response_type=code"
    f"&client_id={CLIENT_ID}"
    f"&redirect_uri={REDIRECT_URI}"
    f"&scope={SCOPE}"
)
print(f"\nOpen this URL in your browser:\n{auth_url}\n")

# Step 2: Paste the 'code' from the redirect URL
code = input("Paste the 'code' from the redirect URL: ").strip()

# Step 3: Exchange code for token
resp = requests.post(
    "https://www.linkedin.com/oauth/v2/accessToken",
    data={
        "grant_type":    "authorization_code",
        "code":          code,
        "redirect_uri":  REDIRECT_URI,
        "client_id":     CLIENT_ID,
        "client_secret": CLIENT_SECRET,
    },
)
data = resp.json()
print(f"\nAccess Token:\n{data.get('access_token')}")
print(f"\nAdd this to your .env as LINKEDIN_ACCESS_TOKEN=...")