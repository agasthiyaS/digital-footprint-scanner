
from app.models.scan_model import ScanHistory
import subprocess
import re
import requests


IMPORTANT_PLATFORMS = {
    "GitHub",
    "Reddit",
    "Instagram",
    "Twitter",
    "X",
    "LinkedIn",
    "GitLab",
    "HackerRank",
    "HackerOne",
    "Facebook",
    "Medium",
    "Pinterest",
    "YouTube",
    "Codechef",
    "Replit.com",
    "Behance",
    "Trello"
}

PLATFORM_SCORES = {
    "GitHub": 15,
    "LinkedIn": 20,
    "Instagram": 20,
    "Facebook": 20,
    "Twitter": 15,
    "Reddit": 10,
    "GitLab": 10,
    "HackerRank": 5,
    "HackerOne": 25,
    "Medium": 5,
    "Pinterest": 10,
    "YouTube": 15,
    "Codechef": 10,
    "Replit.com": 10,
    "Behance": 10,
    "Trello": 15
}



def check_instagram(username):

    url = f"https://www.instagram.com/{username}/"

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    try:

        response = requests.get(
            url,
            headers=headers
        )

        if response.status_code == 200:

            return {
                "platform": "Instagram",
                "url": url
            }

    except:
        pass

    return None

def check_linkedin(username):

    possible_urls = [

        f"https://www.linkedin.com/in/{username}",

        f"https://www.linkedin.com/company/{username}"
    ]

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    for url in possible_urls:

        try:

            response = requests.get(
                url,
                headers=headers
            )

            if response.status_code in [200, 403, 999]:

                return {
                    "platform": "LinkedIn",
                    "url": url
                }

        except:
            pass

    return None

def calculate_confidence(platform, username, email):

    score = 0

    email_name = email.split("@")[0].lower()

    username = username.lower()

    if username == email_name:

        score += 40

    elif username in email_name or email_name in username:

        score += 25

    if platform in ["Instagram", "LinkedIn"]:

        score += 30

    else:

        score += 20

    if score >= 70:

        return "High"

    elif score >= 40:

        return "Medium"

    return "Low"


def check_email_breach(email):

    breached_emails = {
        "john@gmail.com": [
            "LinkedIn",
            "Dropbox"
        ],

        "test@gmail.com": [
            "Adobe"
        ]
    }

    return breached_emails.get(email, [])


def perform_scan(username: str, email: str, db, user_id):

    command = f"sherlock {username}"

    result = subprocess.run(
        command,
        shell=True,
        capture_output=True,
        text=True
    )

    output = result.stdout

    matches = re.findall(
        r"\[\+\] (.*?): (https?://\S+)",
        output
    )

    platforms_found = []

    social_platforms = []
    developer_platforms = []
    professional_platforms = []

    for platform, url in matches:

        if platform in IMPORTANT_PLATFORMS:

            platforms_found.append({
                "platform": platform,
                "url": url,
                "confidence_level": calculate_confidence(
                    platform,
                    username,
                    email
                )
            })

            if platform in [
                "Instagram",
                "Facebook",
                "Twitter",
                "X",
                "Reddit",
                "Pinterest",
                "YouTube"
            ]:

                social_platforms.append(platform)

            if platform in [
                "GitHub",
                "GitLab",
                "HackerRank",
                "HackerOne",
                "Codechef",
                "Replit.com"
            ]:

                developer_platforms.append(platform)

            if platform in [
                "LinkedIn",
                "Medium",
                "Behance",
                "Trello"
            ]:

                professional_platforms.append(platform)

                instagram_result = check_instagram(username)

    if instagram_result:

        already_exists = any(
            site["platform"].lower() == "instagram"
            for site in platforms_found
        )

        if not already_exists:

            instagram_result["confidence_level"] = calculate_confidence(
                "Instagram",
                username,
                email
)

            platforms_found.append(instagram_result)

            social_platforms.append("Instagram")


        linkedin_result = check_linkedin(username)

    if linkedin_result:

        already_exists = any(
            site["platform"].lower() == "linkedin"
            for site in platforms_found
        )

        if not already_exists:

            linkedin_result["confidence_level"] = calculate_confidence(
                "LinkedIn",
                username,
                email
            )

            platforms_found.append(linkedin_result)

            professional_platforms.append("LinkedIn")

    risk_score = 0
    for site in platforms_found:

        platform = site["platform"]

        risk_score += PLATFORM_SCORES.get(platform, 5)

    breaches = check_email_breach(email)

    risk_score += len(breaches) * 20

    if risk_score >= 50:
        risk_level = "High"
        if len(breaches) > 0:
            exposure_message = (
                "Your digital exposure is high. "
                "Your username appears across multiple platforms "
                "and your email was found in public breaches."
        )

        else:

            exposure_message = (
                "Your digital exposure is high. "
                "Your username appears across multiple public platforms."
        )

    elif risk_score >= 20:

        risk_level = "Medium"

        exposure_message = (
            "Moderate exposure detected. "
            "Some accounts are publicly visible online."
        )

    else:

        risk_level = "Low"

        exposure_message = (
            "Low exposure detected. "
            "Minimal public information found."
        )

    recommendations = []

    if risk_level == "High":

        recommendations.append(
            "Avoid username reuse"
        )

        recommendations.append(
            "Enable two-factor authentication"
        )

        recommendations.append(
            "Change passwords for breached accounts"
        )

    elif risk_level == "Medium":

        recommendations.append(
            "Review public profiles"
        )

        recommendations.append(
            "Enable stronger privacy settings"
        )

    else:

        recommendations.append(
            "Maintain good security practices"
        )

    new_scan = ScanHistory(
        user_id=user_id,
        username=username,
        email=email,
        risk_score=risk_score,
        risk_level=risk_level
    )

    db.add(new_scan)

    db.commit()

    db.refresh(new_scan)

    return {

        "username": username,

        "email": email,

        "exposure_message": exposure_message,

        "summary": {

            "total_platforms_found": len(platforms_found),

            "total_breaches": len(breaches),

            "risk_score": risk_score,

            "risk_level": risk_level
        },

        "exposure_categories": {

            "social": social_platforms,

            "developer": developer_platforms,

            "professional": professional_platforms
        },

        "platforms_found": platforms_found,

        "breaches": breaches,

        "recommendations": recommendations
    }
