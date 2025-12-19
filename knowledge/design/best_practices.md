# Best Practices

Guidelines for system design, code quality, API integration, and operational excellence across the multi-agent system.

---

## Code Quality

### 1. Read Before Write

**Always read existing code before making changes.**

```python
# ❌ BAD: Change without reading
def update_feature():
    # Just writes new code without understanding existing patterns
    pass

# ✅ GOOD: Read, understand, then modify
def update_feature():
    # 1. Read existing code
    # 2. Understand patterns used
    # 3. Follow same conventions
    # 4. Make minimal necessary changes
    pass
```

**Why:** Maintains consistency, avoids breaking existing functionality, follows established patterns.

---

### 2. Avoid Over-Engineering

**Implement only what's needed NOW, not what might be needed in the future.**

```python
# ❌ BAD: Over-engineered for hypothetical future
def process_content(
    content,
    format='json',
    version='1.0',
    compatibility_mode=False,
    legacy_support=True,
    future_flag_1=None,
    future_flag_2=None
):
    # 100 lines of code handling edge cases that don't exist
    pass

# ✅ GOOD: Simple, solves current need
def process_content(content: str) -> Dict:
    """Process content to internal format"""
    # 10 lines of clear code
    pass
```

**Why:** Simpler code is easier to understand, maintain, and debug. Add complexity only when actually needed.

---

### 3. Meaningful Names

**Use descriptive names that explain purpose.**

```python
# ❌ BAD: Unclear names
def get(e, d=7):
    g = GmailCollector()
    return g.get(e, d)

# ✅ GOOD: Self-documenting
def collect_emails_for_sender(sender_email: str, days: int = 7) -> List[Dict]:
    """Collect emails from sender within last N days"""
    gmail = GmailCollector()
    emails = gmail.get_emails_from_sender(sender_email, days=days)
    return emails
```

**Naming Conventions:**
- `snake_case` for functions and variables
- `PascalCase` for classes
- `UPPERCASE` for constants
- Descriptive verbs for functions (`collect_`, `validate_`, `process_`)

---

### 4. Type Hints Everywhere

**Use Python type hints for clarity and IDE support.**

```python
# ❌ BAD: No type hints
def process_items(items):
    results = []
    for item in items:
        results.append(validate(item))
    return results

# ✅ GOOD: Clear types
def process_items(items: List[Dict]) -> List[Dict]:
    """Process and validate list of items"""
    results: List[Dict] = []
    for item in items:
        validated = validate(item)
        results.append(validated)
    return results
```

**Why:** Catches errors early, improves IDE autocomplete, self-documenting.

---

### 5. Docstrings for Public Functions

**Every public function needs a docstring.**

```python
# ❌ BAD: No docstring
def collect_inspiration(sources):
    # ...implementation
    pass

# ✅ GOOD: Clear docstring
def collect_inspiration(sources: List[str]) -> List[Dict]:
    """
    Collect inspiration from multiple sources.

    Args:
        sources: List of source types ('gmail', 'instagram', 'rss')

    Returns:
        List of inspiration items with title, source, link

    Raises:
        ValueError: If unknown source type provided
    """
    # ...implementation
    pass
```

**Format:** Google-style docstrings (Args, Returns, Raises)

---

### 6. Comments Only for Non-Obvious Logic

**Code should be self-explanatory. Comments for WHY, not WHAT.**

```python
# ❌ BAD: Obvious comments
# Get the user profile
profile = load_profile()

# Loop through items
for item in items:
    # Process the item
    process(item)

# ✅ GOOD: Comments explain WHY
# Use Haiku instead of Sonnet to stay under $0.01 per session
model = "claude-haiku-4"

# Keyword filter handles 70-80% cheaply before expensive AI
if matches_keywords(item):
    return True
```

---

### 7. Fail Fast with Clear Errors

**Validate inputs early, provide actionable error messages.**

```python
# ❌ BAD: Fails deep in execution with unclear error
def create_content(idea):
    # ... 50 lines of processing
    caption = generate_caption(style)  # style is undefined!
    # Error: NameError: name 'style' is not defined

# ✅ GOOD: Validate early, clear message
def create_content(idea: Dict) -> Dict:
    """Create content from idea"""

    # Validate inputs early
    if 'title' not in idea:
        raise ValueError("Idea missing required field 'title'")

    if not kb.exists('user/style.json'):
        raise FileNotFoundError(
            "User style not found. Please run @onboarding first."
        )

    style = kb.load('user/style.json')
    caption = generate_caption(style)
    return caption
```

