# Coding Standards & Patterns

## Python Conventions

### Naming Conventions

**Variables & Functions:** `snake_case`
```python
user_profile = load_user_profile()
collect_emails_from_gmail()
last_processed_date = "2025-12-18"
```

**Classes:** `PascalCase`
```python
class GmailCollector:
    pass

class NotionExporter:
    pass
```

**Constants:** `UPPER_SNAKE_CASE`
```python
MAX_BATCH_SIZE = 100
NOTION_API_VERSION = "v1"
DEFAULT_TIMEOUT = 30
```

**Private (internal):** Prefix with `_`
```python
def _validate_email(email):
    pass

class _HelperUtility:
    pass
```

### Type Hints (Python 3.10+)

**Always use type hints** for public functions:

```python
from typing import List, Dict, Optional, Tuple

def collect_emails(
    sender: str,
    limit: int = 50,
    state_file: Optional[str] = None
) -> List[Dict[str, str]]:
    """Collect emails from sender."""
    pass

def parse_email(raw_email: str) -> Tuple[str, List[str]]:
    """Parse email and extract links."""
    pass
```

### Docstrings

**Function docstrings:**

```python
def collect_emails_from_sender(
    sender: str,
    limit: int = 50
) -> List[Dict]:
    """
    Collect emails from specific sender.

    Args:
        sender: Email address or display name
        limit: Maximum number of emails to collect (default 50)

    Returns:
        List of email dicts with keys: id, subject, body, date, links

    Raises:
        ValueError: If sender is invalid
        AuthError: If not authenticated

    Example:
        emails = collect_emails_from_sender("newsletter@example.com")
        for email in emails:
            print(email['subject'])
    """
    pass
```

**Class docstrings:**

```python
class GmailCollector:
    """
    Collects emails from Gmail using OAuth2.

    Attributes:
        service: Gmail API service instance
        token_file: Path to OAuth2 token file
    """
    pass
```

---

## Error Handling

### Pattern: Validate → Try → Handle

```python
def collect_emails(email: str) -> List[Dict]:
    # 1. VALIDATE inputs
    if not email or '@' not in email:
        raise ValueError(f"Invalid email: {email}")

    try:
        # 2. TRY the operation
        service = authenticate_gmail()
        emails = service.collect(email)
        return emails

    except AuthenticationError as e:
        # 3. HANDLE specific errors
        logger.error(f"Auth failed: {e}")
        raise
    except RateLimitError as e:
        logger.warning(f"Rate limit hit, retrying in {e.retry_after}s")
        time.sleep(e.retry_after)
        return collect_emails(email)  # Retry
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return []  # Graceful degradation
```

### Error Messages for Users

**Bad:** `"Error: Exception in collect() at line 42"`
**Good:** `"❌ Failed to collect emails from Gmail. Check your credentials in .env"`

```python
# ❌ Don't do this:
raise Exception("Error collecting emails")

# ✅ Do this:
raise ValueError(
    "Failed to collect emails from Gmail. "
    "Please check your GMAIL_API_CREDENTIALS in .env"
)
```

### Logging Pattern

```python
import logging

logger = logging.getLogger(__name__)

# Use emoji for readability in logs
logger.info(f"📧 Collecting emails from {sender}...")
logger.info(f"✅ Collected {count} new emails")
logger.warning(f"⚠️ Rate limit approaching: {remaining}/{limit}")
logger.error(f"❌ Failed to authenticate: {error}")
```

---

## API Integration Pattern

### Structure for API clients

```python
class APIClient:
    """Base pattern for API integrations."""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.session = requests.Session()
        self._validate_credentials()

    def _validate_credentials(self):
        """Validate credentials on initialization."""
        try:
            response = self.session.get(
                f"{self.base_url}/validate",
                headers=self._get_headers()
            )
            response.raise_for_status()
        except Exception as e:
            raise AuthenticationError(f"Invalid credentials: {e}")

    def _get_headers(self) -> Dict[str, str]:
        """Get HTTP headers for API calls."""
        return {
            "Authorization": f"Bearer {self.api_key}",
            "User-Agent": "AI-Social-Media-Manager/1.0"
        }

    def _handle_response(self, response) -> Dict:
        """Handle API response uniformly."""
        try:
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 429:
                raise RateLimitError(
                    retry_after=int(e.response.headers.get('Retry-After', 60))
                )
            raise APIError(f"API error: {e}")
```

---

## Testing Pattern

### Unit Tests

```python
import pytest
from unittest.mock import patch, MagicMock

def test_collect_emails_success():
    """Test successful email collection."""
    # Arrange
    mock_service = MagicMock()
    mock_service.collect.return_value = [
        {"id": "1", "subject": "Test", "body": "Test email"}
    ]

    # Act
    collector = GmailCollector(service=mock_service)
    emails = collector.collect("test@example.com")

    # Assert
    assert len(emails) == 1
    assert emails[0]["subject"] == "Test"
    mock_service.collect.assert_called_once()

def test_collect_emails_invalid_email():
    """Test error handling for invalid email."""
    collector = GmailCollector()

    with pytest.raises(ValueError):
        collector.collect("invalid-email")

def test_collect_emails_auth_error():
    """Test error handling for authentication failure."""
    mock_service = MagicMock()
    mock_service.collect.side_effect = AuthenticationError("Invalid token")

    collector = GmailCollector(service=mock_service)

    with pytest.raises(AuthenticationError):
        collector.collect("test@example.com")
```

---

## State Management Pattern

### Tracking "last processed"

