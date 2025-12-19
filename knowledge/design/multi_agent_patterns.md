# Multi-Agent Design Patterns

Comprehensive reference for design patterns used across the multi-agent system.

---

## Pattern 1: Router Pattern (Centralized Routing)

**Intent:** Single point of entry that analyzes user intent and delegates to specialized agents

**Structure:**
```
User Input
    ↓
@router (Intent Analysis)
    ↓
Specialized Agents (@researcher, @planner, @creator, @publisher)
```

**When to use:**
- Multi-agent systems with specialized agents
- Need for centralized coordination
- Intent disambiguation required

**Benefits:**
- ✅ Single source of truth for routing logic
- ✅ Easy to add new agents without changing user interface
- ✅ Consistent user experience

**Trade-offs:**
- ⚠️ Single point of failure
- ⚠️ Router can become complex if too many agents

**Implementation:**
- Router receives all user input
- Analyzes keywords, context, and intent
- Routes to appropriate specialist
- Returns results to user

---

## Pattern 2: Onboarding Gate Pattern (Prerequisites Enforcement)

**Intent:** Block operations until prerequisites are met (e.g., user profile, API credentials)

**Structure:**
```
User Request
    ↓
Check Prerequisites
    ├─ NOT MET → Redirect to @onboarding
    └─ MET → Execute Request
```

**When to use:**
- System requires user configuration before use
- API credentials needed
- Profile/preferences required for functionality

**Benefits:**
- ✅ Prevents errors from missing data
- ✅ Guides users through setup
- ✅ Clear error messages

**Trade-offs:**
- ⚠️ Additional step before first use
- ⚠️ Need to maintain prerequisite check logic

**Implementation:**
- Router checks KB for required data (e.g., `user/profile.json`)
- If missing: redirect to onboarding
- If present: proceed with request
- Store onboarding completion state

---

## Pattern 3: Graceful Degradation (Work Without Optional Dependencies)

**Intent:** Core functionality works even when optional features/APIs are unavailable

**Structure:**
```
Feature Request
    ↓
Check Optional Dependency
    ├─ AVAILABLE → Use enhanced feature
    └─ UNAVAILABLE → Use fallback/basic version
```

**When to use:**
- External APIs that might be unavailable
- Optional premium features
- Network-dependent functionality

**Benefits:**
- ✅ System always usable (core features)
- ✅ Better user experience (no hard failures)
- ✅ Flexibility for different user tiers

**Trade-offs:**
- ⚠️ Need to maintain two code paths (enhanced + fallback)
- ⚠️ Fallback might be lower quality

**Example:**
- Planner works without AI (uses templates)
- Validation works without AI (keyword filter only)
- Instagram collection works without Graph API (scraping fallback)

**Implementation:**
```python
try:
    result = use_premium_api()
except APIUnavailable:
    result = use_basic_fallback()
```

---

## Pattern 4: State Tracking (Avoid Duplicate Processing)

**Intent:** Track what's been processed to avoid reprocessing and duplicates

**Structure:**
```
Check State
    ↓
Load Last Processed Timestamp/ID
    ↓
Fetch Only New Items (since last timestamp)
    ↓
Process New Items
    ↓
Update State (new timestamp/ID)
```

**When to use:**
- Periodic data collection (emails, posts, feeds)
- Incremental processing
- Need to avoid duplicate work

**Benefits:**
- ✅ Efficiency (process only new items)
- ✅ No duplicates in output
- ✅ Cost savings (fewer API calls)

**Trade-offs:**
- ⚠️ Need to maintain state file
- ⚠️ State corruption can cause missed items

**Example:**
```json
{
  "last_processed": {
    "sender@example.com": "2025-12-15T10:30:00Z",
    "another@example.com": "2025-12-14T08:00:00Z"
  }
}
```

**Implementation:**
- Load state from KB (`state/last_processed.json`)
- Query API with `since=last_timestamp`
- Process new items
- Save new timestamp back to state

---

## Pattern 5: Hybrid Processing (Cheap Filter → Expensive AI)

**Intent:** Use cheap methods first (keyword filter), expensive AI only for edge cases

**Structure:**
```
Input Items
    ↓
Cheap Filter (70-80% coverage, free)
    ├─ PASS → Accept
    ├─ FAIL → Reject
    └─ UNCERTAIN → Send to AI Validator (20-30%, ~$0.0002/call)
        ├─ PASS → Accept
        └─ FAIL → Reject
```

**When to use:**
- Processing large volumes of data
- Cost-sensitive operations
- Clear filtering rules exist for majority of cases

**Benefits:**
- ✅ Cost-effective (most items filtered cheaply)
- ✅ Fast (keyword filter instant)
- ✅ High accuracy (AI for edge cases)

**Trade-offs:**
- ⚠️ More complex logic (two-stage pipeline)
- ⚠️ Need to maintain keyword list

**Example - Niche Validation:**
```python
# Stage 1: Keyword filter (free, instant)
if any(keyword in text.lower() for keyword in niche_keywords):
    return "PASS"
elif any(keyword in text.lower() for keyword in reject_keywords):
    return "FAIL"
else:
    # Stage 2: AI validation (~$0.0002, 200ms)
    return ai_validate(text)
```

**Implementation:**
- Define keyword lists (accept, reject)
- Filter items through keyword check first
- Only uncertain items go to AI
- Track costs and accuracy metrics

---

