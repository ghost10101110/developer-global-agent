"""
Instagram API Integration - AI Social Media Manager

Collects content from Instagram for inspiration and publishes content

Uses:
- Instagram Graph API (official - for authorized business accounts)
- Instagrapi (unofficial - for scraping public profiles)

Usage:
    # Collect inspiration
    collector = InstagramCollector(method='graph_api', access_token='...')
    posts = collector.collect_from_account('username', count=20)

    # Publish content
    publisher = InstagramPublisher(access_token='...')
    post_id = publisher.publish_post(image_path, caption)
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
import hashlib
import time


class InstagramCollector:
    """Collects Instagram content for inspiration"""

    def __init__(
        self,
        method: str = 'graph_api',
        access_token: Optional[str] = None,
        knowledge_base_path: Optional[str] = None
    ):
        """
        Initialize Instagram Collector

        Args:
            method: 'graph_api' or 'instagrapi' (scraping)
            access_token: Instagram Graph API access token (for graph_api method)
            knowledge_base_path: Path to .claude/knowledge/ directory
        """
        self.method = method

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
        self.inspiration_path = self.kb_path / 'inspiration' / 'instagram'
        self.inspiration_path.mkdir(parents=True, exist_ok=True)

        # Initialize method
        if method == 'graph_api':
            self._init_graph_api(access_token)
        elif method == 'instagrapi':
            self._init_instagrapi()
        else:
            raise ValueError(f"Unsupported method: {method}. Use 'graph_api' or 'instagrapi'.")

    def _init_graph_api(self, access_token: Optional[str] = None):
        """Initialize Instagram Graph API

        Supports two setup modes:
        1. Direct access via Page ID (for Business Manager Pages)
        2. Classic access via /me/accounts (for personal Pages)
        """
        try:
            import facebook  # python-facebook-api (facebook-sdk)
            self.facebook = facebook

            if not access_token:
                access_token = os.getenv('INSTAGRAM_ACCESS_TOKEN')

            if not access_token:
                raise ValueError(
                    "Instagram access token required. "
                    "Get it from: https://developers.facebook.com/\n"
                    "Run setup wizard: python scripts/setup_instagram.py"
                )

            self.graph = facebook.GraphAPI(access_token=access_token, version='3.0')
            self.access_token = access_token

            # Check for Instagram Account ID (direct access mode)
            self.instagram_account_id = os.getenv('INSTAGRAM_ACCOUNT_ID')

            if self.instagram_account_id:
                # Mode 1: Direct access via Page ID (Business Manager)
                print(f"ℹ️  Using direct Instagram Account access (ID: {self.instagram_account_id})")
            else:
                # Mode 2: Try to get Instagram Account via /me/accounts (classic)
                print("ℹ️  INSTAGRAM_ACCOUNT_ID not found, trying /me/accounts...")
                try:
                    accounts = self.graph.get_connections(
                        id='me',
                        connection_name='accounts',
                        fields='instagram_business_account'
                    )

                    pages = accounts.get('data', [])
                    if pages:
                        # Find first page with Instagram account
                        for page in pages:
                            ig_account = page.get('instagram_business_account')
                            if ig_account:
                                self.instagram_account_id = ig_account.get('id')
                                print(f"✅ Found Instagram Account via /me/accounts (ID: {self.instagram_account_id})")
                                break

                    if not self.instagram_account_id:
                        raise ValueError(
                            "No Instagram Business Account found.\n\n"
                            "Options:\n"
                            "1. If your Page is in Business Manager:\n"
                            "   Run: python scripts/setup_instagram.py\n"
                            "   This will set INSTAGRAM_ACCOUNT_ID in .env\n\n"
                            "2. Or use Instagrapi instead:\n"
                            "   method='instagrapi' (no Facebook Page needed)"
                        )
                except Exception as e:
                    raise ValueError(
                        f"Cannot access Instagram Account: {str(e)}\n\n"
                        "Solutions:\n"
                        "1. Run setup wizard: python scripts/setup_instagram.py\n"
                        "2. Or use Instagrapi: method='instagrapi'"
                    )

        except ImportError:
            raise ImportError(
                "Facebook SDK not installed. Install with: pip install facebook-sdk"
            )

    def _init_instagrapi(self):
        """Initialize Instagrapi (scraping)"""
        try:
            from instagrapi import Client
            self.instagrapi_client = Client()

            # Optionally login (for more access, but increases risk of bans)
            # username = os.getenv('INSTAGRAM_USERNAME')
            # password = os.getenv('INSTAGRAM_PASSWORD')
            # if username and password:
            #     self.instagrapi_client.login(username, password)

        except ImportError:
            raise ImportError(
                "Instagrapi not installed. Install with: pip install instagrapi"
            )

    def collect_from_account(
        self,
        username: str,
        count: int = 20,
        content_type: str = 'all'
    ) -> List[Dict[str, Any]]:
        """
        Collect posts from Instagram account

        Args:
            username: Instagram username (without @)
            count: Number of posts to collect
            content_type: 'all', 'reels', 'posts', 'igtv'

        Returns:
            List of post data dicts
        """
        if self.method == 'graph_api':
            return self._collect_graph_api(username, count, content_type)
        elif self.method == 'instagrapi':
            return self._collect_instagrapi(username, count, content_type)

    def _collect_graph_api(
        self,
        username: str,
        count: int,
        content_type: str
    ) -> List[Dict[str, Any]]:
        """Collect using Instagram Graph API

        Note: This collects from YOUR OWN Instagram Business Account.
        To collect from other accounts, they must also be Business Accounts
        connected to your app.
        """
        posts_data = []

        try:
            # Use the Instagram Account ID set during initialization
            account_id = self.instagram_account_id

            if not account_id:
                raise ValueError(
                    "Instagram Account ID not found. "
                    "Run setup wizard: python scripts/setup_instagram.py"
                )

            # Get media
            fields = 'id,caption,media_type,media_url,permalink,timestamp,like_count,comments_count'
            media = self.graph.get_connections(
                id=account_id,
                connection_name='media',
                fields=fields,
                limit=count
            )

            for item in media.get('data', []):
                post_data = self._parse_graph_api_media(item, username)

                # Filter by content type
                if content_type != 'all':
                    media_type = item.get('media_type', '').lower()
                    if content_type == 'reels' and media_type != 'video':
                        continue
                    elif content_type == 'posts' and media_type not in ['image', 'carousel_album']:
                        continue

                posts_data.append(post_data)

            return posts_data

        except Exception as e:
            raise Exception(f"Error collecting from Instagram Graph API: {str(e)}")

    def _parse_graph_api_media(self, media: Dict, username: str) -> Dict[str, Any]:
        """Parse Instagram Graph API media object"""
        post_id = self._generate_id(media['id'])

        return {
            'id': post_id,
            'media_id': media['id'],
            'username': username,
            'caption': media.get('caption', ''),
            'media_type': media.get('media_type', ''),
            'media_url': media.get('media_url', ''),
            'permalink': media.get('permalink', ''),
            'timestamp': media.get('timestamp', ''),
            'like_count': media.get('like_count', 0),
            'comments_count': media.get('comments_count', 0),
            'engagement_rate': self._calculate_engagement(media),
            'collected_at': datetime.utcnow().isoformat() + 'Z',
            'method': 'graph_api'
        }

    def _collect_instagrapi(
        self,
        username: str,
        count: int,
        content_type: str
    ) -> List[Dict[str, Any]]:
        """Collect using Instagrapi (scraping)"""
        posts_data = []

        try:
            # Get user ID
            user_id = self.instagrapi_client.user_id_from_username(username)

            # Get medias based on type
            if content_type == 'reels' or content_type == 'all':
                medias = self.instagrapi_client.user_clips(user_id, amount=count)
            else:
                medias = self.instagrapi_client.user_medias(user_id, amount=count)

            for media in medias[:count]:
                post_data = self._parse_instagrapi_media(media, username)

                # Filter by content type
                if content_type != 'all':
                    if content_type == 'reels' and media.media_type != 2:  # 2 = video
                        continue
                    elif content_type == 'posts' and media.media_type not in [1, 8]:  # 1 = photo, 8 = carousel
                        continue

                posts_data.append(post_data)

                # Rate limiting
                time.sleep(1)

            return posts_data

        except Exception as e:
            raise Exception(f"Error collecting with Instagrapi: {str(e)}")

    def _parse_instagrapi_media(self, media: Any, username: str) -> Dict[str, Any]:
        """Parse Instagrapi media object"""
        post_id = self._generate_id(str(media.pk))

        # Media type mapping: 1 = photo, 2 = video, 8 = carousel
        media_type_map = {1: 'IMAGE', 2: 'VIDEO', 8: 'CAROUSEL_ALBUM'}
        media_type = media_type_map.get(media.media_type, 'UNKNOWN')

        return {
            'id': post_id,
            'media_id': str(media.pk),
            'username': username,
            'caption': media.caption_text if media.caption_text else '',
            'media_type': media_type,
            'media_url': str(media.thumbnail_url) if media.thumbnail_url else '',
            'permalink': f"https://www.instagram.com/p/{media.code}/",
            'timestamp': media.taken_at.isoformat() + 'Z' if media.taken_at else '',
            'like_count': media.like_count if hasattr(media, 'like_count') else 0,
            'comments_count': media.comment_count if hasattr(media, 'comment_count') else 0,
            'engagement_rate': 0,  # Would need follower count to calculate
            'collected_at': datetime.utcnow().isoformat() + 'Z',
            'method': 'instagrapi'
        }

    def _calculate_engagement(self, media: Dict) -> float:
        """Calculate engagement rate (simplified - needs follower count for accuracy)"""
        likes = media.get('like_count', 0)
        comments = media.get('comments_count', 0)
        engagement = likes + (comments * 2)  # Comments weighted 2x
        # Note: Real engagement rate = (likes + comments) / followers * 100
        return float(engagement)

    def _generate_id(self, unique_string: str) -> str:
        """Generate unique ID for Instagram post"""
        hash_object = hashlib.md5(unique_string.encode())
        return f"ig_{hash_object.hexdigest()[:12]}"

    def save_to_knowledge_base(
        self,
        posts: List[Dict[str, Any]],
        account_id: str
    ) -> str:
        """
        Save collected posts to knowledge base

        Args:
            posts: List of Instagram post dicts
            account_id: ID of the account (e.g., 'ig_001')

        Returns:
            Path to saved file
        """
        if not posts:
            return None

        # Create filename based on account and date
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        filename = f"{account_id}_{timestamp}.json"
        file_path = self.inspiration_path / filename

        # Prepare data structure
        data = {
            'version': '1.0.0',
            'account_id': account_id,
            'collected_at': datetime.utcnow().isoformat() + 'Z',
            'total_posts': len(posts),
            'posts': posts
        }

        # Save to file
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        # Update inspiration index
        self._update_inspiration_index(len(posts))

        return str(file_path)

    def _update_inspiration_index(self, new_items_count: int) -> None:
        """Update inspiration/_index.json"""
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
        index['sources']['instagram'] = index['sources'].get('instagram', 0) + new_items_count
        index['total_items'] = sum(index['sources'].values())
        index['last_updated'] = datetime.utcnow().isoformat() + 'Z'

        # Save updated index
        with open(index_path, 'w', encoding='utf-8') as f:
            json.dump(index, f, indent=2, ensure_ascii=False)

    def collect_all_accounts(self, accounts_config: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Collect from all configured Instagram accounts

        Args:
            accounts_config: List from sources/instagram_accounts.json

        Returns:
            Summary of collection results
        """
        results = {
            'success': [],
            'failed': [],
            'total_posts': 0
        }

        for account_config in accounts_config:
            if not account_config.get('active', True):
                continue

            account_id = account_config['id']
            username = account_config['username'].lstrip('@')
            account_name = account_config.get('name', username)

            # Get collection settings
            settings = account_config.get('collection_settings', {})
            max_posts = settings.get('max_posts', 20)
            content_type = settings.get('content_type', 'all')

            try:
                posts = self.collect_from_account(username, count=max_posts, content_type=content_type)

                # Filter by engagement rate if configured
                min_engagement = settings.get('min_engagement_rate', 0)
                if min_engagement > 0:
                    posts = [p for p in posts if p.get('engagement_rate', 0) >= min_engagement]

                file_path = self.save_to_knowledge_base(posts, account_id)

                results['success'].append({
                    'account_id': account_id,
                    'name': account_name,
                    'username': username,
                    'posts_collected': len(posts),
                    'file_path': file_path
                })
                results['total_posts'] += len(posts)

            except Exception as e:
                results['failed'].append({
                    'account_id': account_id,
                    'name': account_name,
                    'username': username,
                    'error': str(e)
                })

        return results


