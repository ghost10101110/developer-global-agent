# RSS Feed Parser with HTML Cleanup

**Status:** Production Ready ✅
**Complexity:** Low
**Reusability:** 85%
**LOC:** 180

## Overview

Collects and parses RSS/Atom feeds from blogs, Medium, Substack with automatic HTML cleanup, content deduplication, and knowledge base integration. Perfect for aggregating content from multiple sources without API authentication.

## Features

✅ **Feed Support**
- RSS 2.0
- Atom 1.0
- RSS 1.0 (RDF)
- Any standard feed format

✅ **Content Extraction**
- Article title and URL
- Author information
- Publication date
- Full content/summary
- Media attachments

✅ **HTML Cleanup**
- Remove HTML tags
- Extract plain text
- Normalize whitespace
- Preserve formatting

✅ **Deduplication**
- Content hash tracking
- Prevent duplicate entries
- Persistent storage

✅ **Knowledge Base Integration**
- Auto-save to knowledge base
- Folder organization by source
- Metadata preservation

## Setup

### 1. Install Dependencies

```bash
pip install feedparser>=6.0.0 beautifulsoup4>=4.9.0
```

### 2. Auto-Detects Knowledge Base

```python
from rss_collector import RSSCollector

# Auto-finds .claude/knowledge/ directory
collector = RSSCollector()

# Or specify explicitly
collector = RSSCollector(knowledge_base_path='/path/to/.claude/knowledge/')
```

## Usage

### Basic Usage: Collect from Feed

```python
from rss_collector import RSSCollector

collector = RSSCollector()

# Parse feed
feed_url = 'https://example.com/feed.xml'
items = collector.collect_from_feed(
    feed_url,
    max_items=20,
    include_content=True
)

print(f"📰 Collected {len(items)} articles")

for item in items:
    print(f"\n📄 {item['title']}")
    print(f"   Author: {item.get('author', 'Unknown')}")
    print(f"   Published: {item['published']}")
    print(f"   Link: {item['link']}")
    print(f"   Preview: {item['summary'][:100]}...")
```

### Save to Knowledge Base

```python
# Collect and save
items = collector.collect_from_feed(
    'https://example.com/feed.xml',
    max_items=20
)

# Save to knowledge base
collector.save_to_knowledge_base(items, 'tech_blogs')

print(f"✅ Saved {len(items)} items")
```

### Filter by Author

```python
# Get all items from specific author
items = collector.get_items_by_author('John Smith')

for item in items:
    print(f"📄 {item['title']}")
```

### Filter by Date Range

```python
from datetime import datetime

# Get items from date range
start = datetime(2025, 12, 1)
end = datetime(2025, 12, 31)

items = collector.get_items_by_date_range(start, end)

print(f"📰 Found {len(items)} items in December")
```

### Multi-Source Collection

```python
# Collect from multiple feeds
feed_urls = [
    'https://blog1.com/feed.xml',
    'https://blog2.com/rss',
    'https://medium.com/feed/@author',
    'https://substack.com/feed/@newsletter'
]

all_items = []

for feed_url in feed_urls:
    print(f"📰 Fetching {feed_url}...")

    try:
        items = collector.collect_from_feed(feed_url, max_items=20)
        all_items.extend(items)
        print(f"   ✅ {len(items)} articles")
    except Exception as e:
        print(f"   ❌ Error: {e}")

print(f"\n📊 Total: {len(all_items)} articles collected")
```

## API Reference

### `RSSCollector(knowledge_base_path=None)`

Initialize RSS collector

**Parameters:**
- `knowledge_base_path` (str, optional): Path to .claude/knowledge/. Auto-detected if None

**Raises:**
- `FileNotFoundError`: If knowledge base directory not found

---

### `collect_from_feed(feed_url, max_items=20, include_content=True)`

Collect items from RSS feed

**Parameters:**
- `feed_url` (str): URL of RSS/Atom feed
- `max_items` (int): Maximum items to collect. Default: 20
- `include_content` (bool): Include full content. Default: True

**Returns:**
- List of item dicts

**Raises:**
- `Exception`: If feed cannot be parsed

**Example:**
```python
items = collector.collect_from_feed(
    'https://example.com/feed.xml',
    max_items=50,
    include_content=True
)
```

---

### `save_to_knowledge_base(items, source_folder='feeds')`

Save items to knowledge base

**Parameters:**
- `items` (list): List of item dicts to save
- `source_folder` (str): Folder name (e.g., 'tech_blogs'). Default: 'feeds'

**Creates:** `knowledge/inspiration/{source_folder}/` directory

---

### `get_items_by_author(author)`

Get all items from specific author

**Parameters:**
- `author` (str): Author name

**Returns:**
- List of item dicts

---

### `get_items_by_date_range(start_date, end_date)`

Get items published in date range

**Parameters:**
- `start_date` (datetime): Start date (inclusive)
- `end_date` (datetime): End date (inclusive)

**Returns:**
- List of item dicts

## Feed Item Structure

```python
{
    'title': 'Article Title',
    'link': 'https://example.com/article',
    'author': 'John Smith',
    'published': '2025-12-18T10:00:00Z',
    'updated': '2025-12-18T10:00:00Z',
    'summary': 'Article preview or summary...',
    'content': 'Full article content...',
    'tags': ['tag1', 'tag2'],
    'categories': ['Technology', 'AI'],
    'media': [
        {
            'url': 'https://example.com/image.jpg',
            'type': 'image/jpeg'
        }
    ],
    'feed_title': 'Blog Name',
    'content_hash': 'abc123def456'  # For deduplication
}
```

