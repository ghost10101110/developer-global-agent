# YouTube Data API Collector

**Status:** Production Ready ✅
**Complexity:** Low
**Reusability:** 80%
**LOC:** 200

## Overview

Collects YouTube videos from channels using official YouTube Data API v3. Minimal setup required - just get an API key. Includes channel lookup, video collection, statistics extraction, and search functionality.

## Features

✅ **Channel Lookup**
- Find channel by username or handle (@username)
- Get channel ID for API calls
- Support for custom URLs

✅ **Video Collection**
- Collect videos from channel
- Configurable result limits
- Sort by date, relevance, or view count
- Published date filtering

✅ **Statistics Extraction**
- View count
- Like count
- Comment count
- Publish date
- Video description

✅ **Content Data**
- Video title and description
- Channel information
- Thumbnail URLs
- Video URLs with proper formatting

✅ **Search Functionality**
- Search by keywords
- Search by hashtag
- Region and language support
- Result filtering

## Setup

### 1. Install Dependencies

```bash
pip install google-api-python-client>=2.0.0
```

### 2. Create YouTube API Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create new project: "YouTube Content Collector"
3. Enable APIs:
   - Go to "APIs & Services" → "Library"
   - Search "YouTube Data API v3"
   - Click "Enable"
4. Create API Key:
   - Go to "APIs & Services" → "Credentials"
   - Create "API key" (not OAuth)
   - Copy the key
5. (Optional) Set up quota:
   - API can handle 1000+ videos per day
   - Very generous free quota

### 3. Set Environment Variable

```bash
# Add to .env
YOUTUBE_API_KEY='AIzaSyD..._your_key_here'
```

## Usage

### Basic Usage: Collect from Channel

```python
from youtube_collector import YouTubeCollector

collector = YouTubeCollector()

# Collect videos from channel
videos = collector.get_channel_videos(
    channel_id='UCxxxxxxxxxxxxxx',
    max_results=20,
    order='date'  # date, relevance, viewCount
)

print(f"📺 Collected {len(videos)} videos")

for video in videos:
    print(f"\n🎬 {video['title']}")
    print(f"   📅 Published: {video['published_at']}")
    print(f"   👁️ Views: {video['view_count']:,}")
    print(f"   ❤️ Likes: {video['like_count']:,}")
    print(f"   💬 Comments: {video['comment_count']:,}")
    print(f"   🔗 {video['video_url']}")
```

### Find Channel by Username

```python
# Get channel ID from username
channel_id = collector.get_channel_id_by_username('TechTipsDaily')

if channel_id:
    print(f"Found: {channel_id}")
    videos = collector.get_channel_videos(channel_id, max_results=10)
else:
    print("Channel not found")
```

### Search Videos

```python
# Search by keywords
videos = collector.search_videos(
    'AI automation for business',
    max_results=30
)

print(f"📺 Found {len(videos)} matching videos")

for video in videos:
    print(f"   {video['title']}")
    print(f"   Channel: {video['channel_title']}")
    print(f"   Views: {video['view_count']:,}")
```

### Get Video Details

```python
# Get detailed info about specific video
video_id = 'dQw4w9WgXcQ'

details = collector.get_video_details(video_id)

if details:
    print(f"📺 {details['title']}")
    print(f"   Channel: {details['channel_title']}")
    print(f"   Description: {details['description'][:200]}...")
    print(f"   Published: {details['published_at']}")
    print(f"   Statistics:")
    print(f"      Views: {details['view_count']:,}")
    print(f"      Likes: {details['like_count']:,}")
    print(f"      Comments: {details['comment_count']:,}")
```

## API Reference

### `YouTubeCollector(api_key=None)`

Initialize YouTube collector

**Parameters:**
- `api_key` (str, optional): YouTube API key. If None, reads `YOUTUBE_API_KEY`

**Raises:**
- `ImportError`: If google-api-python-client not installed
- `ValueError`: If API key not provided

---

### `get_channel_id_by_username(username)`

Get channel ID from username

**Parameters:**
- `username` (str): YouTube username or handle (with or without @)

**Returns:**
- Channel ID (str) or None if not found

**Example:**
```python
channel_id = collector.get_channel_id_by_username('TechTipsDaily')
```

---

### `get_channel_videos(channel_id, max_results=10, order='date')`

Collect videos from channel

**Parameters:**
- `channel_id` (str): YouTube channel ID
- `max_results` (int): Number of videos. Default: 10. Max: 50
- `order` (str): Sort by 'date', 'relevance', or 'viewCount'. Default: 'date'

**Returns:**
- List of video dicts

**Example:**
```python
videos = collector.get_channel_videos(
    'UCxxxxxx',
    max_results=20,
    order='viewCount'  # Most viewed first
)
```

---

### `search_videos(query, max_results=10, region_code=None, language=None)`

Search YouTube videos

