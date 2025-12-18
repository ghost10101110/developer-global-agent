# System Architecture - Multi-Agent Design

## Overview

The AI Social Media Manager is a **multi-agent system** built on Claude Code with a hub-and-spoke architecture. Each agent specializes in one domain, coordinated through a central Router.

---

## Architecture Pattern

```
┌──────────────────────────────────────────────┐
│                   USER INPUT                 │
└──────────────────┬───────────────────────────┘
                   │
                   ▼
        ┌──────────────────────┐
        │   @router            │
        │  (Intent Analysis)   │
        └──────────┬───────────┘
                   │
        ┌──────────┴────────┬──────────────┬────────────────┐
        │                   │              │                │
        ▼                   ▼              ▼                ▼
    ┌─────────┐        ┌──────────┐  ┌──────────┐    ┌─────────┐
    │Research │        │Planner   │  │Creator   │    │Publisher│
    │(Gather) │        │(Plan)    │  │(Generate)│    │(Export) │
    └────┬────┘        └────┬─────┘  └────┬─────┘    └────┬────┘
         │                  │              │              │
         └──────────────────┼──────────────┼──────────────┘
                            │
                            ▼
                ┌───────────────────────┐
                │  Knowledge Base       │
                │  (JSON Files)         │
                │  - User profile      │
                │  - Content strategy  │
                │  - Inspiration       │
                │  - Content plans     │
                └───────────────────────┘
```

---

## Agent Responsibilities

### @router
**Hub coordinator** - Analyzes user intent and routes to appropriate specialist

**Responsibilities:**
- Analyze user input to understand intent
- Check onboarding status (gate-keeping)
- Route to appropriate agent
- Handle multi-step workflows

**Does NOT:**
- Perform actual work (gathering, planning, creating)
- Access APIs directly
- Make content decisions

**Key Pattern:** Router Gate - blocks operations before onboarding

---

### @onboarding
**System initializer** - Learns about user, their business, style, and goals

**5 Phases:**
1. Business Discovery (10 min) - What do you do? Who's your audience?
2. Style Learning (15 min) - How do you write? Tone, emoji, hashtags?
3. Inspiration Sources (10 min) - Where do you get ideas?
4. Content Strategy (15 min) - How often? What types? Which pillars?
5. Template Setup (10 min) - Custom templates for different content types

**Stores to KB:**
- User profile (business, audience, products)
- User style (tone, emoji, hashtags, CTA)
- Content strategy (frequency, types, pillars)
- Templates (Reels, Stories, Carousels, Posts)
- Sources config (email, Instagram, RSS)

---

### @researcher
**Inspiration gatherer** - Collects content ideas from multiple sources

**Sources:**
- 📧 Gmail/Newsletters (via Gmail API)
- 📸 Instagram (Graph API + Instagrapi)
- 📰 RSS feeds (BeautifulSoup parser)
- ✏️ Manual input (user ideas)

**Key Pattern:** State tracking - tracks last-processed date per sender to avoid duplicates

**Validation:** Hybrid approach
- 70-80% keyword-based (free, instant)
- 20-30% Claude Haiku (edge cases, ~$0.0002 per call)

**Stores to KB:**
- Collected inspirations (title, source, link, hashtags)
- Deduplication state (last processed dates)

---

### @planner
**Content strategist** - Plans 30 days of content from inspiration + strategy

**Workflow:**
1. Load inspirations from @researcher
2. Load user strategy and style
3. Generate 30 content ideas (15-20 min)
4. Assign types (Reels, Stories, Carousels)
5. Create outlines/scripts for each
6. User reviews and approves
7. Save to content plans

**Key Pattern:** Graceful degradation - works without external AI, uses templates

**Stores to KB:**
- Content plans (30-day schedule)
- Item details (type, outline, description, date)

---

### @creator
**Content generator** - Creates outlines, scripts, and captions

**Two Modes:**
- **ASSIST** (Reels) - AI creates outline, user creates actual content
- **FULL** (Carousels, Posts) - AI generates complete content

**Process:**
1. Load planned items
2. Load user style
3. Generate using templates
4. Apply user style (tone, emoji, hashtags, CTAs)
5. Output as outline or full content

**Key Pattern:** User is the creator, AI assists

**Stores to KB:**
- Generated outlines and scripts
- Style learnings from edits

---

### @publisher
**Export and publishing manager** - Exports to Notion and tracks publishing

**Workflow:**
1. Load content plans
2. Create/update Notion database
3. Export items with metadata
4. Support scheduling and publishing
5. Track published content and metrics

**Key Pattern:** Batch operations - respects Notion's API limits

**Integrations:**
- Notion API (database creation, exports)
- Publishing status tracking

**Stores to KB:**
- Publishing history
- Metrics and performance data

---

### @learning (Background)
**System learner** - Auto-research and style learning