## Pattern 6: Knowledge Base Two-Tier (Hot/Cold Data)

**Intent:** Load frequently-needed data at startup, lazy-load the rest on-demand

**Structure:**
```
Startup:
  ├─ Load Hot Data (always needed: user profile, config)
  └─ Index Cold Data (metadata only)

On Request:
  └─ Load Cold Data (specific content, historical data)
```

**When to use:**
- Large knowledge base
- Performance-sensitive operations
- Clear distinction between essential vs optional data

**Benefits:**
- ✅ Fast startup (load only essentials)
- ✅ Memory efficient (don't load everything)
- ✅ Responsive (hot data immediately available)

**Trade-offs:**
- ⚠️ Need to categorize data (hot vs cold)
- ⚠️ Potential delay when accessing cold data

**Hot Data (Always Load):**
- User profile (`user/profile.json`)
- User style (`user/style.json`)
- Content strategy (`strategy/content_strategy.json`)
- API credentials (if needed)

**Cold Data (On-Demand):**
- Historical inspirations (specific dates)
- Old content plans (previous months)
- Analytics data
- Large reference documents

**Implementation:**
```python
class KnowledgeBase:
    def __init__(self):
        # Load hot data at startup
        self.user_profile = self.load('user/profile.json')
        self.user_style = self.load('user/style.json')

        # Index cold data (metadata only)
        self.cold_index = self.load_index('inspiration/_index.json')

    def get_inspiration(self, date):
        # Load cold data on-demand
        if date not in self.cache:
            self.cache[date] = self.load(f'inspiration/{date}.json')
        return self.cache[date]
```

---

## Pattern 7: Sequential Execution Pattern (Ordered Dependencies)

**Intent:** Execute tasks in strict order when later tasks depend on earlier ones

**Structure:**
```
Task 1 (Foundation)
    ↓ (must complete)
Task 2 (Depends on 1)
    ↓ (must complete)
Task 3 (Depends on 2)
    ↓ (must complete)
Done
```

**When to use:**
- Database migrations (version X → X+1 → X+2)
- Multi-step workflows with dependencies
- Build pipelines

**Benefits:**
- ✅ Predictable execution
- ✅ Each step validates previous step's output
- ✅ Easy to debug (know exactly what ran)

**Trade-offs:**
- ⚠️ Slower (can't parallelize)
- ⚠️ One failure blocks everything

**Example - Migrations:**
```
User on v2.0.0 wants v2.3.0:

CORRECT (sequential):
1. Migrate: v2.0.0 → v2.1.0
2. Migrate: v2.1.0 → v2.2.0
3. Migrate: v2.2.0 → v2.3.0

WRONG (direct):
❌ Migrate: v2.0.0 → v2.3.0 (WILL FAIL!)
```

**Implementation:**
- Check current state/version
- Execute steps in order
- Validate after each step
- STOP if any step fails
- No skipping allowed

---

## Pattern 8: User-Assisted Creation (AI Assists, User Creates)

**Intent:** AI provides outlines/structure, user creates actual content

**Structure:**
```
AI: Generate outline/structure
    ↓
User: Review and customize
    ↓
User: Create actual content (video, images, etc.)
    ↓
AI: Learn from user's style
```

**When to use:**
- Content requires user's unique style/voice
- Complex media (videos, images) that AI can't create
- User wants control over final output

**Benefits:**
- ✅ Faster than creating from scratch
- ✅ Maintains user's authentic voice
- ✅ User retains creative control
- ✅ AI learns from user's choices

**Trade-offs:**
- ⚠️ Requires user time and effort
- ⚠️ Not fully automated

**Example - Reels:**
```
AI: Creates outline
  - Hook idea
  - Key points (3-5)
  - CTA suggestion

User:
  - Records video
  - Edits with their style
  - Adds their personality
```

**Implementation:**
- AI generates structure only
- Present to user for review
- User creates actual content
- Save user's customizations
- Learn patterns for future outlines

---

## Pattern Selection Guide

| Scenario | Recommended Pattern |
|----------|-------------------|
| Multi-agent system with many specialists | Router Pattern |
| Requires user setup before use | Onboarding Gate Pattern |
| External API might be unavailable | Graceful Degradation |
| Periodic data collection | State Tracking |
| High-volume processing, cost-sensitive | Hybrid Processing |
| Large dataset, performance-critical | Knowledge Base Two-Tier |
| Tasks with dependencies | Sequential Execution |
| Content needs user's authentic voice | User-Assisted Creation |

---

## Anti-Patterns (Avoid These)

❌ **Duplicate Logic Across Agents**
- Don't: Copy-paste validation logic to multiple agents
- Do: Create shared utility module

❌ **Tight Coupling Between Agents**
- Don't: Agent A directly calls Agent B's internal methods
- Do: Communicate through KB or explicit interfaces

❌ **Stateless Reprocessing**
- Don't: Process all data every time
- Do: Use State Tracking pattern

❌ **All-or-Nothing Dependencies**
- Don't: Fail completely if optional feature unavailable
- Do: Use Graceful Degradation

❌ **Premature AI Usage**
- Don't: Use expensive AI for everything
- Do: Use Hybrid Processing (cheap first, AI for edge cases)

❌ **Synchronous Loading of Everything**
- Don't: Load all data at startup
- Do: Use Knowledge Base Two-Tier (hot/cold)

---

**Last Updated:** 2025-12-19
**Version:** 1.0.0
