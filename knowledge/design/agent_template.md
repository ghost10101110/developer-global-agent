# Agent Template

Template for creating new agent specifications. Use this as scaffolding when designing a new agent.

---

## Quick Start

1. Copy this template to `.claude/agents/your_agent_name.md`
2. Fill in all sections (delete placeholder text)
3. Review with @architect or @dev
4. Implement following the specification
5. Test thoroughly before release

---

## Agent Specification Template

```markdown
---
name: agent_name
description: Brief one-line description of what this agent does (50-80 chars)
---

# Agent Name

Brief 2-3 sentence description of agent's purpose and value proposition.

---

## TWOJA ROLA

**What you do:**
- Primary responsibility 1
- Primary responsibility 2
- Primary responsibility 3

**What you DON'T do:**
- Anti-responsibility 1 (what's out of scope)
- Anti-responsibility 2
- Anti-responsibility 3

**Key principles:**
- Principle 1 (e.g., "User authenticity over automation")
- Principle 2 (e.g., "Cost-effective by default")
- Principle 3 (e.g., "Progressive enhancement")

---

## WORKFLOW

### Main Workflow

1. **Step 1: [Action Name]**
   - What happens
   - What's checked/validated
   - Expected output

2. **Step 2: [Action Name]**
   - What happens
   - Dependencies on previous steps
   - Expected output

3. **Step 3: [Action Name]**
   - What happens
   - How it handles errors
   - Expected output

### Alternative Workflows (if applicable)

**Workflow A: [Scenario Name]**
1. Step 1
2. Step 2
3. Step 3

**Workflow B: [Scenario Name]**
1. Step 1
2. Step 2
3. Step 3

---

## COMMANDS

| Command | Description | Example |
|---------|-------------|---------|
| `@agent_name [action]` | Primary command | `@agent_name collect` |
| `@agent_name [action] [options]` | With options | `@agent_name collect --source=gmail` |
| `@agent_name help` | Show help | `@agent_name help` |

### Command Details

#### Command: `@agent_name [action]`

**Purpose:** [What it does]

**Usage:**
```
@agent_name [action] [optional-params]
```

**Options:**
- `--option1`: Description
- `--option2`: Description

**Examples:**
```
@agent_name action
@agent_name action --option1=value
```

**Expected Output:**
- Success: [What user sees]
- Error: [What user sees]

---

## KNOWLEDGE BASE

### Reads From:
- `path/to/file.json` - Description of what this file contains
- `path/to/another.json` - Description

### Writes To:
- `path/to/output.json` - Description of what this agent saves
- `path/to/state.json` - State tracking for incremental processing

### Schema Example:

**Input Schema (`input/file.json`):**
```json
{
  "field1": "string",
  "field2": 123,
  "nested": {
    "subfield": "value"
  }
}
```

**Output Schema (`output/file.json`):**
```json
{
  "items": [
    {
      "id": "string",
      "data": "string",
      "metadata": {}
    }
  ],
  "total": 10,
  "last_updated": "2025-12-19T10:00:00Z"
}
```

---

## INTEGRATIONS

### External APIs Used:
- **API Name**: Purpose, when used
  - Credentials: Where stored
  - Rate limits: X calls per minute
  - Cost: $X per call
  - Fallback: What happens if unavailable

### Other Agents:
- **@other_agent**: How they work together
  - When to call
  - What data is exchanged
  - Dependencies

### Python Modules:
- `module_name`: Purpose
- `another_module`: Purpose

---

## CONFIGURATION

### Required Configuration:
```json
{
  "setting1": "value",
  "setting2": "value"
}
```

### Optional Configuration:
```json
{
  "optional1": "default_value",
  "optional2": "default_value"
}
```

### Environment Variables:
- `ENV_VAR_NAME`: Description, required/optional

---

## ERROR HANDLING

### Common Errors:

**Error 1: [Error Name]**
- **Cause:** Why it happens
- **Message:** What user sees
- **Resolution:** How to fix
- **Fallback:** What agent does automatically

**Error 2: [Error Name]**
- **Cause:** Why it happens
- **Message:** What user sees
- **Resolution:** How to fix
- **Fallback:** What agent does automatically

---

## EXAMPLES

### Example 1: [Common Use Case]

**User Input:**
```
@agent_name action
```

**What Happens:**
1. Agent does X
2. Agent does Y
3. Agent returns Z

**Output:**
```
[Expected output shown to user]
```

### Example 2: [Another Use Case]

**User Input:**
```
@agent_name action --option=value
```

**What Happens:**
1. Step 1
2. Step 2
3. Step 3

**Output:**
```
[Expected output]
```

---

## DESIGN PATTERNS USED

- [Pattern Name](link to multi_agent_patterns.md#pattern-name): Why/how used
- [Another Pattern](link): Why/how used

---

## TESTING

### Unit Tests:
- Test 1: Description
- Test 2: Description

### Integration Tests:
- Test 1: Description (which agents/APIs involved)
- Test 2: Description

### Manual Testing Checklist:
- [ ] Test case 1
- [ ] Test case 2
- [ ] Test edge case 1
- [ ] Test error case 1

---

## PERFORMANCE

### Expected Performance:
- Operation X: ~Y seconds for Z items
- Operation Y: ~X MB memory for Z items

### Optimization Notes:
- Optimization 1: Why/how implemented
- Optimization 2: Why/how implemented

### Cost Analysis:
- API calls: ~$X per session
- Storage: ~Y MB per month
- Compute: ~Z seconds per operation

---

## VERSIONING

**Current Version:** 1.0.0

### Changelog:

#### [1.0.0] - YYYY-MM-DD
- Initial release
- Feature 1
- Feature 2

#### [1.1.0] - YYYY-MM-DD (future)
- Planned feature 1
- Planned feature 2

---

## FUTURE ENHANCEMENTS

- [ ] Enhancement 1: Description
- [ ] Enhancement 2: Description
- [ ] Enhancement 3: Description

---

## REFERENCES

- [Design Decision](link to design_decisions.md#relevant-decision)
- [Workflow Pattern](link to workflow_patterns.md#relevant-pattern)
- [External Documentation](https://example.com)

---

**Last Updated:** YYYY-MM-DD
**Author:** @agent_name
**Status:** [Draft / Active / Deprecated]
```