**Capabilities:**
- Auto-research (studies social media, storytelling, trends)
- Performance learning (tracks what content works)
- Style learning (learns from user edits and feedback)
- Domain knowledge building

**Stores to KB:**
- Domain knowledge (research insights)
- Performance metrics
- Style updates

---

### @developer
**Code maintainer and system engineer**

**Responsibilities:**
- Fix bugs in existing code
- Implement new features
- Optimize performance and cost
- Refactor for maintainability
- Document changes
- Manage git workflow

**Key Access:**
- Full system code
- Technical knowledge base
- Integration documentation
- Troubleshooting guides

---

## Data Flow

### Typical User Journey

```
1. USER STARTS
   ↓
   @router (check: onboarding needed?)
   ├─ NO  → Show available commands
   └─ YES → @onboarding start

2. ONBOARDING (if first time)
   ↓
   @onboarding (5 phases)
   ↓
   [Knowledge Base filled]
   ├─ User profile
   ├─ Style
   ├─ Strategy
   ├─ Templates
   └─ Sources

3. MONTHLY WORKFLOW
   ├─ @researcher collect
   │  ├─ Gmail → newsletters
   │  ├─ Instagram → posts
   │  ├─ RSS → blog posts
   │  └─ Store in KB: inspiration
   │
   ├─ @planner new month
   │  ├─ Load: inspirations, strategy, style
   │  ├─ Generate: 30 ideas
   │  ├─ Assign: types (Reel, Story, Carousel)
   │  └─ Store: content plan
   │
   ├─ @creator prepare
   │  ├─ Load: content plan, style, templates
   │  ├─ Generate: outlines/scripts
   │  └─ Store: generated content
   │
   └─ @publisher export
      ├─ Load: content plan
      ├─ Export: to Notion
      └─ Store: export status

4. DAILY/WEEKLY
   ├─ User edits in Notion
   ├─ @learning tracks changes
   └─ KB updated with learnings

5. PUBLISHING
   └─ User publishes manually or via @publisher
```

---

## Knowledge Base Structure

### JSON-based Storage

All data stored as JSON files in `~/.claude/knowledge/`:

```
.claude/knowledge/
├── index.json                    # Master index
├── user/
│   ├── profile.json             # Business, niche, audience
│   ├── style.json               # Tone, emoji, hashtags
│   ├── brand.json               # Brand voice
│   └── preferences.json         # Settings
├── content/
│   ├── strategy.json            # Frequency, pillars, goals
│   ├── templates.json           # Content templates
│   └── performance.json         # Metrics
├── sources/
│   ├── email_senders.json
│   ├── instagram_accounts.json
│   ├── rss_feeds.json
│   └── manual_ideas.json
├── domain_knowledge/
│   └── _index.json
├── inspiration/
│   └── _index.json
└── technical/
    └── [markdown docs]
```

### Why JSON?

✅ **Version control friendly** - Track changes in git
✅ **No external DB** - Portable, no setup
✅ **Human readable** - Easy to debug
✅ **Simple validation** - Schema checking
❌ **Limited querying** - No SQL, keyword-based search
❌ **Performance** - For large datasets, consider migration

---

## Integration Points

### External APIs

#### Gmail API
**Purpose:** Collect newsletters and emails
**Auth:** OAuth2 with token refresh
**Used by:** @researcher
**Cost:** Free (Google Cloud quota)
**File:** `src/integrations/gmail_api.py`

#### Instagram Graph API + Instagrapi
**Purpose:** Collect Instagram posts and stories
**Auth:** Access token (Graph API), username/password (scraping)
**Used by:** @researcher
**Cost:** Free (Facebook quota)
**Fallback:** Instagrapi when Graph API fails
**File:** `src/integrations/instagram_api.py`

#### Notion API
**Purpose:** Export content plans to Notion database
**Auth:** API key (integration token)
**Used by:** @publisher
**Cost:** Free
**File:** `src/integrations/notion_api.py`

#### Anthropic (Claude) API
**Purpose:** AI-powered content generation and validation
**Auth:** API key
**Used by:** @creator, @learning, niche validation
**Optional:** System works without it (keyword-only validation)
**Cost:** Based on tokens used (~$0.0002 per Haiku validation)
**File:** `src/ai/content_generator.py`, `src/utils/niche_validator.py`

#### RSS Parser
**Purpose:** Collect blog posts and feeds
**Auth:** None (public feeds)
**Used by:** @researcher
**Cost:** Free
**File:** `src/integrations/rss_parser.py`

---

## Key Design Patterns

### 1. Router Pattern
- Single entry point (@router)
- Analyzes intent → delegates
- Enables easy addition of new agents

### 2. Onboarding Gate Pattern
- Check `onboarding_completed` before operations
- Prevents errors from missing user context
- Forces proper initialization