## Supported Feed Types

### Medium.com

```python
# Medium author feed
url = 'https://medium.com/feed/@your_username'
items = collector.collect_from_feed(url)
```

### Substack

```python
# Substack newsletter feed
url = 'https://newsletter_name.substack.com/feed'
items = collector.collect_from_feed(url)
```

### Blogger / Blogspot

```python
# Blogger blog feed
url = 'https://blog_name.blogspot.com/feeds/posts/default'
items = collector.collect_from_feed(url)
```

### Any RSS Feed

```python
# Any blog or site with RSS
url = 'https://example.com/feed.xml'
# or
url = 'https://example.com/rss'
items = collector.collect_from_feed(url)
```

## Integration Examples

### With Notion Saver

```python
from rss_collector import RSSCollector
from notion_saver import NotionInspirationSaver

collector = RSSCollector()
saver = NotionInspirationSaver()

# Collect
items = collector.collect_from_feed('https://blog.example.com/feed', max_items=20)

# Save to Notion
for item in items:
    if not saver.check_duplicate(item['title'], 'Web Article'):
        validation = {
            'relevant': True,
            'confidence': 80,
            'business_value': 'Article content for reference'
        }

        # Save as web article
        saver.save_web_inspiration(item, validation)
```

### With Hybrid Validator

```python
from rss_collector import RSSCollector
from niche_validator import NicheValidator

collector = RSSCollector()
validator = NicheValidator()

# Collect
items = collector.collect_from_feed('https://tech.example.com/feed', max_items=20)

# Validate
relevant = []
for item in items:
    result = validator.validate({
        'title': item['title'],
        'description': item['summary'],
        'hashtags': item.get('categories', [])
    })

    if result['relevant']:
        relevant.append(item)

print(f"✅ {len(relevant)} relevant articles")
```

### Multi-Feed Aggregation

```python
from rss_collector import RSSCollector
from datetime import datetime

collector = RSSCollector()

# Feed sources by category
sources = {
    'tech_news': [
        'https://techcrunch.com/feed/',
        'https://arstechnica.com/feed/',
        'https://news.ycombinator.com/rss'
    ],
    'ai_blogs': [
        'https://openai.com/blog/feed/',
        'https://anthropic.com/news/feed',
        'https://huggingface.co/blog/feed.xml'
    ],
    'business': [
        'https://medium.com/feed/@business',
        'https://substack.com/feed/@business_newsletter'
    ]
}

all_items = {}

for category, feeds in sources.items():
    all_items[category] = []

    for feed_url in feeds:
        print(f"📰 {category}: {feed_url}")

        try:
            items = collector.collect_from_feed(feed_url, max_items=10)
            all_items[category].extend(items)
            print(f"   ✅ {len(items)} items")
        except Exception as e:
            print(f"   ❌ {e}")

# Summary
print(f"\n📊 Aggregation Summary:")
for category, items in all_items.items():
    print(f"   {category}: {len(items)} items")
```

## Performance

- **Parse feed:** 1-3 seconds
- **Extract content:** 500ms-2s per item (depends on HTML size)
- **Batch (50 items):** 5-10 seconds
- **Save to KB:** 100-500ms

## Error Handling

```python
try:
    items = collector.collect_from_feed('https://example.com/feed.xml')

    if not items:
        print("⏭️ Feed is empty")
    else:
        print(f"✅ Collected {len(items)} items")
        collector.save_to_knowledge_base(items)

except ValueError:
    print("❌ Invalid feed URL")

except Exception as e:
    print(f"❌ Error parsing feed: {e}")
    print("Possible causes:")
    print("  - URL is not a valid feed")
    print("  - Network error")
    print("  - Feed format not supported")
```

## Troubleshooting

### "Failed to parse feed"
- Verify URL is correct
- Check if it's actually an RSS feed
- Try `https://` instead of `http://`
- Some feeds require User-Agent header

### "No items found"
- Feed might be empty
- Try different max_items value
- Feed might require authentication

### "Import Error: feedparser not found"
```bash
pip install feedparser>=6.0.0
```

### "HTML cleanup not working"
- BeautifulSoup not installed
```bash
pip install beautifulsoup4>=4.9.0
```

## Recommendations

1. **Cache feed data** to avoid repeated fetches
2. **Set reasonable max_items** (10-20 is usually enough)
3. **Handle errors gracefully** (some feeds might fail)
4. **Respect feed publishers** (don't hammer feeds)
5. **Add User-Agent header** for problematic feeds

## Common Feed URLs

| Platform | Feed URL Pattern |
|----------|-----------------|
| Medium | `https://medium.com/feed/@username` |
| Substack | `https://newsletter.substack.com/feed` |
| Blogger | `https://blog.blogspot.com/feeds/posts/default` |
| WordPress | `https://example.com/feed` |
| Dev.to | `https://dev.to/feed/username` |
| Hashnode | `https://hashnode.com/@username/rss` |
| Threads | Not available (no official RSS) |

## Cost

**Free!** RSS feeds don't require authentication or API keys.

## Author

Extracted from: AI Social Media Manager
Date: 2025-12-18
Version: 1.0.0