---

## API Integration

### 8. Graceful Error Handling

**Always handle API errors gracefully.**

```python
# ❌ BAD: No error handling
def collect_instagram():
    api = InstagramAPI()
    posts = api.get_saved_posts()  # Crashes if API fails
    return posts

# ✅ GOOD: Graceful degradation
def collect_instagram():
    """Collect Instagram posts with fallback"""
    try:
        api = InstagramAPI()
        return api.get_saved_posts()
    except NotConfiguredError:
        print("⚠️  Instagram API not configured. Skipping.")
        return []
    except APIError as e:
        print(f"⚠️  Instagram API error: {e}")
        print("💡 Tip: Check your credentials or try again later")
        return []
```

---

### 9. Respect Rate Limits

**Stay within API rate limits, implement backoff.**

```python
# ❌ BAD: Hammers API without limits
for item in large_list:
    api.call(item)  # Might hit rate limit and fail

# ✅ GOOD: Batching with rate limit awareness
import time

BATCH_SIZE = 10
DELAY_SECONDS = 1

for i in range(0, len(large_list), BATCH_SIZE):
    batch = large_list[i:i+BATCH_SIZE]

    for item in batch:
        api.call(item)

    # Rate limit: max 10 calls per second
    time.sleep(DELAY_SECONDS)
```

---

### 10. Cost Awareness

**Track and optimize API costs.**

```python
# ❌ BAD: Expensive AI for everything
for item in items:  # 1000 items
    result = claude_opus_4(item)  # $0.01 per call = $10 total!

# ✅ GOOD: Hybrid approach (cheap first)
validated = []
ai_calls = 0

for item in items:
    # Stage 1: Free keyword filter
    if matches_keywords(item):
        validated.append(item)
    elif rejects_keywords(item):
        continue  # Skip
    else:
        # Stage 2: AI only for uncertain (~20%)
        result = claude_haiku(item)  # $0.0002 per call
        ai_calls += 1
        if result == "PASS":
            validated.append(item)

print(f"Cost: ${ai_calls * 0.0002:.4f}")  # Track costs
```

---

## Knowledge Base Management

### 11. Backup Before Writing

**Always backup before modifying critical data.**

```python
# ❌ BAD: Direct overwrite, no backup
def update_profile(new_data):
    kb.save('user/profile.json', new_data)
    # If new_data is corrupt, original is lost!

# ✅ GOOD: Backup, validate, then write
def update_profile(new_data):
    """Update user profile with backup"""
    profile_path = 'user/profile.json'
    backup_path = 'user/profile.json.backup'

    # Backup original
    if kb.exists(profile_path):
        kb.copy(profile_path, backup_path)

    try:
        # Validate before saving
        validate_schema(new_data)

        # Save
        kb.save(profile_path, new_data)

        # Success - delete backup
        kb.delete(backup_path)

    except Exception as e:
        # Rollback on error
        if kb.exists(backup_path):
            kb.copy(backup_path, profile_path)
            kb.delete(backup_path)
        raise e
```

---

### 12. Validate JSON Schema

**Always validate JSON structure before using.**

```python
# ❌ BAD: Assumes structure without validation
def get_user_niche():
    profile = kb.load('user/profile.json')
    return profile['niche']['keywords']  # Crashes if structure changed!

# ✅ GOOD: Validate structure
def get_user_niche():
    """Get user niche keywords with validation"""
    profile = kb.load('user/profile.json')

    # Validate structure
    if 'niche' not in profile:
        raise ValueError("Profile missing 'niche' field")

    if 'keywords' not in profile['niche']:
        raise ValueError("Niche missing 'keywords' field")

    return profile['niche']['keywords']
```

---

### 13. Use Relative Paths

**Always use paths relative to KB root.**

```python
# ❌ BAD: Absolute or unclear paths
profile = load('/Users/user/.claude/knowledge/user/profile.json')

# ✅ GOOD: Relative from KB root
profile = kb.load('user/profile.json')
```

**Why:** Portable across systems, easier to move/backup KB.

---

## Testing

### 14. Test Before Commit

**NEVER commit without testing.**

**Pre-commit checklist:**
- [ ] Code runs without errors
- [ ] No warnings
- [ ] Logic manually tested
- [ ] Error cases handled
- [ ] KB not corrupted
- [ ] No debug prints left
- [ ] No secrets in code
- [ ] Git diff reviewed

