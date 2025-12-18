# Notion Database Creator & Exporter

**Status:** Production Ready ✅
**Complexity:** Medium
**Reusability:** 90%
**LOC:** 908

## Overview

Complete Notion API integration for saving collected inspirations (emails, Instagram posts, YouTube videos) to a Notion database with rich metadata, engagement metrics, and validation results. Handles duplicate detection, batch operations, and complex content formatting.

## Features

✅ **Multi-Source Support**
- Save email inspirations with full content
- Save Instagram posts with engagement data
- Save YouTube videos with statistics
- Support for any content type

✅ **Rich Content Formatting**
- Markdown conversion to Notion blocks
- Text chunking for Notion limits (2000 chars)
- Link extraction and preservation
- Metadata callouts with emoji icons

✅ **Duplicate Detection**
- Check by title and source type
- Retrieve latest items from source
- Track which sources have items
- Prevent duplicate saves

✅ **Data Preservation**
- Full content storage with preview
- Engagement metrics (likes, comments, saves, shares)
- Source tracking and dating
- Validation results and confidence scores

✅ **Error Handling**
- Graceful fallbacks on API errors
- Text truncation for Notion limits
- Date parsing (RFC 2822 and ISO formats)
- Batch operation error recovery

## Setup

### 1. Install Dependencies

```bash
pip install notion-client>=2.0.0
```

### 2. Create Notion Integration

