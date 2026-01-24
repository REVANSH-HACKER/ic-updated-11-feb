"""
Microsoft Graph API Email Service for IC Project
=================================================

This service uses Microsoft Graph API to send emails via official Microsoft 365 mailboxes.
Replaces Gmail SMTP with secure, compliant Microsoft email integration.

Requirements:
- Azure App Registration with Mail.Send permission
- Tenant ID, Client ID, Client Secret from Azure Portal
- Shared mailboxes configured in Microsoft 365

Usage:
    from core.services import email_service

    # Simple email
    email_service.send_email(
        to='recipient@example.com',
        subject='Test Subject',
        body='<p>Email content</p>',
        sender_type='system'
    )

    # With attachments
    email_service.send_email(
        to='recipient@example.com',
        subject='Report',
        body='<p>Please find attached report.</p>',
        sender_type='coordinator',
        attachments=[{'name': 'report.pdf', 'content': base64_content, 'type': 'application/pdf'}]
    )
"""

import logging
import json
import base64
from typing import Optional, List, Dict, Any, Union
from django.conf import settings

logger = logging.getLogger('email')


class MicrosoftEmailService:
    """
    Microsoft Graph API Email Service

    Handles all email sending through Microsoft 365 using Graph API.
    Supports multiple sender mailboxes and attachments.
    """

    # Microsoft Graph API endpoints
    GRAPH_API_ENDPOINT = 'https://graph.microsoft.com/v1.0'
    TOKEN_ENDPOINT = 'https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token'

    # Sender types mapping - add your official email addresses here
    SENDER_MAPPING = {
        'system': 'MS_SYSTEM_EMAIL',        # noreply@ichamber.org
        'ceo': 'MS_CEO_EMAIL',              # ceo@ichamber.org
        'coordinator': 'MS_COORDINATOR_EMAIL',  # coordinator@ichamber.org
        'support': 'MS_SUPPORT_EMAIL',      # support@ichamber.org
        'partners': 'MS_PARTNERS_EMAIL',    # partners@ichamber.org
        'events': 'MS_EVENTS_EMAIL',        # events@ichamber.org
    }

    def __init__(self):
        """Initialize the Microsoft Email Service"""
        self.tenant_id = getattr(settings, 'MS_TENANT_ID', None)
        self.client_id = getattr(settings, 'MS_CLIENT_ID', None)
        self.client_secret = getattr(settings, 'MS_CLIENT_SECRET', None)
        self._access_token = None
        self._token_expires_at = 0

        # Check if Microsoft Email is configured
        self.is_configured = all([
            self.tenant_id,
            self.client_id,
            self.client_secret
        ])

        if not self.is_configured:
            logger.warning(
                "Microsoft Email Service not configured. "
                "Set MS_TENANT_ID, MS_CLIENT_ID, MS_CLIENT_SECRET in environment."
            )

    def _get_access_token(self) -> Optional[str]:
        """
        Get access token from Microsoft Identity Platform
        Uses client credentials flow (application permissions)
        """
        import time

        # Return cached token if still valid
        if self._access_token and time.time() < self._token_expires_at - 60:
            return self._access_token

        try:
            import requests
        except ImportError:
            logger.error("requests library not installed")
            return None

        token_url = self.TOKEN_ENDPOINT.format(tenant_id=self.tenant_id)

        data = {
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'scope': 'https://graph.microsoft.com/.default',
            'grant_type': 'client_credentials'
        }

        try:
            response = requests.post(token_url, data=data, timeout=30)
            response.raise_for_status()

            token_data = response.json()
            self._access_token = token_data.get('access_token')
            expires_in = token_data.get('expires_in', 3600)
            self._token_expires_at = time.time() + expires_in

            logger.info("Successfully obtained Microsoft Graph API access token")
            return self._access_token

        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to get Microsoft access token: {e}")
            return None

    def _get_sender_email(self, sender_type: str = 'system') -> str:
        """
        Get sender email address based on sender type

        Args:
            sender_type: Type of sender (system, ceo, coordinator, support, etc.)

        Returns:
            Email address for the sender
        """
        env_var = self.SENDER_MAPPING.get(sender_type, 'MS_SYSTEM_EMAIL')
        email = getattr(settings, env_var, None)

        if not email:
            # Fallback to system email
            email = getattr(settings, 'MS_SYSTEM_EMAIL', None)

        if not email:
            logger.warning(f"No email configured for sender_type: {sender_type}")

        return email

    def send_email(
        self,
        to: Union[str, List[str]],
        subject: str,
        body: str,
        sender_type: str = 'system',
        cc: Optional[Union[str, List[str]]] = None,
        bcc: Optional[Union[str, List[str]]] = None,
        attachments: Optional[List[Dict[str, Any]]] = None,
        is_html: bool = True,
        save_to_sent: bool = True
    ) -> Dict[str, Any]:
        """
        Send email using Microsoft Graph API

        Args:
            to: Recipient email(s) - string or list
            subject: Email subject
            body: Email body (HTML or plain text)
            sender_type: Type of sender mailbox (system, ceo, coordinator, etc.)
            cc: CC recipients (optional)
            bcc: BCC recipients (optional)
            attachments: List of attachments (optional)
                Each attachment: {'name': str, 'content': base64_str, 'type': mime_type}
            is_html: Whether body is HTML (default True)
            save_to_sent: Save email to Sent Items folder (default True)

        Returns:
            Dict with 'success' boolean and 'message' or 'error'
        """
        # Check if service is configured
        if not self.is_configured:
            return {
                'success': False,
                'error': 'Microsoft Email Service not configured. Check environment variables.'
            }

        # Get access token
        access_token = self._get_access_token()
        if not access_token:
            return {
                'success': False,
                'error': 'Failed to authenticate with Microsoft Graph API'
            }

        # Get sender email
        sender_email = self._get_sender_email(sender_type)
        if not sender_email:
            return {
                'success': False,
                'error': f'No email configured for sender type: {sender_type}'
            }

        # Normalize recipients to list
        to_list = [to] if isinstance(to, str) else to
        cc_list = [cc] if isinstance(cc, str) else (cc or [])
        bcc_list = [bcc] if isinstance(bcc, str) else (bcc or [])

        # Build email message
        message = {
            'message': {
                'subject': subject,
                'body': {
                    'contentType': 'HTML' if is_html else 'Text',
                    'content': body
                },
                'toRecipients': [
                    {'emailAddress': {'address': email}} for email in to_list
                ]
            },
            'saveToSentItems': str(save_to_sent).lower()
        }

        # Add CC recipients
        if cc_list:
            message['message']['ccRecipients'] = [
                {'emailAddress': {'address': email}} for email in cc_list
            ]

        # Add BCC recipients
        if bcc_list:
            message['message']['bccRecipients'] = [
                {'emailAddress': {'address': email}} for email in bcc_list
            ]

        # Add attachments
        if attachments:
            message['message']['attachments'] = []
            for attachment in attachments:
                att_data = {
                    '@odata.type': '#microsoft.graph.fileAttachment',
                    'name': attachment.get('name', 'attachment'),
                    'contentType': attachment.get('type', 'application/octet-stream'),
                    'contentBytes': attachment.get('content', '')
                }
                message['message']['attachments'].append(att_data)

        # Send email via Graph API
        try:
            import requests
        except ImportError:
            return {'success': False, 'error': 'requests library not installed'}

        send_url = f"{self.GRAPH_API_ENDPOINT}/users/{sender_email}/sendMail"

        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json'
        }

        try:
            response = requests.post(
                send_url,
                headers=headers,
                json=message,
                timeout=30
            )

            if response.status_code == 202:
                logger.info(
                    f"Email sent successfully via Microsoft Graph API. "
                    f"From: {sender_email}, To: {to_list}, Subject: {subject}"
                )
                return {
                    'success': True,
                    'message': 'Email sent successfully',
                    'sender': sender_email,
                    'recipients': to_list
                }
            else:
                error_detail = response.json() if response.text else response.status_code
                logger.error(f"Failed to send email via Graph API: {error_detail}")
                return {
                    'success': False,
                    'error': f'Graph API error: {error_detail}'
                }

        except requests.exceptions.RequestException as e:
            logger.error(f"Request error sending email: {e}")
            return {
                'success': False,
                'error': f'Request failed: {str(e)}'
            }

    def send_template_email(
        self,
        to: Union[str, List[str]],
        template_name: str,
        context: Dict[str, Any],
        subject: str,
        sender_type: str = 'system',
        **kwargs
    ) -> Dict[str, Any]:
        """
        Send email using Django template

        Args:
            to: Recipient email(s)
            template_name: Path to Django template (e.g., 'emails/welcome.html')
            context: Template context dictionary
            subject: Email subject
            sender_type: Type of sender mailbox
            **kwargs: Additional arguments passed to send_email

        Returns:
            Dict with 'success' boolean and 'message' or 'error'
        """
        from django.template.loader import render_to_string

        try:
            body = render_to_string(template_name, context)
            return self.send_email(
                to=to,
                subject=subject,
                body=body,
                sender_type=sender_type,
                is_html=True,
                **kwargs
            )
        except Exception as e:
            logger.error(f"Failed to render email template {template_name}: {e}")
            return {
                'success': False,
                'error': f'Template rendering failed: {str(e)}'
            }

    def test_connection(self) -> Dict[str, Any]:
        """
        Test the Microsoft Graph API connection

        Returns:
            Dict with connection status and details
        """
        if not self.is_configured:
            return {
                'success': False,
                'error': 'Service not configured',
                'configured': False
            }

        access_token = self._get_access_token()
        if not access_token:
            return {
                'success': False,
                'error': 'Failed to get access token',
                'configured': True
            }

        # Test API access by getting organization info
        try:
            import requests

            response = requests.get(
                f"{self.GRAPH_API_ENDPOINT}/organization",
                headers={'Authorization': f'Bearer {access_token}'},
                timeout=10
            )

            if response.status_code == 200:
                org_data = response.json()
                org_name = org_data.get('value', [{}])[0].get('displayName', 'Unknown')
                return {
                    'success': True,
                    'message': 'Connection successful',
                    'organization': org_name,
                    'configured': True
                }
            else:
                return {
                    'success': False,
                    'error': f'API returned status {response.status_code}',
                    'configured': True
                }

        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'configured': True
            }


