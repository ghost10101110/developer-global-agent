"""
Notion Inspirations Integration - AI Social Media Manager

Save collected inspirations (newsletters, Instagram posts) to Notion database.

Features:
- Save email inspirations with full metadata
- Save Instagram posts with engagement data
- Map validation results (business value, content angle)
- Deduplication check
- Update existing inspirations

Usage:
    saver = NotionInspirationSaver()
    page_id = saver.save_email_inspiration(email_data, validation_result)
    page_id = saver.save_instagram_inspiration(post_data, validation_result)
"""

import os
import json
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime

try:
    from notion_client import Client
    NOTION_AVAILABLE = True
except ImportError:
    NOTION_AVAILABLE = False
    print("⚠️ notion-client not installed. Install with: pip install notion-client")


class NotionInspirationSaver:
    """Save inspirations to Notion database"""

    def __init__(self, api_key: Optional[str] = None, database_id: Optional[str] = None):
        """
        Initialize Notion Inspiration Saver

        Args:
            api_key: Notion integration token (if None, loads from env)
            database_id: Notion database ID (if None, loads from env)
        """
        if not NOTION_AVAILABLE:
            raise ImportError("notion-client library not installed")

        self.api_key = api_key or os.getenv('NOTION_API_KEY')
        self.database_id = database_id or os.getenv('NOTION_DATABASE_ID')

        if not self.api_key:
            raise ValueError("NOTION_API_KEY required in .env")

        if not self.database_id:
            raise ValueError("NOTION_DATABASE_ID required in .env")

        self.client = Client(auth=self.api_key, notion_version="2022-06-28")

        print(f"✅ Notion client initialized")
        print(f"   Database: {self.database_id}")

    def save_email_inspiration(
        self,
        email: Dict[str, Any],
        validation: Dict[str, Any],
        status: str = "💡 Idea"
    ) -> str:
        """
        Save email/newsletter inspiration to Notion

        Args:
            email: Email data from GmailCollector
            validation: Validation result from NicheValidator
            status: Initial status (default: "💡 Idea")

        Returns:
            Notion page ID
        """
        # Extract email data
        title = email.get('subject', 'Untitled Email')
        sender = email.get('sender', 'Unknown')
        date_received = email.get('date_str', '')
        body = email.get('body', '')
        body_preview = email.get('body_preview', '')
        links = email.get('links', [])
        email_id = email.get('id', '')

        # Extract validation data
        business_value = validation.get('business_value', '')
        content_angle = validation.get('content_angle', '')
        confidence = validation.get('confidence', 0)
        validation_method = validation.get('method', 'unknown')

        # Parse sender name and email
        sender_name, sender_email = self._parse_sender(sender)

        # Build Notion properties (for DB1: Collected Content - RAW)
        properties = {
            # PODSTAWOWE
            "Title": {
                "title": [{"type": "text", "text": {"content": title[:2000]}}]
            },

            "Full Content": {
                "rich_text": [{"type": "text", "text": {"content": self._truncate_text(body, 1990)}}] if body else []
            },

            "Preview": {
                "rich_text": [{"type": "text", "text": {"content": self._truncate_text(body_preview, 190)}}] if body_preview else []
            },

            # ŹRÓDŁO
            "Source Type": {
                "select": {"name": "Newsletter"}
            },

            "Source Name": {
                "rich_text": [{"type": "text", "text": {"content": sender_name[:2000]}}]
            },

            "Source Email": {
                "rich_text": [{"type": "text", "text": {"content": sender_email[:2000]}}]
            },

            "Source URL": {
                "url": links[0] if links else None
            },

            "Collected Date": {
                "date": {"start": datetime.now().date().isoformat()}
            },

            "Published Date": {
                "date": {"start": self._parse_email_date(date_received)} if date_received else None
            },

            # STATUS
            "Status": {
                "select": {"name": status}
            },

            # STATS (initially 0, will be updated after analysis)
            "Inspirations Count": {
                "number": 0
            }
        }

        # Build page content (blocks)
        blocks = []

        # Add body preview
        if body_preview:
            blocks.append({
                "object": "block",
                "type": "heading_2",
                "heading_2": {
                    "rich_text": [{"type": "text", "text": {"content": "📧 Email Preview"}}]
                }
            })

            # Split into chunks (Notion limit: 2000 chars)
            chunks = self._split_text(body_preview, 1900)
            for chunk in chunks:
                blocks.append({
                    "object": "block",
                    "type": "paragraph",
                    "paragraph": {
                        "rich_text": [{"type": "text", "text": {"content": chunk}}]
                    }
                })

        # Add links if any
        if links:
            blocks.append({
                "object": "block",
                "type": "heading_2",
                "heading_2": {
                    "rich_text": [{"type": "text", "text": {"content": f"🔗 Links ({len(links)})"}}]
                }
            })

            # Add first 10 links
            for link in links[:10]:
                blocks.append({
                    "object": "block",
                    "type": "paragraph",
                    "paragraph": {
                        "rich_text": [{"type": "text", "text": {"content": link, "link": {"url": link}}}]
                    }
                })

        # Add metadata
        metadata_lines = [
            f"📨 From: {sender_email}",
            f"📅 Received: {date_received}",
            f"🎯 Validation: {validation_method} ({confidence}%)",
            f"🆔 Email ID: {email_id}"
        ]

        blocks.append({
            "object": "block",
            "type": "callout",
            "callout": {
                "rich_text": [{"type": "text", "text": {"content": "\n".join(metadata_lines)}}],
                "icon": {"emoji": "ℹ️"}
            }
        })

        # Create page
        try:
            page = self.client.pages.create(
                parent={"database_id": self.database_id},
                properties=properties,
                children=blocks[:100]  # Notion limit: 100 blocks
            )

            page_id = page["id"]
            print(f"✅ Saved to Notion: {title[:60]}")
            print(f"   Page ID: {page_id}")
            return page_id

        except Exception as e:
            print(f"❌ Error saving to Notion: {e}")
            raise

    def save_instagram_inspiration(
        self,
        post: Dict[str, Any],
        validation: Dict[str, Any],
        status: str = "💡 Idea"
    ) -> str:
        """
        Save Instagram post inspiration to Notion

        Args:
            post: Instagram post data from InstagramCollector
            validation: Validation result from NicheValidator
            status: Initial status (default: "💡 Idea")

        Returns:
            Notion page ID
        """
        # Extract Instagram data
        caption = post.get('caption', 'No caption')
        username = post.get('username', 'unknown')
        media_type = post.get('media_type', 'UNKNOWN')
        permalink = post.get('permalink', '')
        timestamp = post.get('timestamp', '')
        post_id = post.get('id', '')

        # Engagement metrics
        like_count = post.get('like_count', 0)
        comments_count = post.get('comments_count', 0)
        shares_count = post.get('shares_count', 0)
        saves_count = post.get('saves_count', 0)

        # Validation data
        business_value = validation.get('business_value', '')
        content_angle = validation.get('content_angle', '')
        confidence = validation.get('confidence', 0)

        # Build Notion properties (for DB1: Collected Content - RAW)
        properties = {
            # PODSTAWOWE
            "Title": {
                "title": [{"type": "text", "text": {"content": caption[:100] or "Instagram Post"}}]
            },

            "Full Content": {
                "rich_text": [{"type": "text", "text": {"content": self._truncate_text(caption, 1990)}}] if caption else []
            },

            "Preview": {
                "rich_text": [{"type": "text", "text": {"content": self._truncate_text(caption, 190) if caption else "Instagram Post"}}]
            },

            # ŹRÓDŁO
            "Source Type": {
                "select": {"name": "Instagram"}
            },

            "Source Name": {
                "rich_text": [{"type": "text", "text": {"content": f"@{username}"}}]
            },

            "Source Email": {
                "rich_text": []  # Empty for Instagram
            },

            "Source URL": {
                "url": permalink if permalink else None
            },

            "Collected Date": {
                "date": {"start": datetime.now().date().isoformat()}
            },

            "Published Date": {
                "date": {"start": self._parse_iso_date(timestamp)} if timestamp else None
            },

            # STATUS
            "Status": {
                "select": {"name": status}
            },

            # STATS
            "Inspirations Count": {
                "number": 0
            },

            # ENGAGEMENT
            "Likes": {
                "number": like_count
            },

            "Comments": {
                "number": comments_count
            },

            "Saves": {
                "number": saves_count
            },

            "Shares": {
                "number": shares_count
            }
        }

        # Build page content
        blocks = []

        # Add caption
        if caption:
            blocks.append({
                "object": "block",
                "type": "heading_2",
                "heading_2": {
                    "rich_text": [{"type": "text", "text": {"content": "📸 Caption"}}]
                }
            })

            chunks = self._split_text(caption, 1900)
            for chunk in chunks:
                blocks.append({
                    "object": "block",
                    "type": "paragraph",
                    "paragraph": {
                        "rich_text": [{"type": "text", "text": {"content": chunk}}]
                    }
                })

        # Add permalink
        if permalink:
            blocks.append({
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [{
                        "type": "text",
                        "text": {"content": "View on Instagram", "link": {"url": permalink}}
                    }]
                }
            })

        # Add metadata
        metadata_lines = [
            f"👤 Account: @{username}",
            f"📊 Type: {media_type}",
            f"💖 Likes: {like_count:,}",
            f"💬 Comments: {comments_count:,}",
            f"📅 Posted: {timestamp}",
            f"🎯 Validation: {confidence}%",
            f"🆔 Post ID: {post_id}"
        ]

        blocks.append({
            "object": "block",
            "type": "callout",
            "callout": {
                "rich_text": [{"type": "text", "text": {"content": "\n".join(metadata_lines)}}],
                "icon": {"emoji": "ℹ️"}
            }
        })

        # Create page
        try:
            page = self.client.pages.create(
                parent={"database_id": self.database_id},
                properties=properties,
                children=blocks[:100]
            )

            page_id = page["id"]
            print(f"✅ Saved to Notion: {caption[:60] or 'Instagram Post'}")
            print(f"   Page ID: {page_id}")
            return page_id

        except Exception as e:
            print(f"❌ Error saving to Notion: {e}")
            raise

    def save_youtube_inspiration(
        self,
        video: Dict[str, Any],
        validation: Dict[str, Any],
        status: str = "💡 Idea"
    ) -> str:
        """
        Save YouTube video inspiration to Notion

        Args:
            video: YouTube video data from YouTubeCollector
            validation: Validation result from NicheValidator
            status: Initial status (default: "💡 Idea")

        Returns:
            Notion page ID
        """
        # Extract YouTube data
        title = video.get('title', 'Untitled Video')
        channel_title = video.get('channel_title', 'Unknown')
        description = video.get('description', '')
        video_url = video.get('video_url', '')
        published_at = video.get('published_at', '')
        video_id = video.get('id', '')

        # Engagement metrics
        view_count = video.get('view_count', 0)
        like_count = video.get('like_count', 0)
        comment_count = video.get('comment_count', 0)

        # Validation data
        business_value = validation.get('business_value', '')
        content_angle = validation.get('content_angle', '')
        confidence = validation.get('confidence', 0)

        # Build Notion properties (for DB1: Collected Content - RAW)
        properties = {
            # PODSTAWOWE
            "Title": {
                "title": [{"type": "text", "text": {"content": title[:2000]}}]
            },

            "Full Content": {
                "rich_text": [{"type": "text", "text": {"content": (description[:1500] + "...") if len(description) > 1500 else description}}] if description else []
            },

            "Preview": {
                "rich_text": [{"type": "text", "text": {"content": self._truncate_text(description, 190) if description else title[:190]}}]
            },

            # ŹRÓDŁO
            "Source Type": {
                "select": {"name": "YouTube"}
            },

            "Source Name": {
                "rich_text": [{"type": "text", "text": {"content": channel_title[:2000]}}]
            },

            "Source Email": {
                "rich_text": []  # Empty for YouTube
            },

            "Source URL": {
                "url": video_url if video_url else None
            },

            "Collected Date": {
                "date": {"start": datetime.now().date().isoformat()}
            },

            "Published Date": {
                "date": {"start": self._parse_iso_date(published_at)} if published_at else None
            },

            # STATUS
            "Status": {
                "select": {"name": status}
            },

            # STATS
            "Inspirations Count": {
                "number": 0
            },

            # ENGAGEMENT
            "Likes": {
                "number": like_count
            },

            "Comments": {
                "number": comment_count
            },

            "Saves": {
                "number": 0  # YouTube doesn't have saves
            },

            "Shares": {
                "number": 0  # YouTube API doesn't provide share count
            }
        }

        # Build page content
        blocks = []

        # Add description
        if description:
            blocks.append({
                "object": "block",
                "type": "heading_2",
                "heading_2": {
                    "rich_text": [{"type": "text", "text": {"content": "📺 Description"}}]
                }
            })

            chunks = self._split_text(description, 1900)
            for chunk in chunks[:5]:  # Limit to 5 chunks
                blocks.append({
                    "object": "block",
                    "type": "paragraph",
                    "paragraph": {
                        "rich_text": [{"type": "text", "text": {"content": chunk}}]
                    }
                })

        # Add video link
        if video_url:
            blocks.append({
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [{
                        "type": "text",
                        "text": {"content": "Watch on YouTube", "link": {"url": video_url}}
                    }]
                }
            })

        # Add metadata
        metadata_lines = [
            f"📺 Channel: {channel_title}",
            f"👁️ Views: {view_count:,}",
            f"💖 Likes: {like_count:,}",
            f"💬 Comments: {comment_count:,}",
            f"📅 Published: {published_at}",
            f"🎯 Validation: {confidence}%",
            f"🆔 Video ID: {video_id}"
        ]

        blocks.append({
            "object": "block",
            "type": "callout",
            "callout": {
                "rich_text": [{"type": "text", "text": {"content": "\n".join(metadata_lines)}}],
                "icon": {"emoji": "ℹ️"}
            }
        })

        # Create page
        try:
            page = self.client.pages.create(
                parent={"database_id": self.database_id},
                properties=properties,
                children=blocks[:100]
            )

            page_id = page["id"]
            print(f"✅ Saved to Notion: {title[:60]}")
            print(f"   Page ID: {page_id}")
            return page_id

        except Exception as e:
            print(f"❌ Error saving to Notion: {e}")
            raise

    def check_duplicate(self, title: str, source_type: str) -> Optional[str]:
        """
        Check if inspiration already exists in database

        Args:
            title: Title to search for
            source_type: Source type (Newsletter/Instagram/RSS Feed/Web Article/Manual)

        Returns:
            Page ID if found, None otherwise
        """
        try:
            # Query database using request method (more compatible)
            results = self.client.request(
                path=f"databases/{self.database_id}/query",
                method="POST",
                body={
                    "filter": {
                        "and": [
                            {
                                "property": "Title",
                                "title": {"contains": title}
                            },
                            {
                                "property": "Source Type",
                                "select": {"equals": source_type}
                            }
                        ]
                    },
                    "page_size": 1
                }
            )

            if results.get("results"):
                return results["results"][0]["id"]

            return None

        except Exception as e:
            print(f"⚠️ Error checking duplicate: {e}")
            return None

    def get_latest_from_source(self, source_type: str, source_name: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Get the most recent item from a specific source

        Args:
            source_type: Source type (Newsletter/YouTube/Instagram/etc)
            source_name: Optional source name (e.g., email address or channel name)

        Returns:
            Dict with item info including collected_date, or None if no items found
        """
        try:
            filter_obj = {
                "property": "Source Type",
                "select": {"equals": source_type}
            }

            # Build filter
            if source_name:
                # For Newsletter, search by Source Email (more reliable)
                if source_type == "Newsletter":
                    search_property = "Source Email"
                else:
                    search_property = "Source Name"

                filter_obj = {
                    "and": [
                        filter_obj,
                        {
                            "property": search_property,
                            "rich_text": {"contains": source_name}
                        }
                    ]
                }

            results = self.client.request(
                path=f"databases/{self.database_id}/query",
                method="POST",
                body={
                    "filter": filter_obj,
                    "sorts": [
                        {
                            "property": "Collected Date",
                            "direction": "descending"
                        }
                    ],
                    "page_size": 1
                }
            )

            if results.get("results"):
                item = results["results"][0]
                props = item.get("properties", {})
                collected_date = props.get("Collected Date", {}).get("date", {}).get("start")
                return {
                    "page_id": item["id"],
                    "collected_date": collected_date,
                    "title": props.get("Title", {}).get("title", [{}])[0].get("text", {}).get("content", "")
                }

            return None

        except Exception as e:
            print(f"⚠️ Error getting latest from source: {e}")
            return None

    def has_source_items(self, source_type: str, source_name: Optional[str] = None) -> bool:
        """
        Check if database has any items from a specific source

        Args:
            source_type: Source type (Newsletter/YouTube/Instagram/etc)
            source_name: Optional source name filter

        Returns:
            True if items exist, False otherwise
        """
        latest = self.get_latest_from_source(source_type, source_name)
        return latest is not None

    def _parse_sender(self, sender: str) -> tuple:
        """
        Parse sender string to name and email

        Args:
            sender: Sender string (e.g., "John Doe <john@example.com>")

        Returns:
            Tuple of (name, email)
        """
        import re

        # Try to extract name and email
        match = re.match(r'(.+?)\s*<(.+?)>', sender)

        if match:
            name = match.group(1).strip()
            email = match.group(2).strip()
            return (name, email)
        else:
            # No name, just email
            return (sender, sender)

    def _split_text(self, text: str, max_length: int = 1900) -> List[str]:
        """Split text into chunks for Notion blocks (safely truncated)"""
        if len(text) <= max_length:
            return [text]

        chunks = []
        current_chunk = ""

        paragraphs = text.split('\n')

        for para in paragraphs:
            # If single paragraph is too long, truncate it
            if len(para) > max_length:
                para = para[:max_length - 3] + "..."

            if len(current_chunk) + len(para) + 1 <= max_length:
                current_chunk += para + "\n"
            else:
                if current_chunk:
                    chunk_str = current_chunk.strip()
                    # Ensure chunk doesn't exceed max_length
                    if len(chunk_str) > max_length:
                        chunk_str = chunk_str[:max_length - 3] + "..."
                    chunks.append(chunk_str)
                current_chunk = para + "\n"

        if current_chunk:
            chunk_str = current_chunk.strip()
            # Ensure final chunk doesn't exceed max_length
            if len(chunk_str) > max_length:
                chunk_str = chunk_str[:max_length - 3] + "..."
            chunks.append(chunk_str)

        return chunks

    def _score_to_rating(self, score: int) -> str:
        """Convert validation score (0-100) to star rating"""
        if score >= 90:
            return "⭐⭐⭐⭐⭐"
        elif score >= 75:
            return "⭐⭐⭐⭐"
        elif score >= 60:
            return "⭐⭐⭐"
        elif score >= 40:
            return "⭐⭐"
        else:
            return "⭐"

    def _parse_email_date(self, date_str: str) -> str:
        """
        Parse email date to ISO format (YYYY-MM-DD)

        Args:
            date_str: Date string in RFC 2822 or ISO format

        Returns:
            ISO format date string (YYYY-MM-DD)
        """
        try:
            from email.utils import parsedate_to_datetime
            # Try parsing as RFC 2822
            dt = parsedate_to_datetime(date_str)
            return dt.date().isoformat()
        except:
            try:
                # Try parsing as ISO format
                if 'T' in date_str:
                    return date_str.split('T')[0]
                # Last resort: try to extract first 10 chars if already ISO-like
                if len(date_str) >= 10 and date_str[4] == '-' and date_str[7] == '-':
                    return date_str[:10]
            except:
                pass
        return datetime.now().date().isoformat()

    def _parse_iso_date(self, date_str: str) -> str:
        """
        Extract ISO date (YYYY-MM-DD) from ISO datetime string

        Args:
            date_str: ISO datetime string (e.g., "2025-12-17T14:30:00Z")

        Returns:
            ISO format date string (YYYY-MM-DD)
        """
        if not date_str:
            return datetime.now().date().isoformat()
        try:
            # Extract first 10 characters if ISO format
            if len(date_str) >= 10 and date_str[4] == '-' and date_str[7] == '-':
                return date_str[:10]
            # Parse full ISO datetime
            from datetime import datetime as dt
            parsed = dt.fromisoformat(date_str.replace('Z', '+00:00'))
            return parsed.date().isoformat()
        except:
            pass
        return datetime.now().date().isoformat()

    def _truncate_text(self, text: str, max_length: int = 1900) -> str:
        """
        Safely truncate text to Notion's limits

        Args:
            text: Text to truncate
            max_length: Maximum length (should be < 2000 for rich_text)

        Returns:
            Truncated text with ellipsis if needed
        """
        if not text:
            return ""

        # Account for "..." (3 chars)
        safe_length = max_length - 3

        if len(text) <= safe_length:
            return text

        # Truncate to safe length and add ellipsis
        truncated = text[:safe_length]

        # Ensure we don't exceed max_length even with ellipsis
        if len(truncated) + 3 > max_length:
            truncated = text[:max_length - 3]

        return truncated + "..."


# Example usage and testing
if __name__ == '__main__':
    print("=" * 70)
    print("NOTION INSPIRATIONS - TEST")
    print("=" * 70)

    # Check configuration
    api_key = os.getenv('NOTION_API_KEY')
    database_id = os.getenv('NOTION_DATABASE_ID')

    if not api_key:
        print("\n❌ NOTION_API_KEY not set in .env")
        exit(1)

    if not database_id:
        print("\n❌ NOTION_DATABASE_ID not set in .env")
        exit(1)

    try:
        # Initialize saver
        saver = NotionInspirationSaver()

        # Test email inspiration
        print("\n" + "=" * 70)
        print("TEST 1: Save Email Inspiration")
        print("=" * 70)

        test_email = {
            'id': 'test_email_123',
            'subject': 'ChatGPT for Legal Document Automation',
            'sender': 'AI Newsletter <newsletter@example.com>',
            'date_str': '2025-12-15',
            'body': 'Full email body here...',
            'body_preview': 'How law firms can save 5 hours daily using ChatGPT for document automation...',
            'links': ['https://example.com/article', 'https://example.com/demo']
        }

        test_validation = {
            'relevant': True,
            'confidence': 95,
            'method': 'keyword',
            'business_value': 'Kancelarie mogą automatyzować przygotowanie pism procesowych',
            'content_angle': 'Jak ChatGPT pomaga kancelariom oszczędzać 5h dziennie'
        }

        page_id = saver.save_email_inspiration(test_email, test_validation)
        print(f"\n✅ Email saved! Page ID: {page_id}")

        print("\n" + "=" * 70)
        print("TEST COMPLETE")
        print("=" * 70)

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
