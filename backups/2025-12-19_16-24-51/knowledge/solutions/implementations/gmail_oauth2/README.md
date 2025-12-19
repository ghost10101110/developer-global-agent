# Gmail OAuth2 Email Collector

**Status:** Production Ready ✅
**Complexity:** Medium
**Reusability:** 95%
**LOC:** 497

## Overview

Complete Gmail API integration with OAuth2 authentication, token refresh, email parsing, and deduplication. This solution handles all the complexity of Gmail API interactions so you can focus on using the collected emails.

## Features

✅ **OAuth2 Authentication**
- Automatic token refresh
- Token persistence to local file
- Support for multiple authentication flows
- Error handling for expired/invalid tokens

✅ **Email Collection**
- Collect from specific senders
- Date-range filtering
- Bulk collection from multiple senders
- Configurable result limits

✅ **Content Parsing**
- Multipart email handling
- HTML to text conversion
- Link extraction
- Email metadata (subject, sender, date)

✅ **Deduplication**
- State-based tracking (last processed date)
- Prevents duplicate API calls
- Integrates with newsletter_state module
- Optional automatic state updates

✅ **Error Handling**
- Graceful fallbacks
- Clear error messages
- No exceptions on minor failures

## Setup

### 1. Install Dependencies

```bash
pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
```

### 2. Get Gmail API Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable Gmail API:
   - Go to "APIs & Services" → "Library"
   - Search for "Gmail API"
   - Click "Enable"
4. Create OAuth credentials:
   - Go to "APIs & Services" → "Credentials"
   - Create "OAuth client ID" (type: Desktop)
   - Download as JSON file
5. Save credentials to your project:
   ```bash
   # Rename and save the downloaded file
   cp ~/Downloads/client_secret_*.json credentials.json
   ```

### 3. Set Environment Variable

```bash
# Add to .env
GMAIL_API_CREDENTIALS=/absolute/path/to/credentials.json
```

## Usage

### Basic Usage: Collect from Single Sender

```python
from gmail_collector import GmailCollector

# Initialize
gmail = GmailCollector()

# Collect emails from last 7 days
emails = gmail.get_emails_from_sender(
    'newsletter@example.com',
    days=7,
    max_results=50
)

# Print results
for email in emails:
    print(f"📧 {email['subject']}")
    print(f"   From: {email['sender']}")
    print(f"   Date: {email['date']}")
    print(f"   Links: {len(email['links'])}")
    print()
```

### Bulk Collection: Multiple Senders

```python
senders = [
    'newsletter1@example.com',
    'newsletter2@example.com',
    'newsletter3@example.com'
]

results = gmail.get_all_emails_from_senders(
    senders,
    days=7,
    max_per_sender=20
)

for sender, emails in results.items():
    print(f"\n{sender}: {len(emails)} emails")
```

### With Deduplication (Requires State Module)

```python
# Requires src/utils/newsletter_state.py module

emails = gmail.collect_with_state_tracking(
    senders=['newsletter@example.com'],
    max_per_sender=20,
    update_state=True  # Automatically track last processed date
)

# Only NEW emails are returned (never duplicates)
```

### Advanced: Get Emails Since Date

```python
from datetime import datetime

last_collected = datetime(2025, 12, 15)

emails = gmail.get_emails_since(
    'newsletter@example.com',
    since_date=last_collected,
    max_results=100
)
```

## API Reference

### `GmailCollector(credentials_path=None, token_path=None)`

Initialize Gmail collector

**Parameters:**
- `credentials_path` (str, optional): Path to credentials.json. If None, reads `GMAIL_API_CREDENTIALS` env var
- `token_path` (str, optional): Path to save token.json. Default: `token.json`

**Raises:**
- `ImportError`: If Google API libraries not installed
- `ValueError`: If credentials path not provided

---

### `get_emails_from_sender(sender_email, days=7, max_results=50)`

Get emails from specific sender

**Parameters:**
- `sender_email` (str): Email address of sender (e.g., 'newsletter@example.com')
- `days` (int): Number of days to look back. Default: 7
- `max_results` (int): Maximum emails to return. Default: 50

**Returns:**
- List of email dicts with keys: `id`, `subject`, `sender`, `date`, `body`, `links`, etc.

**Example:**
```python
emails = gmail.get_emails_from_sender('newsletter@example.com', days=14, max_results=100)
```

---

### `get_emails_since(sender_email, since_date, max_results=50)`

Get emails newer than specified date

**Parameters:**
- `sender_email` (str): Email address of sender
- `since_date` (datetime): Only return emails newer than this date
- `max_results` (int): Maximum emails to return

**Returns:**
- List of email dicts

**Example:**
```python
from datetime import datetime
last_run = datetime(2025, 12, 15)
new_emails = gmail.get_emails_since('newsletter@example.com', last_run)
```

---

### `get_all_emails_from_senders(senders, days=7, max_per_sender=20)`

Collect emails from multiple senders

**Parameters:**
- `senders` (list): List of sender email addresses
- `days` (int): Days to look back. Default: 7
- `max_per_sender` (int): Max emails per sender. Default: 20

