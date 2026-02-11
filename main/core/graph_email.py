"""
Microsoft Graph API Email Utility
Sends emails via Microsoft 365 using client credentials flow.
"""
import requests
import msal
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

_token_cache = {}


def get_access_token():
    """Get MS Graph API access token using client credentials"""
    cache_key = 'ms_graph_token'
    if cache_key in _token_cache:
        token = _token_cache[cache_key]
        # MSAL handles token refresh internally, but we cache the result
        if token:
            return token

    app = msal.ConfidentialClientApplication(
        settings.MS_CLIENT_ID,
        authority=f"https://login.microsoftonline.com/{settings.MS_TENANT_ID}",
        client_credential=settings.MS_CLIENT_SECRET,
    )

    result = app.acquire_token_for_client(scopes=["https://graph.microsoft.com/.default"])

    if "access_token" in result:
        _token_cache[cache_key] = result["access_token"]
        return result["access_token"]
    else:
        error = result.get("error_description", result.get("error", "Unknown error"))
        logger.error(f"[MS Graph] Failed to get token: {error}")
        raise Exception(f"MS Graph token error: {error}")


def send_email_via_graph(sender_email, recipient_email, subject, html_body, cc_list=None, attachments=None):
    """
    Send email via Microsoft Graph API.

    Args:
        sender_email: The sender's email (must be a valid mailbox in your tenant)
        recipient_email: Recipient email address (string or list)
        subject: Email subject
        html_body: HTML content of the email
        cc_list: Optional list of CC email addresses
        attachments: Optional list of dicts with keys: name, content_bytes, content_type
                     e.g. [{'name': 'file.pdf', 'content_bytes': b'...', 'content_type': 'application/pdf'}]
    """
    if not settings.MS_EMAIL_CONFIGURED:
        logger.warning("[MS Graph] Email not configured - MS_TENANT_ID, MS_CLIENT_ID, or MS_CLIENT_SECRET missing")
        return False

    token = get_access_token()

    # Support single or multiple recipients
    if isinstance(recipient_email, str):
        recipients = [recipient_email]
    else:
        recipients = recipient_email

    to_recipients = [{"emailAddress": {"address": email}} for email in recipients]

    message = {
        "message": {
            "subject": subject,
            "body": {
                "contentType": "HTML",
                "content": html_body,
            },
            "toRecipients": to_recipients,
        },
        "saveToSentItems": "true",
    }

    if cc_list:
        message["message"]["ccRecipients"] = [
            {"emailAddress": {"address": email}} for email in cc_list
        ]

    if attachments:
        import base64
        message["message"]["attachments"] = []
        for att in attachments:
            message["message"]["attachments"].append({
                "@odata.type": "#microsoft.graph.fileAttachment",
                "name": att["name"],
                "contentType": att.get("content_type", "application/octet-stream"),
                "contentBytes": base64.b64encode(att["content_bytes"]).decode("utf-8"),
            })

    url = f"https://graph.microsoft.com/v1.0/users/{sender_email}/sendMail"

    response = requests.post(
        url,
        json=message,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        timeout=30,
    )

    if response.status_code == 202:
        logger.info(f"[MS Graph] Email sent: {sender_email} -> {recipients} | Subject: {subject}")
        print(f"[MS Graph] Email sent successfully: {sender_email} -> {recipients}")
        return True
    else:
        error_text = response.text
        logger.error(f"[MS Graph] Failed to send email: {response.status_code} - {error_text}")
        print(f"[MS Graph] FAILED: {response.status_code} - {error_text}")
        return False