class InstagramPublisher:
    """Publishes content to Instagram"""

    def __init__(self, access_token: Optional[str] = None, account_id: Optional[str] = None):
        """
        Initialize Instagram Publisher

        Args:
            access_token: Instagram Graph API access token
            account_id: Instagram Business Account ID
        """
        try:
            import facebook
            self.facebook = facebook

            if not access_token:
                access_token = os.getenv('INSTAGRAM_ACCESS_TOKEN')

            if not account_id:
                account_id = os.getenv('INSTAGRAM_ACCOUNT_ID')

            if not access_token or not account_id:
                raise ValueError(
                    "Instagram access token and account ID required.\n"
                    "Run setup wizard: python scripts/setup_instagram.py"
                )

            self.graph = facebook.GraphAPI(access_token=access_token, version='3.0')
            self.account_id = account_id

        except ImportError:
            raise ImportError(
                "Facebook SDK not installed. Install with: pip install facebook-sdk"
            )

    def publish_post(
        self,
        image_url: str,
        caption: str,
        publish_now: bool = True
    ) -> Dict[str, Any]:
        """
        Publish image post to Instagram

        Args:
            image_url: Publicly accessible image URL
            caption: Post caption
            publish_now: If True, publishes immediately. If False, creates container for review.

        Returns:
            Dict with post ID and status

        Note: For Instagram Graph API publishing:
        - Image must be publicly accessible URL
        - Account must be Business or Creator
        - Requires instagram_content_publish permission
        """
        try:
            # Create media container
            container = self.graph.put_object(
                parent_object=self.account_id,
                connection_name='media',
                image_url=image_url,
                caption=caption
            )

            container_id = container['id']

            if publish_now:
                # Publish container
                publish_result = self.graph.put_object(
                    parent_object=self.account_id,
                    connection_name='media_publish',
                    creation_id=container_id
                )

                return {
                    'success': True,
                    'post_id': publish_result['id'],
                    'status': 'published',
                    'container_id': container_id
                }
            else:
                return {
                    'success': True,
                    'container_id': container_id,
                    'status': 'pending_review'
                }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def publish_reel(
        self,
        video_url: str,
        caption: str,
        cover_url: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Publish Reel to Instagram

        Args:
            video_url: Publicly accessible video URL
            caption: Reel caption
            cover_url: Optional cover image URL

        Returns:
            Dict with reel ID and status
        """
        try:
            # Create media container for Reel
            params = {
                'media_type': 'REELS',
                'video_url': video_url,
                'caption': caption
            }

            if cover_url:
                params['cover_url'] = cover_url

            container = self.graph.put_object(
                parent_object=self.account_id,
                connection_name='media',
                **params
            )

            container_id = container['id']

            # Publish container
            publish_result = self.graph.put_object(
                parent_object=self.account_id,
                connection_name='media_publish',
                creation_id=container_id
            )

            return {
                'success': True,
                'reel_id': publish_result['id'],
                'status': 'published',
                'container_id': container_id
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }


# Example usage
if __name__ == '__main__':
    print("Instagram API Integration - Demo")
    print("=" * 50)
    print("\nNote: This requires Instagram Graph API access token.")
    print("For publishing, you need a Business Account with permissions.")
    print("\nSee .env.example for setup instructions.")
