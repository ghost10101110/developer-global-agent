# Gmail API Integration Guide

## Overview

Collects emails from Gmail using OAuth2 with token refresh and automatic deduplication.

**Implementation:** `src/integrations/gmail_api.py` (340 lines)
**Cost:** Free (Google Cloud quota)
**Auth Type:** OAuth2 with token refresh
**Used by:** @researcher

---

## Setup

### 1. Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create new project
3. Enable "Gmail API"
4. Create OAuth 2.0 credentials (Desktop app)
5. Download as JSON → save as `credentials.json`

### 2. Set Environment Variable

```bash
export GMAIL_API_CREDENTIALS=/path/to/credentials.json
export GMAIL_USER_EMAIL=your-email@gmail.com
```

### 3. First Auth Run

```python
from src.integrations.gmail_api import GmailCollector

collector = GmailCollector(
    credentials_path="credentials.json",
    user_email="your-email@gmail.com"
)
# Opens browser for OAuth consent, saves token automatically
```

---

## Key Features

✅ **OAuth2 Authentication** - Secure, token-based
✅ **Token Persistence** - Saves token.pickle, auto-refreshes
✅ **Email Parsing** - Handles multipart emails, extracts HTML
✅ **Link Extraction** - Pulls links from email bodies
✅ **State Tracking** - Prevents duplicate collections
✅ **Date Filtering** - Collect since specific date
✅ **HTML to Text** - Converts email HTML to readable text

---

## Usage

### Collect All Emails from Sender

```python
collector = GmailCollector(credentials_path, user_email)

# Collect emails from specific sender
emails = collector.get_emails_from_sender(
    sender="newsletter@example.com",
    limit=50
)

for email in emails:
    print(f"Subject: {email['subject']}")
    print(f"From: {email['from']}")
    print(f"Date: {email['date']}")
    print(f"Links: {email['links']}")
    print(f"Body: {email['body'][:200]}...")
```

### Collect Since Date

```python
from datetime import datetime, timedelta

since = (datetime.now() - timedelta(days=7)).isoformat()

emails = collector.get_emails_since(since=since)
```

### Collect with State Tracking

```python
collector.collect_with_state_tracking(
    state_file="~/.claude/state/gmail.json"
)
# Automatically tracks last-processed date per sender
# Subsequent calls only fetch new emails
```

---

## Error Handling

| Error | Cause | Solution |
|-------|-------|----------|
| `AuthenticationError` | Invalid/expired token | Re-authenticate: delete token.pickle |
| `FileNotFoundError` | Missing credentials.json | Create app in Google Cloud Console |
| `RateLimitError` | Too many requests | Wait 60s, API quota resets daily |
| `InvalidEmailError` | Bad sender address | Check email format |

---

## Cost Optimization

- **Token refresh:** Only when expired (automatic)
- **State tracking:** Skip emails already processed
- **Batch fetch:** Collects 20 emails per API call
- **Free quota:** No additional cost vs Google Cloud usage

---

## Troubleshooting

**Problem:** "Failed to authenticate"
**Solution:**
```bash
rm token.pickle  # Delete old token
# Run again to get new OAuth consent
```

**Problem:** "Rate limit exceeded"
**Solution:**
- Wait 60 seconds
- Reduce request frequency
- Gmail API quota resets daily at ~9am UTC

**Problem:** "Invalid sender"
**Solution:**
- Use exact email address or display name
- Check spelling
- Sender must have sent you emails before

---

## Implementation Notes

- Handles multipart emails (plain text + HTML)
- Extracts body as clean text
- Detects and extracts HTTP/HTTPS links
- Unicode safe (handles international characters)
- Token stored in `~/.config/gmail_token.pickle`