```python
import json
from pathlib import Path
from datetime import datetime

class StateTracker:
    """Track what we've already processed to avoid duplicates."""

    def __init__(self, state_file: str):
        self.state_file = Path(state_file)
        self.state = self._load_state()

    def _load_state(self) -> Dict:
        if self.state_file.exists():
            with open(self.state_file) as f:
                return json.load(f)
        return {}

    def get_last_processed(self, key: str) -> Optional[str]:
        """Get last processed date/ID for key."""
        return self.state.get(key)

    def set_last_processed(self, key: str, value: str):
        """Update last processed date/ID."""
        self.state[key] = value
        self._save_state()

    def _save_state(self):
        """Atomic save with temp file."""
        temp_file = self.state_file.with_suffix('.tmp')
        with open(temp_file, 'w') as f:
            json.dump(self.state, f, indent=2)
        temp_file.replace(self.state_file)
```

**Usage:**

```python
# Track by sender (avoid duplicate newsletters)
tracker = StateTracker("~/.claude/state/emails.json")

for sender in NEWSLETTER_SENDERS:
    last_date = tracker.get_last_processed(sender)
    emails = collect_emails(sender, since=last_date)

    if emails:
        tracker.set_last_processed(sender, emails[-1]['date'])
        process(emails)
```

---

## Knowledge Base Access Pattern

### Loading KB files

```python
from src.core.knowledge_base import KnowledgeBase

# Initialize
kb = KnowledgeBase()

# Load specific files
user_profile = kb.load_user_profile()
content_strategy = kb.load_content_strategy()

# Save changes (atomic write)
updated_profile = {...}
kb.save_user_profile(updated_profile)

# Convenience methods
style = kb.load_user_style()
templates = kb.load_templates()
```

---

## Batch Operations Pattern

### Handling API limits

```python
def export_to_notion_batch(items: List[Dict], batch_size: int = 100):
    """
    Export items respecting Notion's block limit.

    Notion limits: 100 blocks per batch request
    """
    for i in range(0, len(items), batch_size):
        batch = items[i:i+batch_size]
        logger.info(f"📤 Exporting batch {i//batch_size + 1}")

        try:
            create_batch(batch)
            logger.info(f"✅ Exported {len(batch)} items")
        except Exception as e:
            logger.error(f"❌ Batch {i//batch_size + 1} failed: {e}")
            # Continue with next batch instead of failing entirely
```

---

## JSON Handling Pattern

### Safe JSON operations

```python
import json
from pathlib import Path

def load_json(path: str) -> Dict:
    """Load JSON file safely."""
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        raise FileNotFoundError(f"Knowledge base file not found: {path}")
    except json.JSONDecodeError:
        raise ValueError(f"Invalid JSON in {path}")

def save_json(path: str, data: Dict):
    """Save JSON atomically (temp file + rename)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    # Write to temp file first
    temp_path = path.with_suffix('.tmp')
    with open(temp_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    # Atomic rename
    temp_path.replace(path)
```

---

## Graceful Degradation Pattern

### Working with optional APIs

```python
class ContentValidator:
    """Validates content with optional AI enhancement."""

    def __init__(self, claude_api_key: Optional[str] = None):
        self.use_ai = bool(claude_api_key)
        self.claude_api_key = claude_api_key

    def validate(self, content: str) -> bool:
        """Validate content with fallback."""
        # Step 1: Always do keyword validation (cheap, fast)
        if not self._keyword_validate(content):
            return False

        # Step 2: AI validation only if available (expensive, optional)
        if self.use_ai:
            return self._ai_validate(content)

        # Fallback: Return keyword result
        return True

    def _keyword_validate(self, content: str) -> bool:
        """Keyword-based validation."""
        keywords = ['ai', 'automation', 'productivity']
        return any(kw in content.lower() for kw in keywords)

    def _ai_validate(self, content: str) -> bool:
        """AI-powered validation (Claude Haiku)."""
        # Use Claude API for more nuanced validation
        # Falls back to keyword if API fails
        try:
            result = call_claude_api(content)
            return result
        except Exception:
            logger.warning("AI validation failed, using keyword result")
            return self._keyword_validate(content)
```

---

## Common Gotchas

### ❌ Don't

```python
# Don't hardcode credentials
api_key = "sk-ant-xxx"

# Don't modify global state
global user_profile
user_profile = new_profile  # Bad!

# Don't catch Exception blindly
try:
    something()
except Exception:
    pass  # Hidden errors!

# Don't make multiple API calls when one would do
for item in items:
    result = api.get_detail(item.id)  # Inefficient!

# Don't leave TODOs in production code
# TODO: Add error handling here
```

### ✅ Do

```python
# Use environment variables
api_key = os.environ.get('ANTHROPIC_API_KEY')

# Use knowledge base for state
kb.save_user_profile(new_profile)

# Catch specific exceptions
try:
    something()
except ValueError as e:
    logger.error(f"Invalid input: {e}")
except AuthError as e:
    logger.error(f"Auth failed: {e}")

# Batch API calls
results = api.get_details([item.id for item in items])

# Complete error handling before shipping
# Always test error paths
```

---

## Summary

**Key Principles:**

1. **Type hints everywhere** - Helps catch bugs early
2. **Clear error messages** - Users, not stack traces
3. **Atomic operations** - Temp file + rename, never lose data
4. **Graceful degradation** - Works even when optional APIs fail
5. **State tracking** - Avoid duplicate API calls
6. **Batch operations** - Respect API limits
7. **Test error paths** - Not just happy path
8. **Readable logging** - Use emoji, tell a story
9. **Code reusability** - DRY principle
10. **Documentation** - For future you and teammates

**Before Committing:**
- [ ] Type hints on all public functions
- [ ] Docstrings on all classes and public methods
- [ ] Error handling for predictable failures
- [ ] Tests for happy path and error cases
- [ ] No TODOs or FIXMEs left
- [ ] No hardcoded secrets
- [ ] No commented-out code
- [ ] Clean git history