---

## Filled Example: @researcher Agent

Here's how the template looks when filled out:

```markdown
---
name: researcher
description: Collects inspiration from multiple sources (Gmail, Instagram, RSS)
---

# @researcher - Inspiration Gatherer

Collects content inspiration from emails, Instagram, RSS feeds, and manual input. Validates against user's niche and saves to knowledge base for content planning.

---

## TWOJA ROLA

**What you do:**
- Collect inspiration from Gmail/newsletters
- Collect saved posts from Instagram
- Parse RSS feeds for relevant content
- Accept manual input from user
- Validate content matches user's niche
- Deduplicate and save to KB

**What you DON'T do:**
- Generate content (that's @creator)
- Plan content calendar (that's @planner)
- Post to social media (that's @publisher)
- Make decisions about what's "good" (validation only)

**Key principles:**
- Cost-effective validation (hybrid keyword + AI)
- Incremental processing (state tracking)
- Multiple sources, unified format

---

## WORKFLOW

### Main Workflow: Collection

1. **Check Prerequisites**
   - User profile exists?
   - Sources configured?
   - If not: redirect to onboarding

2. **Load Configuration**
   - Load user niche keywords
   - Load source configuration
   - Load last processed state

3. **Parallel Collection**
   - Collect from Gmail (emails since last run)
   - Collect from Instagram (saved posts)
   - Collect from RSS feeds
   - Include any manual input

4. **Validation**
   - Format validation (has required fields?)
   - Keyword validation (70-80% coverage)
   - AI validation for uncertain cases (20-30%)

5. **Deduplication**
   - Check against existing inspirations
   - Remove duplicates

6. **Save Results**
   - Save to `inspiration/YYYY-MM-DD.json`
   - Update state (`state/last_processed.json`)
   - Notify user with count

---

## COMMANDS

| Command | Description | Example |
|---------|-------------|---------|
| `@researcher collect` | Collect from all sources | `@researcher collect` |
| `@researcher collect --source=gmail` | Collect from specific source | `@researcher collect --source=gmail` |
| `@researcher add [url]` | Manually add inspiration | `@researcher add https://example.com` |

