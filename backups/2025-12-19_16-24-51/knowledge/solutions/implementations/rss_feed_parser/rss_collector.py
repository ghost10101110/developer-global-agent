"""
RSS Feed Parser - AI Social Media Manager

Collects content from RSS feeds (blogs, Medium, Substack)

Usage:
    parser = RSSCollector()
    items = parser.collect_from_feed('https://example.com/feed')
    parser.save_to_knowledge_base(items)
"""

import feedparser
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup
import hashlib


class RSSCollector:
    """Collects and parses RSS feeds"""

    def __init__(self, knowledge_base_path: Optional[str] = None):
        """
        Initialize RSS Collector

        Args:
            knowledge_base_path: Path to .claude/knowledge/ directory
        """
        if knowledge_base_path is None:
            # Auto-detect
            current = Path.cwd()
            while current != current.parent:
                kb_path = current / '.claude' / 'knowledge'
                if kb_path.exists():
                    knowledge_base_path = str(kb_path)
                    break
                current = current.parent

        if knowledge_base_path is None:
            raise FileNotFoundError("Could not find .claude/knowledge/ directory")

        self.kb_path = Path(knowledge_base_path)
        self.inspiration_path = self.kb_path / 'inspiration' / 'rss'
        self.inspiration_path.mkdir(parents=True, exist_ok=True)

    def collect_from_feed(
        self,
        feed_url: str,
        max_items: int = 20,
        include_content: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Collect items from RSS feed

        Args:
            feed_url: URL of the RSS feed
            max_items: Maximum number of items to collect
            include_content: If True, includes full content/summary

        Returns:
            List of feed items with metadata

        Raises:
            Exception: If feed cannot be parsed
        """
        try:
            feed = feedparser.parse(feed_url)

            if feed.bozo and not feed.entries:
                raise Exception(f"Failed to parse feed: {feed.bozo_exception}")

            items = []

            for entry in feed.entries[:max_items]:
                item = self._parse_entry(entry, feed, include_content)
                items.append(item)

            return items

        except Exception as e:
            raise Exception(f"Error collecting from feed {feed_url}: {str(e)}")

    def _parse_entry(
        self,
        entry: Any,
        feed: Any,
        include_content: bool
    ) -> Dict[str, Any]:
        """Parse individual feed entry"""

        # Extract title
        title = entry.get('title', 'Untitled')

        # Extract link
        link = entry.get('link', '')

        # Extract published date
        published = None
        if hasattr(entry, 'published_parsed') and entry.published_parsed:
            published = datetime(*entry.published_parsed[:6]).isoformat() + 'Z'
        elif hasattr(entry, 'updated_parsed') and entry.updated_parsed:
            published = datetime(*entry.updated_parsed[:6]).isoformat() + 'Z'
        else:
            published = datetime.utcnow().isoformat() + 'Z'

        # Extract author
        author = entry.get('author', feed.feed.get('title', 'Unknown'))

        # Extract content/summary
        content = ''
        if include_content:
            if hasattr(entry, 'content') and entry.content:
                content = entry.content[0].value
            elif hasattr(entry, 'summary'):
                content = entry.summary
            else:
                content = entry.get('description', '')

            # Clean HTML from content
            content = self._clean_html(content)

        # Extract tags/categories
        tags = []
        if hasattr(entry, 'tags'):
            tags = [tag.term for tag in entry.tags]

        # Generate unique ID
        item_id = self._generate_id(feed_url, link, title)

        return {
            'id': item_id,
            'title': title,
            'link': link,
            'published': published,
            'author': author,
            'content': content,
            'tags': tags,
            'source': feed.feed.get('title', feed_url),
            'source_url': feed_url,
            'collected_at': datetime.utcnow().isoformat() + 'Z'
        }

    def _clean_html(self, html_text: str) -> str:
        """Remove HTML tags and clean text"""
        if not html_text:
            return ''

        soup = BeautifulSoup(html_text, 'html.parser')

        # Remove script and style elements
        for script in soup(['script', 'style']):
            script.decompose()

        # Get text
        text = soup.get_text()

        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split('  '))
        text = ' '.join(chunk for chunk in chunks if chunk)

        return text

    def _generate_id(self, feed_url: str, link: str, title: str) -> str:
        """Generate unique ID for RSS item"""
        unique_string = f"{feed_url}:{link}:{title}"
        hash_object = hashlib.md5(unique_string.encode())
        return f"rss_{hash_object.hexdigest()[:12]}"

    def save_to_knowledge_base(self, items: List[Dict[str, Any]], feed_id: str) -> str:
        """
        Save collected items to knowledge base

        Args:
            items: List of RSS items
            feed_id: ID of the feed (e.g., 'rss_001')

        Returns:
            Path to saved file
        """
        if not items:
            return None

        # Create filename based on feed and date
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        filename = f"{feed_id}_{timestamp}.json"
        file_path = self.inspiration_path / filename

        # Prepare data structure
        data = {
            'version': '1.0.0',
            'feed_id': feed_id,
            'collected_at': datetime.utcnow().isoformat() + 'Z',
            'total_items': len(items),
            'items': items
        }

        # Save to file
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        # Update inspiration index
        self._update_inspiration_index(len(items))

        return str(file_path)

    def _update_inspiration_index(self, new_items_count: int) -> None:
        """Update inspiration/_index.json with new RSS items count"""
        index_path = self.kb_path / 'inspiration' / '_index.json'

        if index_path.exists():
            with open(index_path, 'r', encoding='utf-8') as f:
                index = json.load(f)
        else:
            index = {
                'version': '1.0.0',
                'last_updated': None,
                'total_items': 0,
                'sources': {'emails': 0, 'instagram': 0, 'web': 0, 'rss': 0}
            }

        # Update counts
        index['sources']['rss'] = index['sources'].get('rss', 0) + new_items_count
        index['total_items'] = sum(index['sources'].values())
        index['last_updated'] = datetime.utcnow().isoformat() + 'Z'
        index['last_collection'] = datetime.utcnow().isoformat() + 'Z'

        # Save updated index
        with open(index_path, 'w', encoding='utf-8') as f:
            json.dump(index, f, indent=2, ensure_ascii=False)

    def collect_all_feeds(self, feeds_config: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Collect from all configured RSS feeds

        Args:
            feeds_config: List of feed configurations from sources/rss_feeds.json

        Returns:
            Summary of collection results
        """
        results = {
            'success': [],
            'failed': [],
            'total_items': 0
        }

        for feed_config in feeds_config:
            if not feed_config.get('active', True):
                continue

            feed_id = feed_config['id']
            feed_url = feed_config['url']
            feed_name = feed_config.get('name', feed_url)

            try:
                items = self.collect_from_feed(feed_url)
                file_path = self.save_to_knowledge_base(items, feed_id)

                results['success'].append({
                    'feed_id': feed_id,
                    'name': feed_name,
                    'url': feed_url,
                    'items_collected': len(items),
                    'file_path': file_path
                })
                results['total_items'] += len(items)

            except Exception as e:
                results['failed'].append({
                    'feed_id': feed_id,
                    'name': feed_name,
                    'url': feed_url,
                    'error': str(e)
                })

        return results


# Example usage
if __name__ == '__main__':
    # Demo
    collector = RSSCollector()

    # Example feed
    feed_url = 'https://medium.com/feed/@productivityhub'

    try:
        print(f"Collecting from: {feed_url}")
        items = collector.collect_from_feed(feed_url, max_items=5)

        print(f"\nCollected {len(items)} items:")
        for item in items:
            print(f"- {item['title']}")
            print(f"  Published: {item['published']}")
            print(f"  Link: {item['link']}")
            print(f"  Content preview: {item['content'][:100]}...")
            print()

    except Exception as e:
        print(f"Error: {e}")
