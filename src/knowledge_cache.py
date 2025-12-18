"""
Smart caching system for global knowledge base.

Features:
- LRU cache with TTL (time-to-live)
- Auto-invalidation on file changes (mtime-based)
- Cache warming for always-load files
- Configurable cache size
- Keyword search support

Performance: 5-10x faster for repeated access
"""

import json
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import os

logger = logging.getLogger(__name__)


class KnowledgeCache:
    """
    Smart cache for knowledge base files.

    Strategy:
    1. Always-load files: Cached on startup, never evicted (hot data)
    2. On-demand files: LRU cache with TTL (cold data)
    3. Auto-invalidation: Detect file changes via mtime
    4. Warming: Pre-load frequently accessed files
    """

    def __init__(self, base_path: Optional[Path] = None, cache_size_mb: int = 50):
        """
        Initialize knowledge cache.

        Args:
            base_path: Path to ~/.claude-global/ (auto-detected if not provided)
            cache_size_mb: Maximum cache size in MB (default 50)
        """
        if base_path is None:
            base_path = Path.home() / ".claude-global"

        self.base_path = Path(base_path)
        self.cache_size_mb = cache_size_mb

        # Cache storage: {file_path: {"content": str, "mtime": float, "expires_at": datetime}}
        self.cache: Dict[str, Dict] = {}

        # Access counts for LRU: {file_path: int}
        self.access_counts: Dict[str, int] = {}

        # Statistics
        self.hits = 0
        self.misses = 0

        # Load index and warm cache
        try:
            self.index = self._load_index()
            self._warm_cache()
            logger.info(f"✅ Knowledge cache initialized ({len(self.cache)} files warmed)")
        except Exception as e:
            logger.error(f"❌ Failed to initialize cache: {e}")
            self.index = {}

    def _load_index(self) -> Dict:
        """Load master index.json"""
        index_path = self.base_path / "knowledge" / "index.json"
        with open(index_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _warm_cache(self):
        """Pre-load always-load files into cache"""
        always_load = self.index.get('loading_strategy', {}).get('always_load', [])
        logger.info(f"🔥 Warming cache with {len(always_load)} always-load files...")

        for file_path in always_load:
            try:
                self.get(file_path, force_reload=True)
            except Exception as e:
                logger.warning(f"⚠️ Failed to warm {file_path}: {e}")

    def get(self, file_path: str, force_reload: bool = False) -> str:
        """
        Get file content from cache or disk.

        Args:
            file_path: Relative path from knowledge/ (e.g. "technical/architecture_overview.md")
            force_reload: Bypass cache and reload from disk

        Returns:
            File content as string

        Raises:
            FileNotFoundError: If file doesn't exist
        """
        full_path = self.base_path / "knowledge" / file_path

        # Check if file exists
        if not full_path.exists():
            raise FileNotFoundError(f"Knowledge base file not found: {file_path}")

        # Get file modification time
        current_mtime = os.path.getmtime(full_path)

        # Check cache
        if not force_reload and file_path in self.cache:
            cached = self.cache[file_path]

            # Check if file hasn't changed
            if cached['mtime'] == current_mtime:
                # Check if not expired
                if datetime.now() < cached['expires_at']:
                    # Cache hit!
                    self.hits += 1
                    self.access_counts[file_path] = self.access_counts.get(file_path, 0) + 1
                    return cached['content']

        # Cache miss or expired - load from disk
        logger.debug(f"📂 Loading from disk: {file_path}")
        with open(full_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Get TTL from index
        ttl_seconds = self._get_ttl(file_path)
        expires_at = datetime.now() + timedelta(seconds=ttl_seconds)

        # Store in cache
        self.cache[file_path] = {
            'content': content,
            'mtime': current_mtime,
            'expires_at': expires_at
        }

        # Update access count
        self.access_counts[file_path] = self.access_counts.get(file_path, 0) + 1
        self.misses += 1

        # Evict if cache too large
        self._evict_if_needed()

        return content

    def _get_ttl(self, file_path: str) -> int:
        """
        Get cache TTL (time-to-live) for file from index.

        Args:
            file_path: Relative path from knowledge/

        Returns:
            TTL in seconds (default 1800 = 30 minutes)
        """
        cache_ttl = self.index.get('loading_strategy', {}).get('cache_ttl', {})

        # Check exact match
        if file_path in cache_ttl:
            return cache_ttl[file_path]

        # Check wildcard match (e.g. "technical/integrations/*")
        for pattern, ttl in cache_ttl.items():
            if '*' in pattern:
                prefix = pattern.replace('*', '')
                if file_path.startswith(prefix):
                    return ttl

        # Default: 30 minutes
        return 1800

    def _evict_if_needed(self):
        """Evict least recently used files if cache exceeds size limit"""
        # Calculate current cache size
        total_size = sum(len(v['content']) for v in self.cache.values())
        max_size = self.cache_size_mb * 1024 * 1024

        if total_size <= max_size:
            return

        logger.info(f"⏸️ Cache limit reached ({total_size/(1024*1024):.1f}MB), evicting LRU...")

        # Files that should never be evicted (always-load)
        always_load = set(self.index.get('loading_strategy', {}).get('always_load', []))

        # Sort evictable files by access count (least accessed first)
        evictable = [
            (path, count) for path, count in self.access_counts.items()
            if path not in always_load and path in self.cache
        ]
        evictable.sort(key=lambda x: x[1])

        # Evict until under limit
        evicted = 0
        for path, _ in evictable:
            if path in self.cache:
                content_size = len(self.cache[path]['content'])
                del self.cache[path]
                total_size -= content_size
                evicted += 1

                if total_size <= max_size:
                    break

        logger.info(f"✅ Evicted {evicted} files, new size: {total_size/(1024*1024):.1f}MB")

    def invalidate(self, file_path: str):
        """
        Manually invalidate cached file.

        Use when file has been modified externally.
        """
        if file_path in self.cache:
            del self.cache[file_path]
            logger.debug(f"❌ Invalidated cache: {file_path}")

    def clear(self):
        """Clear entire cache and re-warm with always-load files"""
        logger.info("🗑️ Clearing cache...")
        self.cache.clear()
        self.access_counts.clear()
        self.hits = 0
        self.misses = 0
        self._warm_cache()

    def search(self, keyword: str) -> List[str]:
        """
        Search knowledge base by keyword.

        Uses search_index from index.json for fast lookup.

        Args:
            keyword: Search term (case-insensitive)

        Returns:
            List of file paths matching keyword
        """
        search_index = self.index.get('search_index', {}).get('keywords', {})
        keyword_lower = keyword.lower()

        # Exact match
        if keyword_lower in search_index:
            return search_index[keyword_lower]

        # Partial match (contains keyword)
        matches = []
        for kw, paths in search_index.items():
            if keyword_lower in kw or kw in keyword_lower:
                matches.extend(paths)

        return list(set(matches))  # Deduplicate

    def stats(self) -> Dict:
        """Get cache statistics"""
        total_size_bytes = sum(len(v['content']) for v in self.cache.values())
        total_requests = self.hits + self.misses
        hit_rate = (self.hits / total_requests * 100) if total_requests > 0 else 0

        return {
            'cached_files': len(self.cache),
            'total_size_kb': total_size_bytes // 1024,
            'cache_limit_mb': self.cache_size_mb,
            'hits': self.hits,
            'misses': self.misses,
            'hit_rate': f"{hit_rate:.1f}%",
            'most_accessed': sorted(
                self.access_counts.items(),
                key=lambda x: x[1],
                reverse=True
            )[:5]
        }

    def print_stats(self):
        """Print cache statistics to console"""
        stats = self.stats()
        print(f"""
📊 Knowledge Cache Statistics
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Cached files:     {stats['cached_files']}
Total size:       {stats['total_size_kb']}KB / {stats['cache_limit_mb']}MB
Cache hit rate:   {stats['hit_rate']}
Requests (H/M):   {stats['hits']} hits / {stats['misses']} misses

Most Accessed Files:
""")
        for i, (path, count) in enumerate(stats['most_accessed'], 1):
            print(f"  {i}. {path} ({count} accesses)")


# Global cache instance
_cache_instance: Optional[KnowledgeCache] = None


def get_cache(base_path: Optional[Path] = None) -> KnowledgeCache:
    """
    Get or create global cache instance (singleton).

    Args:
        base_path: Path to ~/.claude-global/ (only used on first call)

    Returns:
        KnowledgeCache instance
    """
    global _cache_instance
    if _cache_instance is None:
        _cache_instance = KnowledgeCache(base_path=base_path)
    return _cache_instance


# Usage examples:
if __name__ == "__main__":
    # Initialize cache
    cache = KnowledgeCache()

    # Get file content
    content = cache.get("technical/architecture_overview.md")
    print(f"Loaded {len(content)} bytes")

    # Search by keyword
    results = cache.search("gmail")
    print(f"Found {len(results)} files matching 'gmail': {results}")

    # Print statistics
    cache.print_stats()