# Global email service instance
email_service = MicrosoftEmailService()


# ============================================================================
# HELPER FUNCTIONS - For easy import and use
# ============================================================================

def send_email(
    to: Union[str, List[str]],
    subject: str,
    body: str,
    sender_type: str = 'system',
    **kwargs
) -> Dict[str, Any]:
    """
    Convenience function to send email

    Usage:
        from core.services.microsoft_email import send_email

        result = send_email(
            to='user@example.com',
            subject='Welcome',
            body='<p>Welcome to IC!</p>',
            sender_type='system'
        )
    """
    return email_service.send_email(to, subject, body, sender_type, **kwargs)


def send_system_email(to: Union[str, List[str]], subject: str, body: str, **kwargs) -> Dict[str, Any]:
    """Send email from system mailbox (noreply@ichamber.org)"""
    return email_service.send_email(to, subject, body, sender_type='system', **kwargs)


def send_ceo_email(to: Union[str, List[str]], subject: str, body: str, **kwargs) -> Dict[str, Any]:
    """Send email from CEO mailbox (ceo@ichamber.org)"""
    return email_service.send_email(to, subject, body, sender_type='ceo', **kwargs)


def send_coordinator_email(to: Union[str, List[str]], subject: str, body: str, **kwargs) -> Dict[str, Any]:
    """Send email from Coordinator mailbox (coordinator@ichamber.org)"""
    return email_service.send_email(to, subject, body, sender_type='coordinator', **kwargs)


def send_support_email(to: Union[str, List[str]], subject: str, body: str, **kwargs) -> Dict[str, Any]:
    """Send email from Support mailbox (support@ichamber.org)"""
    return email_service.send_email(to, subject, body, sender_type='support', **kwargs)