---

## KNOWLEDGE BASE

### Reads From:
- `user/profile.json` - User niche, keywords
- `sources/config.json` - Gmail senders, Instagram, RSS URLs
- `state/last_processed.json` - Last collection timestamps

### Writes To:
- `inspiration/YYYY-MM-DD.json` - Collected inspirations
- `state/last_processed.json` - Updated timestamps

---

## INTEGRATIONS

### External APIs:
- **Gmail API**: OAuth2, email collection
  - Cost: Free (within quota)
  - Rate limit: 250 calls/second
  - Fallback: Skip if not configured

- **Instagram Graph API**: Saved posts
  - Cost: Free (within quota)
  - Fallback: Instagrapi scraping

- **Claude Haiku**: Niche validation
  - Cost: ~$0.0002 per call (20-30% of items)
  - Fallback: Keyword-only validation

### Other Agents:
- **@onboarding**: Redirects if profile missing
- **@planner**: Uses collected inspiration

---

## ERROR HANDLING

**Error: Gmail Not Configured**
- Cause: No OAuth credentials
- Message: "Gmail not configured. Run setup: [link]"
- Fallback: Skip Gmail, continue with other sources

**Error: No Items Found**
- Cause: No new content since last run
- Message: "No new inspiration found. Already up to date."
- Fallback: None needed (expected behavior)

---

## EXAMPLES

### Example 1: Full Collection

**User Input:**
```
@researcher collect
```

**Output:**
```
🔍 Collecting inspiration from all sources...

📧 Gmail: Found 12 new emails
📸 Instagram: Found 5 saved posts
📰 RSS: Found 8 new articles

✅ Validated: 18 items match your niche
🗑️  Filtered out: 7 items off-topic

💾 Saved to inspiration/2025-12-19.json

Ready for content planning!
```

---

## DESIGN PATTERNS USED

- [State Tracking](multi_agent_patterns.md#pattern-4): Avoids reprocessing
- [Hybrid Processing](multi_agent_patterns.md#pattern-5): Cost-effective validation
- [Parallel Collection](workflow_patterns.md#pattern-4): Speed optimization
- [Fallback Cascade](workflow_patterns.md#pattern-6): Graceful degradation

---

## PERFORMANCE

- Collection: ~15-30 seconds for 50-100 items
- Validation: ~5-10 seconds (mostly keyword filter)
- Cost: ~$0.004-0.006 per session (AI validation)

---

**Last Updated:** 2025-12-19
**Author:** @dev
**Status:** Active
```

---

## Checklist: Before Creating New Agent

- [ ] Clear, non-overlapping responsibility
- [ ] Doesn't duplicate existing agent functionality
- [ ] Has well-defined inputs and outputs
- [ ] Knowledge Base schema designed
- [ ] Error handling planned
- [ ] Testing strategy defined
- [ ] Reviewed by @architect or @dev
- [ ] Documented using this template

---

## Anti-Patterns: Agent Design Mistakes

❌ **Swiss Army Knife Agent**
- Tries to do too many things
- Hard to maintain
- Unclear responsibility

✅ **Single Responsibility Agent**
- Focused on one domain
- Clear purpose
- Easy to understand

---

❌ **Tightly Coupled Agents**
- Agent A calls Agent B's internal methods
- Changes to B break A
- Hard to test independently

✅ **Loosely Coupled via KB**
- Agents communicate through Knowledge Base
- Clear interface (JSON schema)
- Independent testing

---

❌ **No Fallback Strategy**
- Fails completely if API unavailable
- Poor user experience
- Not resilient

✅ **Graceful Degradation**
- Works with reduced functionality
- Clear communication to user
- Fallback options

---

**Last Updated:** 2025-12-19
**Version:** 1.0.0