```bash
# Test workflow
python3 test_module.py
# Manual testing
@agent test-command
# Review changes
git diff
# Only then commit
git commit -m "..."
```

---

### 15. Test Edge Cases

**Don't just test happy path.**

```python
# Test cases to consider:
test_normal_case()          # Happy path
test_empty_input()          # Empty data
test_missing_fields()       # Incomplete data
test_invalid_format()       # Wrong format
test_api_failure()          # External API fails
test_rate_limit()           # Rate limit hit
test_large_dataset()        # Performance with 1000+ items
test_concurrent_access()    # Race conditions
```

---

## Git & Version Control

### 16. Semantic Commit Messages

**Write clear, structured commit messages.**

```bash
# ❌ BAD: Unclear commits
git commit -m "fix"
git commit -m "update code"
git commit -m "changes"

# ✅ GOOD: Semantic commits
git commit -m "feat(researcher): add Instagram Graph API support"
git commit -m "fix(planner): handle missing user style gracefully"
git commit -m "refactor(kb): extract validation to separate module"
```

**Format:**
```
type(scope): subject

Body (optional):
- What changed
- Why changed
- How it works

Breaking changes (if any):
- Migration required: ...
```

**Types:** `feat`, `fix`, `refactor`, `perf`, `test`, `docs`, `chore`

---

### 17. Meaningful Branch Names

```bash
# ❌ BAD
git checkout -b fix
git checkout -b temp
git checkout -b branch1

# ✅ GOOD
git checkout -b feature/youtube-support
git checkout -b fix/gmail-auth-error
git checkout -b refactor/validation-pipeline
```

---

### 18. No Force Push to Main

**NEVER force push to main/master branch.**

```bash
# ❌ DANGEROUS
git push --force origin main

# ✅ SAFE
git push origin feature/my-feature
# Then merge via PR
```

---

## Architecture & Design

### 19. Single Responsibility Principle

**Each agent/module does ONE thing well.**

```python
# ❌ BAD: God object doing everything
class ContentManager:
    def collect_inspiration(self): pass
    def plan_content(self): pass
    def create_content(self): pass
    def publish_content(self): pass
    def analyze_metrics(self): pass
    # 1000 lines of unrelated code

# ✅ GOOD: Focused agents
class Researcher:
    def collect_inspiration(self): pass

class Planner:
    def plan_content(self): pass

class Creator:
    def create_content(self): pass
```

---

### 20. Loose Coupling via Knowledge Base

**Agents communicate through KB, not direct calls.**

```python
# ❌ BAD: Tight coupling
class Planner:
    def plan(self):
        researcher = Researcher()
        inspirations = researcher.collect()  # Direct dependency!
        # ...

# ✅ GOOD: Loose coupling via KB
class Planner:
    def plan(self):
        # Read from KB (written by @researcher)
        inspirations = kb.load('inspiration/latest.json')
        # ...
```

**Why:** Agents can be tested independently, changes don't ripple through system.

---

### 21. Document Design Decisions

**Major decisions must be documented.**

See `design_decisions.md` for template. Always document:
- Architecture changes
- New patterns introduced
- API/integration choices
- Data structure changes

```markdown
## Decision: Use Hybrid Validation

**Date:** 2025-12-19
**Decision:** Keyword filter + AI for edge cases
**Rationale:** 98% cost reduction, maintains accuracy
**Trade-offs:** More complex logic, but worth it
```

---

## Performance

### 22. Profile Before Optimizing

**Don't guess what's slow - measure it.**

```python
import time

# Measure performance
start = time.time()
result = expensive_operation()
elapsed = time.time() - start
print(f"Operation took {elapsed:.2f}s")

# Profile if needed
import cProfile
cProfile.run('expensive_operation()')
```

---

### 23. Cache Expensive Operations

**Don't recompute what doesn't change.**

```python
# ❌ BAD: Reloads every time
def get_user_style():
    return kb.load('user/style.json')  # Disk access every call!

# ✅ GOOD: Cache at startup
class Agent:
    def __init__(self):
        self.user_style = kb.load('user/style.json')  # Load once

    def use_style(self):
        return self.user_style  # Use cached
```

---

### 24. Batch Processing for Large Datasets

**Process in batches with progress indicators.**