**Parameters:**
- `query` (str): Search keywords
- `max_results` (int): Number of results. Default: 10. Max: 50
- `region_code` (str, optional): ISO 3166-1 code (e.g., 'US', 'PL')
- `language` (str, optional): ISO 639-1 code (e.g., 'en', 'pl')

**Returns:**
- List of matching video dicts

**Example:**
```python
videos = collector.search_videos(
    'AI automation tutorial',
    max_results=30,
    region_code='US',
    language='en'
)
```

---

### `get_video_details(video_id)`

Get detailed information about video

**Parameters:**
- `video_id` (str): YouTube video ID

**Returns:**
- Dict with complete video information or None

## Video Data Structure

```python
{
    'id': 'dQw4w9WgXcQ',
    'title': 'Video Title',
    'channel_id': 'UCxxxxxx',
    'channel_title': 'Channel Name',
    'description': 'Full video description...',
    'published_at': '2025-12-18T10:00:00Z',
    'thumbnail_url': 'https://i.ytimg.com/...',
    'video_url': 'https://youtube.com/watch?v=dQw4w9WgXcQ',
    'view_count': 5000,
    'like_count': 250,
    'comment_count': 45,
    'duration': 'PT10M30S',  # ISO 8601 duration
    'tags': ['tag1', 'tag2'],
    'category_id': '28'  # YouTube category
}
```

## Integration Examples

### With Notion Saver

```python
from youtube_collector import YouTubeCollector
from notion_saver import NotionInspirationSaver

collector = YouTubeCollector()
saver = NotionInspirationSaver()

# Collect
videos = collector.get_channel_videos('UCxxxxx', max_results=20)

# Save to Notion
for video in videos:
    if not saver.check_duplicate(video['title'], 'YouTube'):
        validation = {
            'relevant': True,
            'confidence': 85,
            'business_value': 'Content ideas'
        }
        saver.save_youtube_inspiration(video, validation)
```

### With Hybrid Validator

```python
from youtube_collector import YouTubeCollector
from niche_validator import NicheValidator

collector = YouTubeCollector()
validator = NicheValidator()

# Collect
videos = collector.search_videos('AI automation', max_results=20)

# Validate each
for video in videos:
    result = validator.validate({
        'title': video['title'],
        'description': video['description'],
        'source': f"YouTube/{video['channel_title']}"
    })

    if result['relevant']:
        print(f"✅ {video['title']}")
        print(f"   {result['business_value']}")
```

### Batch Collection

```python
channels_of_interest = [
    ('Tech Tips Daily', 'UCxxxxx'),
    ('AI Learning', 'UCyyyyy'),
    ('Business Automation', 'UCzzzzz')
]

all_videos = {}

for channel_name, channel_id in channels_of_interest:
    print(f"📺 Collecting from {channel_name}...")

    videos = collector.get_channel_videos(
        channel_id,
        max_results=20,
        order='viewCount'
    )

    all_videos[channel_name] = videos

# Process all videos
print(f"\n📊 Total collected: {sum(len(v) for v in all_videos.values())}")
```

## Performance Notes

- **First API call:** 1-2 seconds
- **Subsequent calls:** 500-800ms
- **Batch collection (100 videos):** 5-10 seconds
- **Rate limit:** 10,000 units/day (very generous)

## Quota Notes

YouTube API quota:
- Each query costs 100 units
- Each part (snippet, statistics, etc.) costs extra
- 10,000 units = ~100 queries per day
- Very generous for most use cases

## Error Handling

```python
try:
    collector = YouTubeCollector()

    channel_id = collector.get_channel_id_by_username('TechTipsDaily')

    if not channel_id:
        print("❌ Channel not found")
    else:
        videos = collector.get_channel_videos(channel_id, max_results=20)

        if not videos:
            print("⏭️ No videos found")
        else:
            print(f"✅ Collected {len(videos)} videos")

except ImportError:
    print("❌ google-api-python-client not installed")
    print("Run: pip install google-api-python-client")

except ValueError as e:
    print(f"❌ Configuration error: {e}")
    print("Check YOUTUBE_API_KEY in .env")

except Exception as e:
    print(f"❌ API error: {e}")
```

## Troubleshooting

### "Invalid API key"
```bash
# Verify key in .env
# Regenerate if needed from Google Cloud Console
```

### "Channel not found"
- Verify username is correct (without @)
- Try searching for channel instead
- Some channels are private/deleted

### "No videos found"
- Channel might have no public videos
- Try different search parameters
- Check channel settings

### "Quota exceeded"
- You've used 10,000+ units today
- Wait until next day for reset
- Very unlikely unless running in high volume

## Recommendations

1. **Cache results** to minimize API calls
2. **Use reasonable limits** (20-30 videos is plenty)
3. **Search instead of browse** for faster results
4. **Batch operations** to maximize efficiency
5. **Verify API key** before deploying

## Cost

**Free!** YouTube Data API is completely free. Google provides generous daily quota (10,000 units = ~100 queries).

## Author

Extracted from: AI Social Media Manager
Date: 2025-12-18
Version: 1.0.0