1. Go to [Notion Integrations](https://www.notion.so/my-integrations)
2. Create new integration (name: "AI Social Media Manager")
3. Copy the **Internal Integration Token**
4. Go to your Notion workspace
5. Create a database with these properties:
   - `Title` (title) - Email/post subject or caption
   - `Full Content` (rich_text) - Complete content
   - `Preview` (rich_text) - First 200 chars preview
   - `Source Type` (select) - Newsletter/Instagram/YouTube/RSS
   - `Source Name` (rich_text) - Sender/account name
   - `Source Email` (rich_text) - Email address (optional)
   - `Source URL` (url) - Link to original
   - `Collected Date` (date) - When collected
   - `Published Date` (date) - When published
   - `Status` (select) - 💡 Idea / 📝 Draft / ✅ Done
   - `Inspirations Count` (number) - How many ideas generated
   - `Likes` (number) - Engagement metric
   - `Comments` (number) - Engagement metric
   - `Saves` (number) - Engagement metric
   - `Shares` (number) - Engagement metric

6. Share database with integration
7. Copy database ID from URL: `https://notion.so/[DATABASE_ID]?v=...`

### 3. Set Environment Variables

```bash
# Add to .env
NOTION_API_KEY='secret_your_token_here'
NOTION_DATABASE_ID='your_database_id_here'
```

## Usage

### Basic Usage: Save Email

```python
from notion_saver import NotionInspirationSaver

saver = NotionInspirationSaver()

# Email data (from GmailCollector)
email = {
    'id': 'msg_123',
    'subject': 'ChatGPT for Legal Automation',
    'sender': 'Newsletter <news@example.com>',
    'date_str': 'Mon, 18 Dec 2025 10:00:00 +0000',
    'body': 'Full email content...',
    'body_preview': 'How law firms can save 5 hours...',
    'links': ['https://example.com/article']
}

# Validation result
validation = {
    'relevant': True,
    'confidence': 95,
    'method': 'keyword',
    'business_value': 'Kancelarie mogą automatyzować pisma',
    'content_angle': 'ChatGPT oszczędza 5h dziennie'
}

# Save to Notion
page_id = saver.save_email_inspiration(email, validation)
print(f"✅ Saved: {page_id}")
```

### Save Instagram Post

```python
# Instagram data (from InstagramCollector)
post = {
    'id': 'ig_post_123',
    'caption': 'Amazing AI productivity tips!',
    'username': 'ai_insights',
    'media_type': 'IMAGE',
    'permalink': 'https://instagram.com/p/ABC123/',
    'timestamp': '2025-12-18T10:00:00Z',
    'like_count': 1250,
    'comments_count': 45,
    'shares_count': 120,
    'saves_count': 89
}

validation = {
    'relevant': True,
    'confidence': 88,
    'business_value': 'Content ideas for productivity niche',
    'content_angle': 'AI tools for business automation'
}

page_id = saver.save_instagram_inspiration(post, validation)
```

### Save YouTube Video

```python
# YouTube data (from YouTubeCollector)
video = {
    'id': 'dQw4w9WgXcQ',
    'title': 'AI Automation for Small Business',
    'channel_title': 'Tech Tips Daily',
    'description': 'Complete guide to AI automation...',
    'video_url': 'https://youtube.com/watch?v=dQw4w9WgXcQ',
    'published_at': '2025-12-15T14:00:00Z',
    'view_count': 5000,
    'like_count': 250,
    'comment_count': 45
}

validation = {
    'relevant': True,
    'confidence': 92,
    'business_value': 'Video content for course material',
    'content_angle': 'Real-world AI automation examples'
}

page_id = saver.save_youtube_inspiration(video, validation)
```

### Check for Duplicates

```python
# Check if email already saved
existing = saver.check_duplicate(
    'ChatGPT for Legal Automation',
    'Newsletter'
)

if not existing:
    # Save new
    saver.save_email_inspiration(email, validation)
else:
    print(f"Already saved: {existing}")
```

### Get Latest from Source

```python
# Get most recent email from sender
latest = saver.get_latest_from_source(
    source_type='Newsletter',
    source_name='newsletter@example.com'
)

if latest:
    print(f"Latest: {latest['title']}")
    print(f"Collected: {latest['collected_date']}")
```

### Check if Source Has Items

```python
# Check if we have any Instagram posts saved
has_items = saver.has_source_items(
    source_type='Instagram',
    source_name='@ai_insights'
)

if has_items:
    print("Already collecting from this account")
```

## API Reference

### `NotionInspirationSaver(api_key=None, database_id=None)`

Initialize Notion saver

**Parameters:**
- `api_key` (str, optional): Notion API token. If None, reads `NOTION_API_KEY` env var
- `database_id` (str, optional): Database ID. If None, reads `NOTION_DATABASE_ID` env var

**Raises:**
- `ImportError`: If notion-client not installed
- `ValueError`: If credentials/database not configured

---

### `save_email_inspiration(email, validation, status='💡 Idea')`

Save email to Notion database

**Parameters:**
- `email` (dict): Email data with keys: `id`, `subject`, `sender`, `date_str`, `body`, `body_preview`, `links`
- `validation` (dict): Validation result with keys: `business_value`, `content_angle`, `confidence`, `method`
- `status` (str): Initial status. Default: '💡 Idea'

**Returns:**
- Page ID (str)

**Example:**
```python
page_id = saver.save_email_inspiration(
    email={'subject': '...', 'body': '...', ...},
    validation={'relevant': True, 'confidence': 95, ...}
)
```

---

### `save_instagram_inspiration(post, validation, status='💡 Idea')`

Save Instagram post to Notion

**Parameters:**
- `post` (dict): Post data with keys: `caption`, `username`, `media_type`, `permalink`, `timestamp`, engagement metrics
- `validation` (dict): Validation result
- `status` (str): Initial status

**Returns:**
- Page ID (str)

---

### `save_youtube_inspiration(video, validation, status='💡 Idea')`

Save YouTube video to Notion

**Parameters:**
- `video` (dict): Video data with keys: `title`, `channel_title`, `description`, `video_url`, `published_at`, view/like/comment counts
- `validation` (dict): Validation result
- `status` (str): Initial status

**Returns:**
- Page ID (str)

---

### `check_duplicate(title, source_type)`

Check if inspiration already exists

**Parameters:**
- `title` (str): Title to search for
- `source_type` (str): Newsletter/Instagram/YouTube/RSS Feed

**Returns:**
- Page ID if found, None otherwise

---

### `get_latest_from_source(source_type, source_name=None)`

Get most recent item from source

**Parameters:**
- `source_type` (str): Source type
- `source_name` (str, optional): Specific source (email, account name, etc.)

**Returns:**
- Dict with `page_id`, `collected_date`, `title` or None

---

### `has_source_items(source_type, source_name=None)`

Check if any items from source exist

**Parameters:**
- `source_type` (str): Source type
- `source_name` (str, optional): Specific source

**Returns:**
- Boolean

## Integration with Other Solutions

### With Gmail OAuth2 Collector

```python
from gmail_collector import GmailCollector
from notion_saver import NotionInspirationSaver

gmail = GmailCollector()
saver = NotionInspirationSaver()

# Collect emails
emails = gmail.collect_with_state_tracking(['newsletter@example.com'])

# Save to Notion
for sender, email_list in emails.items():
    for email in email_list:
        # Validate (optional)
        validation = {'relevant': True, 'confidence': 80}

        # Check duplicate
        if not saver.check_duplicate(email['subject'], 'Newsletter'):
            # Save
            saver.save_email_inspiration(email, validation)
```

### With Instagram Collector

```python
from instagram_collector import InstagramCollector
from notion_saver import NotionInspirationSaver

collector = InstagramCollector(method='graph_api')
saver = NotionInspirationSaver()

posts = collector.collect_from_account('ai_insights', count=20)

for post in posts:
    if not saver.check_duplicate(post['caption'][:100], 'Instagram'):
        validation = {'relevant': True, 'confidence': 85}
        saver.save_instagram_inspiration(post, validation)
```

## Notion Database Schema

### Properties Required

| Property | Type | Purpose |
|----------|------|---------|
| Title | Title | Email subject / Post caption / Video title |
| Full Content | Rich Text | Complete content/body |
| Preview | Rich Text | Short preview (200 chars) |
| Source Type | Select | Newsletter/Instagram/YouTube/RSS |
| Source Name | Rich Text | Sender name / Account / Channel |
| Source Email | Rich Text | Email address (optional) |
| Source URL | URL | Link to original |
| Collected Date | Date | When we collected it |
| Published Date | Date | When it was published |
| Status | Select | 💡 Idea / 📝 Draft / ✅ Done |
| Inspirations Count | Number | How many ideas generated from it |
| Likes | Number | Engagement metric |
| Comments | Number | Engagement metric |
| Saves | Number | Engagement metric |
| Shares | Number | Engagement metric |

### Select Options

**Source Type:**
- Newsletter
- Instagram
- YouTube
- RSS Feed
- Web Article
- Manual

**Status:**
- 💡 Idea (just collected, not processed)
- 📝 Draft (idea extracted, draft created)
- ✅ Done (published/completed)
- 🔄 In Progress (being worked on)

## Error Handling

```python
try:
    page_id = saver.save_email_inspiration(email, validation)
except ImportError as e:
    print(f"Notion client not installed: {e}")
    # pip install notion-client

except ValueError as e:
    print(f"Configuration error: {e}")
    # Check NOTION_API_KEY and NOTION_DATABASE_ID

except Exception as e:
    print(f"API error: {e}")
    # Check if database exists and integration has access
```

## Performance Notes

- **Rate Limit:** 3 requests/second per integration
- **Batch Operations:** Collect 50 items first, then save in batch
- **Text Limit:** Notion rich_text max 2000 chars (auto-truncates)
- **Block Limit:** 100 blocks per page (auto-limits)

## Troubleshooting

### "API token is invalid"
- Verify NOTION_API_KEY in .env
- Regenerate token in Notion integrations

### "Database not found"
- Verify NOTION_DATABASE_ID
- Share database with integration
- Check database ID in URL

### "Property does not exist"
- Database missing required properties
- Add missing properties to Notion database
- See schema section above

### "Text too long"
- Auto-truncated to 1990 chars
- Check `body_preview` instead of full `body`

## Cost

**Free!** Notion API usage is free. No charges for database operations.

## Author

Extracted from: AI Social Media Manager
Date: 2025-12-18
Version: 1.0.0
