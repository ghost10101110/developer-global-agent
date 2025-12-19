"""
YouTube API Integration - AI Social Media Manager

Collects videos from YouTube channels for inspiration

Uses YouTube Data API v3 (official, legal, free with quota)

Setup:
1. Create project: https://console.cloud.google.com/
2. Enable YouTube Data API v3
3. Create API Key (Credentials)
4. Add to .env: YOUTUBE_API_KEY='your-key-here'

Usage:
    collector = YouTubeCollector()
    videos = collector.get_channel_videos('UCxxxxxx', max_results=10)
"""

import os
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime

try:
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    YOUTUBE_AVAILABLE = True
except ImportError:
    YOUTUBE_AVAILABLE = False


class YouTubeCollector:
    """Collects YouTube videos for inspiration"""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize YouTube Collector

        Args:
            api_key: YouTube Data API v3 key (if None, loads from env)
        """
        if not YOUTUBE_AVAILABLE:
            raise ImportError(
                "Google API client not installed. Install with:\n"
                "pip install google-api-python-client"
            )

        self.api_key = api_key or os.getenv('YOUTUBE_API_KEY')

        if not self.api_key:
            raise ValueError(
                "YOUTUBE_API_KEY required in .env\n\n"
                "Setup:\n"
                "1. Go to: https://console.cloud.google.com/\n"
                "2. Create project\n"
                "3. Enable YouTube Data API v3\n"
                "4. Create credentials (API Key)\n"
                "5. Add to .env: YOUTUBE_API_KEY='your-key-here'"
            )

        # Build YouTube service
        self.youtube = build('youtube', 'v3', developerKey=self.api_key)

    def get_channel_id_by_username(self, username: str) -> Optional[str]:
        """
        Get channel ID from username or handle

        Args:
            username: YouTube username or handle (e.g., '@username')

        Returns:
            Channel ID or None if not found
        """
        try:
            # Try by username
            request = self.youtube.channels().list(
                part='id',
                forUsername=username.lstrip('@')
            )
            response = request.execute()

            if response.get('items'):
                return response['items'][0]['id']

            # Try by handle (newer method)
            request = self.youtube.search().list(
                part='snippet',
                q=username,
                type='channel',
                maxResults=1
            )
            response = request.execute()

            if response.get('items'):
                return response['items'][0]['snippet']['channelId']

            return None

        except HttpError as e:
            print(f"❌ Error getting channel ID: {e}")
            return None

    def get_channel_videos(
        self,
        channel_id: str,
        max_results: int = 10,
        order: str = 'date'
    ) -> List[Dict[str, Any]]:
        """
        Get recent videos from a YouTube channel

        Args:
            channel_id: YouTube channel ID (UCxxxxx)
            max_results: Number of videos to retrieve (default: 10)
            order: Sort order ('date', 'viewCount', 'rating')

        Returns:
            List of video data dicts
        """
        videos_data = []

        try:
            # Get uploads playlist ID
            request = self.youtube.channels().list(
                part='contentDetails',
                id=channel_id
            )
            response = request.execute()

            if not response.get('items'):
                print(f"❌ Channel not found: {channel_id}")
                return []

            uploads_playlist_id = response['items'][0]['contentDetails']['relatedPlaylists']['uploads']

            # Get videos from uploads playlist
            request = self.youtube.playlistItems().list(
                part='snippet,contentDetails',
                playlistId=uploads_playlist_id,
                maxResults=max_results
            )
            response = request.execute()

            video_ids = [item['contentDetails']['videoId'] for item in response.get('items', [])]

            if not video_ids:
                return []

            # Get video statistics
            request = self.youtube.videos().list(
                part='snippet,statistics,contentDetails',
                id=','.join(video_ids)
            )
            videos_response = request.execute()

            # Parse videos
            for video in videos_response.get('items', []):
                video_data = self._parse_video(video)
                videos_data.append(video_data)

            return videos_data

        except HttpError as e:
            raise Exception(f"Error collecting YouTube videos: {str(e)}")

    def _parse_video(self, video: Dict) -> Dict[str, Any]:
        """Parse YouTube API video object"""
        snippet = video.get('snippet', {})
        statistics = video.get('statistics', {})
        content_details = video.get('contentDetails', {})

        return {
            'id': video.get('id', ''),
            'title': snippet.get('title', ''),
            'description': snippet.get('description', ''),
            'channel_id': snippet.get('channelId', ''),
            'channel_title': snippet.get('channelTitle', ''),
            'published_at': snippet.get('publishedAt', ''),
            'thumbnail_url': snippet.get('thumbnails', {}).get('high', {}).get('url', ''),
            'video_url': f"https://www.youtube.com/watch?v={video.get('id', '')}",
            'duration': content_details.get('duration', ''),
            'view_count': int(statistics.get('viewCount', 0)),
            'like_count': int(statistics.get('likeCount', 0)),
            'comment_count': int(statistics.get('commentCount', 0)),
            'tags': snippet.get('tags', []),
            'category_id': snippet.get('categoryId', ''),
            'collected_at': datetime.utcnow().isoformat() + 'Z'
        }

    def get_channel_info(self, channel_id: str) -> Optional[Dict[str, Any]]:
        """
        Get channel information

        Args:
            channel_id: YouTube channel ID

        Returns:
            Channel info dict or None
        """
        try:
            request = self.youtube.channels().list(
                part='snippet,statistics',
                id=channel_id
            )
            response = request.execute()

            if not response.get('items'):
                return None

            channel = response['items'][0]
            snippet = channel.get('snippet', {})
            statistics = channel.get('statistics', {})

            return {
                'id': channel.get('id', ''),
                'title': snippet.get('title', ''),
                'description': snippet.get('description', ''),
                'custom_url': snippet.get('customUrl', ''),
                'published_at': snippet.get('publishedAt', ''),
                'thumbnail_url': snippet.get('thumbnails', {}).get('high', {}).get('url', ''),
                'subscriber_count': int(statistics.get('subscriberCount', 0)),
                'video_count': int(statistics.get('videoCount', 0)),
                'view_count': int(statistics.get('viewCount', 0))
            }

        except HttpError as e:
            print(f"❌ Error getting channel info: {e}")
            return None


# Example usage
if __name__ == '__main__':
    print("=" * 70)
    print("YOUTUBE API - TEST")
    print("=" * 70)

    api_key = os.getenv('YOUTUBE_API_KEY')

    if not api_key:
        print("\n❌ YOUTUBE_API_KEY not set in .env")
        print("\nSetup:")
        print("1. Go to: https://console.cloud.google.com/")
        print("2. Create project")
        print("3. Enable YouTube Data API v3")
        print("4. Create credentials (API Key)")
        print("5. Add to .env: YOUTUBE_API_KEY='your-key-here'")
        exit(1)

    try:
        collector = YouTubeCollector()
        print("✅ YouTube API connected")

        # Test with a popular AI channel
        channel_id = 'UCxxxxxx'  # Replace with actual channel ID
        print(f"\nTesting with channel: {channel_id}")

        videos = collector.get_channel_videos(channel_id, max_results=5)
        print(f"\n✅ Found {len(videos)} videos")

        for i, video in enumerate(videos, 1):
            print(f"\n[{i}] {video['title']}")
            print(f"    Views: {video['view_count']:,}")
            print(f"    Likes: {video['like_count']:,}")
            print(f"    URL: {video['video_url']}")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