```python
# ❌ BAD: All at once, no progress
items = load_all_items()  # 1000 items
results = [process(item) for item in items]  # Hangs for minutes

# ✅ GOOD: Batches with progress
BATCH_SIZE = 50
total = len(items)

for i in range(0, total, BATCH_SIZE):
    batch = items[i:i+BATCH_SIZE]
    batch_results = [process(item) for item in batch]
    save_batch(batch_results)

    # Show progress
    completed = min(i + BATCH_SIZE, total)
    print(f"Processed {completed}/{total}")
```

---

## Security

### 25. Never Commit Secrets

**Keep API keys, tokens out of git.**

```python
# ❌ BAD: Hardcoded secrets
GMAIL_CLIENT_ID = "abc123.apps.googleusercontent.com"
INSTAGRAM_TOKEN = "EAABwzLixnjY..."

# ✅ GOOD: Environment variables
import os

GMAIL_CLIENT_ID = os.getenv('GMAIL_CLIENT_ID')
INSTAGRAM_TOKEN = os.getenv('INSTAGRAM_TOKEN')

if not GMAIL_CLIENT_ID:
    raise ValueError("GMAIL_CLIENT_ID not set")
```

**Use `.gitignore`:**
```
.env
credentials.json
secrets/
*.key
```

---

### 26. Validate User Input

**Never trust user input.**

```python
# ❌ BAD: No validation
def collect_from_url(url):
    response = requests.get(url)  # Could be malicious!
    return response.text

# ✅ GOOD: Validate input
from urllib.parse import urlparse

def collect_from_url(url: str) -> str:
    """Collect content from URL with validation"""

    # Validate URL format
    parsed = urlparse(url)
    if not parsed.scheme in ['http', 'https']:
        raise ValueError("Only HTTP/HTTPS URLs allowed")

    # Validate domain (optional whitelist)
    allowed_domains = ['example.com', 'trusted.com']
    if parsed.netloc not in allowed_domains:
        raise ValueError(f"Domain {parsed.netloc} not allowed")

    response = requests.get(url, timeout=10)
    return response.text
```

---

## User Experience

### 27. Show Progress for Long Operations

**Users need to know something is happening.**

```python
# ❌ BAD: Silent processing
for item in items:
    process(item)  # User has no idea what's happening

# ✅ GOOD: Progress indicators
total = len(items)
for i, item in enumerate(items, 1):
    process(item)
    print(f"⏳ Processing... {i}/{total}")

print("✅ Done!")
```

---

### 28. Provide Actionable Error Messages

**Tell users HOW to fix errors.**

```python
# ❌ BAD: Unclear error
if not configured:
    print("Error: Not configured")

# ✅ GOOD: Actionable error
if not configured:
    print("❌ Gmail API not configured")
    print("💡 To fix:")
    print("   1. Visit: https://console.cloud.google.com")
    print("   2. Create OAuth credentials")
    print("   3. Run: @researcher setup-gmail")
```

---

### 29. Confirm Destructive Actions

**Always confirm before deleting/overwriting.**

```python
# ❌ BAD: Deletes without warning
def clear_inspiration():
    kb.delete('inspiration/*.json')

# ✅ GOOD: Confirm first
def clear_inspiration():
    count = len(kb.list('inspiration/*.json'))
    print(f"⚠️  This will delete {count} inspiration files")
    confirm = input("Type 'yes' to confirm: ")

    if confirm.lower() == 'yes':
        kb.delete('inspiration/*.json')
        print("✅ Deleted")
    else:
        print("❌ Cancelled")
```

---

## Summary: The Golden Rules

1. **Read before write** - Understand before changing
2. **Keep it simple** - No premature optimization
3. **Test before commit** - NEVER skip testing
4. **Backup critical data** - Always have rollback option
5. **Handle errors gracefully** - Never crash on user
6. **Document decisions** - Future you will thank you
7. **Respect rate limits** - Be a good API citizen
8. **Track costs** - Optimize expensive operations
9. **Meaningful names** - Code should be self-documenting
10. **User feedback** - Show progress, provide clear errors

---

## Quick Reference: Code Review Checklist

Before committing code, check:

- [ ] **Functionality**: Does it work as intended?
- [ ] **Errors**: Are all error cases handled?
- [ ] **Testing**: Manual testing completed?
- [ ] **Style**: Follows naming conventions?
- [ ] **Types**: Type hints added?
- [ ] **Docs**: Public functions have docstrings?
- [ ] **Security**: No secrets in code?
- [ ] **Performance**: No obvious bottlenecks?
- [ ] **UX**: Progress shown for long operations?
- [ ] **Git**: Meaningful commit message?

---

**Last Updated:** 2025-12-19
**Version:** 1.0.0