### 3. State Tracking
- Track "last processed" dates for emails
- Prevents duplicate API calls
- Saves cost and time

### 4. Hybrid Processing
- Keyword validation (fast, free)
- Claude Haiku validation (slow, paid) only for edge cases
- 70-80% cost savings vs full AI validation

### 5. Graceful Degradation
- Core system works without Claude API
- Advanced validation disabled if no API key
- Email collection works with IMAP fallback

### 6. Assist vs Full Mode
- **Assist:** User creativity (Reels)
- **Full:** AI completeness (Carousels)
- User chooses based on content type

### 7. Template Reuse
- Templates stored in KB
- Applied dynamically to different content items
- Reduces duplication, enables consistency

---

## Error Handling Strategy

### By Integration

#### Email Errors
- Invalid credentials → Show setup guide
- Network timeout → Retry with exponential backoff
- Invalid email format → Skip and continue

#### Instagram Errors
- Rate limiting → Respect rate limit headers
- Invalid token → Refresh or re-authenticate
- Account suspended → Show error to user

#### Notion Errors
- Database limit → Batch export (100 blocks at a time)
- Invalid token → Re-authenticate
- Database doesn't exist → Create automatically

#### AI Errors
- Rate limiting → Fallback to keyword validation
- Token error → Show user error, don't retry
- Timeout → Use cached response if available

### General Strategy

1. **Validate inputs** before API calls
2. **Handle predictable errors** (rate limits, timeouts)
3. **Log unexpected errors** for debugging
4. **Show user-friendly messages** (not stack traces)
5. **Provide recovery options** (retry, reconfigure)

---

## Performance Considerations

### Optimization Techniques

**1. State Tracking** (Deduplication)
- Prevents 100s of duplicate emails
- Saves API quota
- Example: Track last-processed date per sender

**2. Hybrid Validation**
- Keyword filter (instant, free)
- AI only for ~20% edge cases
- 70-80% cost reduction

**3. Batch Operations**
- Notion export: batch 100 blocks at a time
- Email collection: batch fetch 20 emails
- Instagram: batch fetch 20 posts

**4. Caching**
- Cache OAuth2 tokens (refresh only when needed)
- Cache email sender lists
- Cache Instagram account IDs

**5. Lazy Loading**
- Load knowledge base on-demand
- Always-load: User profile, strategy, templates
- On-demand: Inspirations, domain knowledge

---

## Cost Optimization

### Free vs Paid APIs

**Free (No cost):**
- Gmail API (Google Cloud quota)
- Instagram Graph API (Facebook quota)
- Notion API
- RSS feeds

**Paid (Claude API):**
- Haiku model: ~$0.0002 per validation
- At 100 validations/month: ~$0.02
- At 10,000 validations/month: ~$2

**Savings Strategies:**
- Keyword validation for 70-80% of cases
- Batch operations to reduce API calls
- State tracking to prevent duplicates
- Optional advanced features (AI validation only with API key)

---

## Monitoring and Debugging

### Logging Points

**By Agent:**

```
@router: "Analyzing intent: [intent]" → @[agent]
@researcher: "Collected [N] emails from [sender]"
@planner: "Generated 30 ideas"
@creator: "Generated [type]: [title]"
@publisher: "Exported [N] items to Notion"
```

**By Integration:**

```
Gmail: "Connected to [email] ✓"
Instagram: "Collected [N] posts"
Notion: "Created database [name]"
```

### Debugging Checklist

If something breaks:

1. Check `.env` - Credentials correct?
2. Check logs - What's the last message?
3. Check knowledge base - Is data there?
4. Check API status - Are services up?
5. Check state tracking - Are we calling the same thing twice?
6. Check permissions - Do credentials have right scopes?

---

## Future Scalability

### Potential Enhancements

1. **More sources** (YouTube, TikTok, LinkedIn)
2. **Publishing integration** (auto-publish to Instagram)
3. **AI-powered recommendations** (what content works best)
4. **Team collaboration** (multi-user support)
5. **Analytics dashboard** (performance tracking)
6. **Scheduling** (auto-publish on schedule)
7. **A/B testing** (compare content variations)

### When to Extend

- New AI feature → Add to @learning
- New source → Add to @researcher
- New content type → Add to @planner/@creator
- New platform → Add to @publisher
- New user facing feature → Update @router

---

## Summary

The multi-agent architecture provides:

✅ **Separation of concerns** - Each agent has clear role
✅ **Scalability** - Easy to add new agents
✅ **Maintainability** - Small, focused code per agent
✅ **Resilience** - Graceful degradation when APIs fail
✅ **Cost efficiency** - Smart API usage patterns
✅ **User experience** - Seamless multi-step workflows

**Key Principle:** User is the creator. AI assists and accelerates, not replaces human creativity.