**Returns:**
- Dict mapping `sender -> list of email dicts`

**Example:**
```python
results = gmail.get_all_emails_from_senders(
    ['news1@ex.com', 'news2@ex.com'],
    days=30,
    max_per_sender=50
)

for sender, emails in results.items():
    print(f"{sender}: {len(emails)} emails")
```

---

### `get_new_emails_only(sender_email, max_results=50)`

Get only NEW emails (requires state tracking module)

**Parameters:**
- `sender_email` (str): Email address of sender
- `max_results` (int): Maximum emails to return

**Returns:**
- List of NEW email dicts (filtered by last processed date)

**Note:**
- Returns fallback to 7-day fetch if state module not available
- Use with `update_newsletter_state()` to track progress

---

### `collect_with_state_tracking(senders, max_per_sender=20, update_state=True)`

Full workflow: collect NEW emails + auto-update state

**Parameters:**
- `senders` (list): List of sender emails
- `max_per_sender` (int): Max emails per sender. Default: 20
- `update_state` (bool): Auto-update state after collection. Default: True

**Returns:**
- Dict mapping `sender -> list of NEW email dicts`

**Example:**
```python
results = gmail.collect_with_state_tracking(
    senders=['newsletter@example.com'],
    max_per_sender=20,
    update_state=True
)

# State is automatically tracked - next run will skip duplicates
```

## Email Dict Structure

Each email returned contains:

```python
{
    'id': 'abc123...',           # Gmail message ID
    'subject': 'Email Title',     # Email subject
    'sender': 'Name <email@...>', # Sender (name + email)
    'date': '2025-12-18T...',    # ISO format datetime
    'date_str': 'Full RFC date',  # Original RFC 2822 date
    'body': 'Full email content', # HTML cleaned to text
    'body_preview': 'First 500...',  # Preview text
    'links': [                    # All URLs found in email
        'https://example.com/article',
        'https://example.com/demo'
    ],
    'link_count': 2               # Number of links
}
```

## Integration with State Tracking

This solution is designed to work with `src/utils/newsletter_state.py`:

```python
from gmail_collector import GmailCollector
from utils.newsletter_state import (
    get_last_processed_date,
    update_newsletter_state
)

gmail = GmailCollector()

# Collect only new emails
emails = gmail.collect_with_state_tracking(
    senders=['newsletter@example.com'],
    update_state=True  # Automatically saves last processed date
)

# Or manually with more control:
last_date = get_last_processed_date('newsletter@example.com')
if last_date:
    emails = gmail.get_emails_since('newsletter@example.com', last_date)
else:
    emails = gmail.get_emails_from_sender('newsletter@example.com', days=7)

# After processing
if emails:
    latest = emails[0]
    update_newsletter_state('newsletter@example.com', {
        'last_processed_date': latest['date'],
        'last_message_id': latest['id'],
        'last_subject': latest['subject']
    })
```

## Error Handling

The solution handles errors gracefully:

```python
try:
    emails = gmail.get_emails_from_sender('newsletter@example.com')

    if not emails:
        print("No emails found (normal if no new emails)")
    else:
        print(f"Collected {len(emails)} emails")

except ImportError:
    print("Google API libraries not installed")
    # See Setup section above

except ValueError as e:
    print(f"Configuration error: {e}")
    # Usually missing credentials path
```

## Performance Notes

- **Token Caching:** First authentication requires browser login. Subsequent calls reuse cached token (~milliseconds)
- **API Calls:** Each `get_emails_*()` call uses ~1-2 API requests
- **Batch Collection:** Collecting from 50 senders takes ~50 API requests
- **Rate Limits:** Gmail API provides 250M+ daily quota per user (very generous)

## Customization

### Add Custom Headers

```python
gmail = GmailCollector()

# Inside get_emails_from_sender, you can modify the query:
query = f'from:{sender_email} after:{since_str} before:{until_str}'
# Add more Gmail search operators
```

### Store Results

```python
import json

emails = gmail.get_emails_from_sender('newsletter@example.com')

# Save to JSON
with open('emails.json', 'w') as f:
    json.dump(emails, f, indent=2)

# Process into other formats
for email in emails:
    # Save to database
    # Save to vector store
    # Save to file system
    pass
```

## Troubleshooting

### "Credentials not found"

```python
# Solution: Set environment variable
import os
os.environ['GMAIL_API_CREDENTIALS'] = '/path/to/credentials.json'

gmail = GmailCollector()
```

### "Authentication failed - invalid token"

- Delete `token.json` (it will be recreated on next run)
- Re-authenticate through browser login

### "No emails found"

- Verify sender email is correct
- Verify emails exist from that sender
- Try increasing `days` parameter

### "Rate limit exceeded"

- Gmail API has very generous limits
- If you hit this, you're doing something unusual
- Check if you're in an infinite loop

## Cost

**Free!** Gmail API is provided free with Google Cloud account. No charges unless you exceed the generous quota (250M+ requests/day).

## License

MIT - Use freely, modify as needed for your project

## Author

Extracted from: AI Social Media Manager
Date: 2025-12-18
Version: 1.0.0
