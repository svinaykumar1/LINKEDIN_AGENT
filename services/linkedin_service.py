"""
LinkedIn Posting Service — posts content directly to LinkedIn.
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

LINKEDIN_API = "https://api.linkedin.com/v2"


def get_profile_id(access_token: str) -> str:
    """Get the authenticated user's LinkedIn profile ID."""
    resp = requests.get(
        f"{LINKEDIN_API}/userinfo",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    resp.raise_for_status()
    return resp.json().get("sub")  # This is your person URN

def upload_image_to_linkedin(image_path: str, access_token: str, profile_id: str) -> str:
    """Upload image to LinkedIn and return the asset URN."""
    
    # Step 1: Register upload
    register_resp = requests.post(
        f"{LINKEDIN_API}/assets?action=registerUpload",
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        },
        json={
            "registerUploadRequest": {
                "recipes": ["urn:li:digitalmediaRecipe:feedshare-image"],
                "owner": f"urn:li:person:{profile_id}",
                "serviceRelationships": [{
                    "relationshipType": "OWNER",
                    "identifier": "urn:li:userGeneratedContent"
                }]
            }
        }
    )
    upload_data   = register_resp.json()
    upload_url    = upload_data["value"]["uploadMechanism"]["com.linkedin.digitalmedia.uploading.MediaUploadHttpRequest"]["uploadUrl"]
    asset_urn     = upload_data["value"]["asset"]

    # Step 2: Upload the image bytes
    with open(image_path, "rb") as f:
        requests.put(upload_url, data=f.read(),
                     headers={"Authorization": f"Bearer {access_token}"})

    return asset_urn


def post_to_linkedin(post_text: str, access_token: str = None) -> dict:
    """
    Post content to LinkedIn as the authenticated user.
    Returns: { success, post_id, url, error }
    """
    token = access_token or os.getenv("LINKEDIN_ACCESS_TOKEN")
    if not token:
        return {"success": False, "error": "No access token found"}

    try:
        # Get profile ID
        profile_id = get_profile_id(token)

        # Create the post
        payload = {
            "author": f"urn:li:person:{profile_id}",
            "lifecycleState": "PUBLISHED",
            "specificContent": {
                "com.linkedin.ugc.ShareContent": {
                    "shareCommentary": {
                        "text": post_text
                    },
                    "shareMediaCategory": "NONE",
                }
            },
            "visibility": {
                "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
            },
        }

        resp = requests.post(
            f"{LINKEDIN_API}/ugcPosts",
            headers={
                "Authorization":  f"Bearer {token}",
                "Content-Type":   "application/json",
                "X-Restli-Protocol-Version": "2.0.0",
            },
            json=payload,
        )
        resp.raise_for_status()

        post_id = resp.headers.get("x-restli-id", "")
        return {
            "success":  True,
            "post_id":  post_id,
            "url":      f"https://www.linkedin.com/feed/update/{post_id}",
        }

    except Exception as e:
        return {"success": False, "error": str(e)}
    
def post_to_linkedin_with_image(
    post_text: str,
    image_path: str = None,
    access_token: str = None,
) -> dict:
    """Post text + optional image to LinkedIn."""
    token = access_token or os.getenv("LINKEDIN_ACCESS_TOKEN")
    if not token:
        return {"success": False, "error": "No access token"}

    try:
        profile_id = get_profile_id(token)

        # Upload image if provided
        media_content = []
        if image_path and os.path.exists(image_path):
            asset_urn = upload_image_to_linkedin(image_path, token, profile_id)
            media_content = [{
                "status": "READY",
                "description": {"text": "Generated visual"},
                "media": asset_urn,
                "title": {"text": "AI Generated Diagram"},
            }]

        payload = {
            "author": f"urn:li:person:{profile_id}",
            "lifecycleState": "PUBLISHED",
            "specificContent": {
                "com.linkedin.ugc.ShareContent": {
                    "shareCommentary": {"text": post_text},
                    "shareMediaCategory": "IMAGE" if media_content else "NONE",
                    "media": media_content,
                }
            },
            "visibility": {
                "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
            },
        }

        resp = requests.post(
            f"{LINKEDIN_API}/ugcPosts",
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type":  "application/json",
                "X-Restli-Protocol-Version": "2.0.0",
            },
            json=payload,
        )
        resp.raise_for_status()
        post_id = resp.headers.get("x-restli-id", "")
        return {
            "success": True,
            "post_id": post_id,
            "url": f"https://www.linkedin.com/feed/update/{post_id}",
        }

    except Exception as e:
        return {"success": False, "error": str(e)}