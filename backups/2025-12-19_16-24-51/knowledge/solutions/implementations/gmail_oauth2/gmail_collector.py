"""
Gmail API Integration - AI Social Media Manager

Zbiera newslettery z Gmail dla inspiracji do contentu.

Features:
- Authenticate via OAuth2
- Get emails from specific senders
- Get emails since specific date (deduplication)
- Parse email content (subject, body, links)
- Filter by date range

Usage:
    gmail = GmailCollector()
    emails = gmail.get_emails_from_sender('newsletter@example.com', days=7)
"""

import os
import base64
import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import re
from email.mime.text import MIMEText

try:
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    GMAIL_AVAILABLE = True
except ImportError:
    GMAIL_AVAILABLE = False
    print("⚠️  Google API libraries not installed. Install with: pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client")

# Import newsletter state tracking
try:
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from utils.newsletter_state import (
        get_last_processed_date,
        update_newsletter_state,
        get_new_emails_count
    )
    STATE_TRACKING_AVAILABLE = True
except ImportError:
    STATE_TRACKING_AVAILABLE = False
    print("⚠️  Newsletter state tracking not available")


class GmailCollector:
    """Collect emails from Gmail for content inspiration"""

    # Gmail API scopes
    SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

    def __init__(self, credentials_path: Optional[str] = None, token_path: Optional[str] = None):
        """
        Initialize Gmail collector

        Args:
            credentials_path: Path to credentials.json (from Google Cloud Console)
            token_path: Path to save/load token.json (authentication cache)
        """
        if not GMAIL_AVAILABLE:
            raise ImportError("Google API libraries not installed")

        # Get paths from env or use defaults
        self.credentials_path = credentials_path or os.getenv('GMAIL_API_CREDENTIALS')
        self.token_path = token_path or 'token.json'

        if not self.credentials_path:
            raise ValueError(
                "Gmail credentials path required. "
                "Set GMAIL_API_CREDENTIALS environment variable or pass credentials_path."
            )

        self.service = None
        self._authenticate()

    def _authenticate(self):
        """Authenticate with Gmail API using OAuth2"""
        creds = None

        # Load existing token if available
        if os.path.exists(self.token_path):
            creds = Credentials.from_authorized_user_file(self.token_path, self.SCOPES)

        # If no valid credentials, authenticate
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                # Refresh expired token
                print("🔄 Refreshing Gmail API token...")
                creds.refresh(Request())
            else:
                # New authentication flow
                print("🔐 Starting Gmail OAuth2 authentication...")
                print("   Browser will open - login and authorize access")
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_path, self.SCOPES
                )
                creds = flow.run_local_server(port=0)

            # Save token for future use
            with open(self.token_path, 'w') as token:
                token.write(creds.to_json())
            print(f"✅ Token saved to {self.token_path}")

        # Build Gmail service
        self.service = build('gmail', 'v1', credentials=creds)
        print("✅ Gmail API authenticated")

    def get_emails_from_sender(
        self,
        sender_email: str,
        days: int = 7,
        max_results: int = 50
    ) -> List[Dict]:
        """
        Get emails from specific sender

        Args:
            sender_email: Email address of sender (e.g., 'newsletter@example.com')
            days: Number of days to look back (default: 7)
            max_results: Maximum number of emails to retrieve (default: 50)

        Returns:
            List of email dictionaries with parsed content
        """
        try:
            # Calculate date range
            since_date = datetime.now() - timedelta(days=days)
            since_str = since_date.strftime('%Y/%m/%d')

            # Build Gmail query
            query = f'from:{sender_email} after:{since_str}'

            print(f"📧 Searching Gmail: {query}")

            # Search for messages
            results = self.service.users().messages().list(
                userId='me',
                q=query,
                maxResults=max_results
            ).execute()

            messages = results.get('messages', [])

            if not messages:
                print(f"   No emails found from {sender_email}")
                return []

            print(f"   Found {len(messages)} emails")

            # Fetch and parse each message
            emails = []
            for msg in messages:
                email_data = self._get_message_details(msg['id'])
                if email_data:
                    emails.append(email_data)

            return emails

        except HttpError as error:
            print(f"❌ Gmail API error: {error}")
            return []

    def get_emails_since(
        self,
        sender_email: str,
        since_date: datetime,
        max_results: int = 50
    ) -> List[Dict]:
        """
        Get emails from sender since specific date (for deduplication)

        Args:
            sender_email: Email address of sender
            since_date: Get emails newer than this date
            max_results: Maximum number of emails

        Returns:
            List of email dictionaries
        """
        # Make both datetimes timezone-aware for comparison
        now = datetime.now()

        # If since_date is timezone-aware, make now aware too
        if since_date.tzinfo is not None:
            # Remove timezone info for calculation
            since_date_naive = since_date.replace(tzinfo=None)
            days = (now - since_date_naive).days + 1
        else:
            days = (now - since_date).days + 1

        return self.get_emails_from_sender(
            sender_email=sender_email,
            days=days,
            max_results=max_results
        )

    def _get_message_details(self, msg_id: str) -> Optional[Dict]:
        """
        Get detailed information about a specific message

        Args:
            msg_id: Gmail message ID

        Returns:
            Dictionary with email details
        """
        try:
            message = self.service.users().messages().get(
                userId='me',
                id=msg_id,
                format='full'
            ).execute()

            # Extract headers
            headers = message['payload']['headers']
            subject = self._get_header(headers, 'Subject')
            sender = self._get_header(headers, 'From')
            date_str = self._get_header(headers, 'Date')

            # Parse date
            date = self._parse_date(date_str)

            # Extract body
            body = self._extract_body(message['payload'])

            # Extract links
            links = self._extract_links(body)

            return {
                'id': msg_id,
                'subject': subject,
                'sender': sender,
                'date': date,
                'date_str': date_str,
                'body': body,
                'body_preview': body[:500] if body else '',
                'links': links,
                'link_count': len(links)
            }

        except HttpError as error:
            print(f"❌ Error fetching message {msg_id}: {error}")
            return None

    def _get_header(self, headers: List[Dict], name: str) -> str:
        """Extract header value by name"""
        for header in headers:
            if header['name'] == name:
                return header['value']
        return ''

    def _extract_body(self, payload: Dict) -> str:
        """Extract email body from payload"""
        body = ''

        # If payload has body data
        if 'body' in payload and 'data' in payload['body']:
            body = base64.urlsafe_b64decode(payload['body']['data']).decode('utf-8', errors='ignore')

        # If payload has parts (multipart email)
        elif 'parts' in payload:
            for part in payload['parts']:
                # Look for text/plain or text/html
                if part['mimeType'] in ['text/plain', 'text/html']:
                    if 'data' in part['body']:
                        part_body = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8', errors='ignore')
                        body += part_body

                # Recursive for nested parts
                if 'parts' in part:
                    body += self._extract_body(part)

        # Clean HTML tags if present
        body = self._clean_html(body)

        return body

    def _clean_html(self, text: str) -> str:
        """Remove HTML tags from text"""
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', ' ', text)
        # Remove multiple spaces
        text = re.sub(r'\s+', ' ', text)
        # Remove multiple newlines
        text = re.sub(r'\n\s*\n', '\n\n', text)
        return text.strip()

    def _extract_links(self, text: str) -> List[str]:
        """Extract URLs from text"""
        # Find all URLs
        url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
        urls = re.findall(url_pattern, text)

        # Remove duplicates while preserving order
        seen = set()
        unique_urls = []
        for url in urls:
            if url not in seen:
                seen.add(url)
                unique_urls.append(url)

        return unique_urls

    def _parse_date(self, date_str: str) -> str:
        """Parse email date string to ISO format"""
        try:
            # Gmail returns RFC 2822 format, convert to ISO
            from email.utils import parsedate_to_datetime
            dt = parsedate_to_datetime(date_str)
            return dt.isoformat()
        except:
            return date_str

    def get_all_emails_from_senders(
        self,
        senders: List[str],
        days: int = 7,
        max_per_sender: int = 20
    ) -> Dict[str, List[Dict]]:
        """
        Get emails from multiple senders

        Args:
            senders: List of sender email addresses
            days: Number of days to look back
            max_per_sender: Max emails per sender

        Returns:
            Dictionary mapping sender -> list of emails
        """
        results = {}

        print(f"\n📧 Collecting from {len(senders)} senders...")

        for sender in senders:
            print(f"\n🔍 {sender}")
            emails = self.get_emails_from_sender(
                sender_email=sender,
                days=days,
                max_results=max_per_sender
            )
            results[sender] = emails

            if emails:
                print(f"   ✅ {len(emails)} emails")
            else:
                print(f"   ⏭️  No new emails")

        total = sum(len(emails) for emails in results.values())
        print(f"\n✅ Total collected: {total} emails from {len(senders)} senders")

        return results

    def get_new_emails_only(
        self,
        sender_email: str,
        max_results: int = 50
    ) -> List[Dict]:
        """
        Get only NEW emails from sender (using state tracking for deduplication)

        Args:
            sender_email: Email address of sender
            max_results: Maximum number of emails to retrieve

        Returns:
            List of NEW email dictionaries (not yet processed)
        """
        if not STATE_TRACKING_AVAILABLE:
            print("⚠️  State tracking not available, falling back to 7-day fetch")
            return self.get_emails_from_sender(sender_email, days=7, max_results=max_results)

        # Get last processed date for this sender
        last_date = get_last_processed_date(sender_email)

        if last_date is None:
            # First time collecting from this sender - get last 7 days
            print(f"   📭 First collection from {sender_email}")
            emails = self.get_emails_from_sender(sender_email, days=7, max_results=max_results)
        else:
            # Get emails since last processed date
            print(f"   🔄 Checking for new emails since {last_date.strftime('%Y-%m-%d %H:%M')}")
            emails = self.get_emails_since(sender_email, last_date, max_results=max_results)

            # Filter to only emails newer than last processed
            new_emails = []
            for email in emails:
                try:
                    email_date = datetime.fromisoformat(email['date'])
                    if email_date > last_date:
                        new_emails.append(email)
                except:
                    # If date parsing fails, include the email to be safe
                    new_emails.append(email)

            emails = new_emails

            if not emails:
                print(f"   ✅ No new emails (already processed all)")
            else:
                print(f"   ✅ Found {len(emails)} NEW emails")

        return emails

    def collect_with_state_tracking(
        self,
        senders: List[str],
        max_per_sender: int = 20,
        update_state: bool = True
    ) -> Dict[str, List[Dict]]:
        """
        Collect emails from multiple senders with automatic state tracking (deduplication)

        Args:
            senders: List of sender email addresses
            max_per_sender: Max emails per sender
            update_state: Whether to update state after collection (default: True)

        Returns:
            Dictionary mapping sender -> list of NEW emails only
        """
        if not STATE_TRACKING_AVAILABLE:
            print("⚠️  State tracking not available, using regular collection")
            return self.get_all_emails_from_senders(senders, days=7, max_per_sender=max_per_sender)

        results = {}

        print(f"\n📧 Collecting NEW emails from {len(senders)} senders (with deduplication)...")

        for sender in senders:
            print(f"\n🔍 {sender}")

            # Get only new emails
            emails = self.get_new_emails_only(sender, max_results=max_per_sender)
            results[sender] = emails

            # Update state with latest email if we got any
            if emails and update_state:
                latest_email = emails[0]  # Emails are sorted newest first

                update_newsletter_state(sender, {
                    'last_processed_date': latest_email['date'],
                    'last_message_id': latest_email['id'],
                    'last_subject': latest_email['subject']
                })

        total = sum(len(emails) for emails in results.values())
        print(f"\n✅ Total NEW emails collected: {total} from {len(senders)} senders")

        if total == 0:
            print("   💡 No new emails - all newsletters already processed!")

        return results


# Example usage and testing
if __name__ == '__main__':
    print("=" * 70)
    print("GMAIL API INTEGRATION TEST")
    print("=" * 70)

    try:
        # Initialize
        print("\n🔍 Initializing Gmail collector...")
        gmail = GmailCollector()

        # Test with one sender
        test_sender = 'newsletter@example.com'
        print(f"\n📧 Testing with sender: {test_sender}")

        emails = gmail.get_emails_from_sender(test_sender, days=30)

        if emails:
            print(f"\n✅ Found {len(emails)} emails")
            print("\n📋 Sample email:")
            sample = emails[0]
            print(f"   Subject: {sample['subject']}")
            print(f"   Date: {sample['date_str']}")
            print(f"   Links: {sample['link_count']}")
            print(f"   Preview: {sample['body_preview'][:100]}...")
        else:
            print(f"\n⏭️  No emails found from {test_sender}")

        print("\n✅ Gmail API integration working!")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
