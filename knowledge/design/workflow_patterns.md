# Agent Workflow Patterns

Common workflow patterns used across agents for interaction, orchestration, and task execution.

---

## Overview

Workflows define how agents process tasks from start to finish. This document catalogs proven workflow patterns that ensure consistency, reliability, and good user experience across the multi-agent system.

---

## Pattern 1: Linear Sequential Workflow

**Description:** Execute steps in strict order, one after another.

**Structure:**
```
Step 1 → Step 2 → Step 3 → Step 4 → Done
```

**When to use:**
- Tasks with clear dependencies
- Each step requires previous step's output
- No parallelization possible

**Example - Content Planning:**
```
1. Load user profile & strategy
2. Load inspirations from KB
3. Generate 30 content ideas
4. Assign content types
5. Create outlines for each
6. Save to KB
7. Notify user
```

**Implementation:**
```python
def plan_content():
    # Step 1
    profile = load_profile()
    strategy = load_strategy()

    # Step 2
    inspirations = load_inspirations()

    # Step 3
    ideas = generate_ideas(profile, strategy, inspirations)

    # Step 4
    typed_ideas = assign_content_types(ideas, strategy)

    # Step 5
    outlined = create_outlines(typed_ideas, profile)

    # Step 6
    save_to_kb(outlined)

    # Step 7
    notify_user()
```

---

## Pattern 2: Gate-Check Workflow

**Description:** Check prerequisites before allowing execution.

**Structure:**
```
Request
    ↓
Check Prerequisites
    ├─ NOT MET → Redirect/Error
    └─ MET → Execute
```

**When to use:**
- Requires user setup (profile, API keys)
- Onboarding needed
- Permissions required

**Example - Research Workflow:**
```
1. User requests: "Collect inspiration from Gmail"
2. Check: Does user/profile.json exist?
   - NO → Redirect to @onboarding
   - YES → Continue
3. Check: Are Gmail credentials configured?
   - NO → Show setup instructions
   - YES → Continue
4. Execute collection
```

**Implementation:**
```python
def collect_inspiration():
    # Gate 1: Profile exists?
    if not kb.exists('user/profile.json'):
        return redirect_to_onboarding()

    # Gate 2: Gmail configured?
    if not has_gmail_credentials():
        return show_gmail_setup_instructions()

    # Gates passed, execute
    return perform_collection()
```

---

## Pattern 3: Iterative Refinement Workflow

**Description:** Generate, present to user, refine based on feedback, repeat.

**Structure:**
```
Generate → Show User → Feedback?
    ├─ OK → Done
    └─ Changes → Refine → Show User (loop)
```

**When to use:**
- User input critical for quality
- Creative/subjective output
- Iterative improvement needed

**Example - Content Creation:**
```
1. Generate outline based on user style
2. Show outline to user
3. User feedback:
   - "OK" → Mark as approved, done
   - "Change X" → Refine outline, show again
   - "Regenerate" → Generate new outline, show again
4. Repeat until approved
```

**Implementation:**
```python
def create_content_with_feedback():
    outline = generate_outline(user_style)

    while True:
        show_to_user(outline)
        feedback = get_user_feedback()

        if feedback == "OK":
            save_approved(outline)
            break
        elif feedback.startswith("Change"):
            outline = refine_outline(outline, feedback)
        elif feedback == "Regenerate":
            outline = generate_outline(user_style)
```

---

## Pattern 4: Parallel Collection with Aggregation

**Description:** Collect from multiple sources in parallel, aggregate results.

**Structure:**
```
Start
    ↓
Parallel Collection
    ├─ Source A → Results A
    ├─ Source B → Results B
    └─ Source C → Results C
    ↓
Aggregate + Deduplicate
    ↓
Process Combined Results
```

**When to use:**
- Multiple independent data sources
- Time-sensitive (parallelization speeds up)
- Sources don't depend on each other

**Example - Multi-Source Research:**
```
1. Start collection
2. Parallel:
   - Collect from Gmail (emails)
   - Collect from Instagram (saved posts)
   - Collect from RSS feeds
3. Aggregate all results
4. Deduplicate
5. Validate against niche
6. Save to KB
```

**Implementation:**
```python
from concurrent.futures import ThreadPoolExecutor

def collect_from_all_sources():
    sources = [
        collect_gmail,
        collect_instagram,
        collect_rss
    ]

    # Parallel execution
    with ThreadPoolExecutor(max_workers=3) as executor:
        results = list(executor.map(lambda f: f(), sources))

    # Aggregate
    all_items = []
    for result in results:
        all_items.extend(result)

    # Deduplicate
    unique_items = deduplicate(all_items)

    # Validate
    validated = validate_niche(unique_items)

    # Save
    save_to_kb(validated)
```

---

## Pattern 5: State-Tracked Incremental Workflow

**Description:** Process only new items since last run, update state.

**Structure:**
```
Load State (last processed timestamp/ID)
    ↓
Fetch New Items (since last state)
    ↓
Process New Items
    ↓
Update State (new timestamp/ID)
```

**When to use:**
- Periodic/recurring tasks
- Large datasets (don't reprocess everything)
- API rate limits

**Example - Email Collection:**
```
1. Load state: last_processed_date per sender
2. For each sender:
   - Fetch emails since last_processed_date
   - Process new emails
   - Update last_processed_date for sender
3. Save updated state
```

**Implementation:**
```python
def collect_emails_incremental():
    # Load state
    state = kb.load('state/email_collection.json')

    for sender in config.senders:
        last_date = state.get(sender, '1970-01-01')

        # Fetch only new
        new_emails = gmail.get_emails_since(sender, last_date)

        # Process
        processed = process_emails(new_emails)
        save_to_kb(processed)

        # Update state
        state[sender] = datetime.now().isoformat()

    # Save state
    kb.save('state/email_collection.json', state)
```

---

## Pattern 6: Fallback Cascade Workflow

**Description:** Try primary method, if fails try fallback, if fails try last resort.

**Structure:**
```
Try Primary Method
    ↓
Success? → Done
    ↓
Fail → Try Fallback Method
    ↓
Success? → Done
    ↓
Fail → Try Last Resort
    ↓
Success? → Done
    ↓
Fail → Error with clear message
```

**When to use:**
- External dependencies might fail
- Multiple ways to accomplish same goal
- Graceful degradation needed

**Example - Instagram Collection:**
```
1. Try: Instagram Graph API (official)
   - Success → Return data
   - Fail (not configured) → Try fallback
2. Try: Instagrapi (scraping)
   - Success → Return data
   - Fail → Try last resort
3. Try: Manual input prompt
   - User provides data manually
   - Success → Return data
4. All failed → Show error: "Configure Instagram API or provide manual input"
```

**Implementation:**
```python
def collect_instagram():
    # Primary: Graph API
    try:
        return collect_via_graph_api()
    except NotConfiguredError:
        pass

    # Fallback: Scraping
    try:
        return collect_via_scraping()
    except ScrapingError:
        pass

    # Last resort: Manual
    return prompt_manual_input()
```

---

## Pattern 7: Batch Processing with Progress Tracking

**Description:** Process large dataset in batches, show progress, allow interruption.

**Structure:**
```
Load Dataset
    ↓
Split into Batches
    ↓
For Each Batch:
    ├─ Process Batch
    ├─ Update Progress (X/Y complete)
    ├─ Save Partial Results
    └─ Check: User interrupted?
        ├─ YES → Save state, stop
        └─ NO → Continue
    ↓
All Batches Done
```

**When to use:**
- Large datasets (100+ items)
- Long-running operations (>30 seconds)
- User might want to interrupt

**Example - Content Generation:**
```
1. Load 30 content ideas
2. Split into batches of 5
3. For each batch (6 total):
   - Generate content for 5 items
   - Show progress: "Generated 5/30"
   - Save partial results
   - Check if user wants to stop
4. Done: "Generated 30/30 items"
```

**Implementation:**
```python
def generate_content_batch(ideas):
    batch_size = 5
    total = len(ideas)

    for i in range(0, total, batch_size):
        batch = ideas[i:i+batch_size]

        # Process batch
        generated = [generate_item(idea) for idea in batch]

        # Save partial results
        save_to_kb(generated)

        # Update progress
        completed = min(i + batch_size, total)
        print(f"Generated {completed}/{total}")

        # Check interruption
        if user_interrupted():
            print("Stopped by user. Progress saved.")
            return

    print(f"Complete! Generated {total}/{total} items")
```

---

## Pattern 8: Validation Pipeline Workflow

**Description:** Multi-stage validation with early rejection.

**Structure:**
```
Input Items
    ↓
Stage 1: Quick Filter (reject obvious fails)
    ↓
Stage 2: Medium Validation (reject likely fails)
    ↓
Stage 3: Deep Validation (accept only best)
    ↓
Validated Items
```

**When to use:**
- Quality control needed
- Multiple validation criteria
- Want to optimize (reject bad items early)

**Example - Inspiration Validation:**
```
1. Stage 1: Format check (has title? has source?)
   - Reject: Missing required fields
2. Stage 2: Keyword filter (matches niche?)
   - Reject: Off-topic content
3. Stage 3: AI validation (high quality?)
   - Reject: Low quality, not actionable
4. Accept: High-quality, niche-relevant inspiration
```

**Implementation:**
```python
def validate_inspirations(items):
    validated = []

    for item in items:
        # Stage 1: Format
        if not has_required_fields(item):
            continue  # Reject

        # Stage 2: Keyword
        if not matches_niche_keywords(item):
            continue  # Reject

        # Stage 3: AI (for uncertain cases)
        if is_uncertain(item):
            if not ai_validate(item):
                continue  # Reject

        # Passed all stages
        validated.append(item)

    return validated
```

---

## Pattern 9: User-in-the-Loop Workflow

**Description:** AI suggests, user approves/modifies, AI learns.

**Structure:**
```
AI: Generate Suggestion
    ↓
User: Review
    ├─ Approve → Use as-is
    ├─ Modify → User edits
    └─ Reject → AI regenerates
    ↓
AI: Learn from user's choice
```

**When to use:**
- Creative/subjective outputs
- User expertise valuable
- AI should improve over time

**Example - Style Learning:**
```
1. AI: Generate caption using learned style
2. User: Reviews caption
   - "Perfect" → Save as-is, reinforce style
   - Edits caption → Save edits, learn from changes
   - "Try again" → Regenerate
3. AI: Analyze user's edits
   - What did they change? (tone, emojis, CTAs)
   - Update style profile
4. Next time: Use updated style
```

**Implementation:**
```python
def create_with_user_input(idea):
    # AI generates
    caption = generate_caption(idea, user_style)

    # User reviews
    show_to_user(caption)
    action = get_user_action()

    if action == "approve":
        save_approved(caption)
        reinforce_style(caption)
    elif action == "edit":
        edited = user_edit(caption)
        save_approved(edited)
        learn_from_edits(caption, edited)  # Update style
    elif action == "reject":
        return create_with_user_input(idea)  # Retry
```

---

## Pattern 10: Rollback-Safe Transaction Workflow

**Description:** Backup before changes, validate after, rollback if needed.

**Structure:**
```
Backup Current State
    ↓
Execute Changes
    ↓
Validate New State
    ├─ VALID → Commit (delete backup)
    └─ INVALID → Rollback (restore backup)
```

**When to use:**
- Modifying critical data
- Changes might fail/corrupt
- Need ability to undo

**Example - Profile Update:**
```
1. Backup: Copy user/profile.json → user/profile.json.backup
2. Execute: Update profile with new data
3. Validate: Check JSON schema, required fields
   - Valid → Delete backup, done
   - Invalid → Restore from backup, show error
```

**Implementation:**
```python
def update_profile(new_data):
    profile_path = 'user/profile.json'
    backup_path = 'user/profile.json.backup'

    # Backup
    kb.copy(profile_path, backup_path)

    try:
        # Execute change
        kb.save(profile_path, new_data)

        # Validate
        profile = kb.load(profile_path)
        validate_schema(profile)

        # Success - delete backup
        kb.delete(backup_path)
        return "Profile updated successfully"

    except Exception as e:
        # Rollback
        kb.copy(backup_path, profile_path)
        kb.delete(backup_path)
        return f"Update failed, rolled back: {e}"
```

---

## Workflow Selection Guide

| Use Case | Recommended Workflow |
|----------|---------------------|
| Simple task with clear steps | Linear Sequential |
| Requires user setup first | Gate-Check |
| User feedback needed | Iterative Refinement |
| Multiple independent sources | Parallel Collection |
| Recurring/periodic tasks | State-Tracked Incremental |
| External API might fail | Fallback Cascade |
| Large dataset (100+ items) | Batch Processing |
| Quality control important | Validation Pipeline |
| User expertise valuable | User-in-the-Loop |
| Critical data changes | Rollback-Safe Transaction |

---

## Workflow Composition

Complex workflows can combine multiple patterns:

**Example - Full Content Pipeline:**
```
1. Gate-Check (profile exists?)
2. Parallel Collection (Gmail + Instagram + RSS)
3. Validation Pipeline (format → keywords → AI)
4. State-Tracked Incremental (save processed state)
5. Batch Processing (generate 30 ideas in batches)
6. User-in-the-Loop (user approves plan)
7. Iterative Refinement (user feedback on outlines)
8. Rollback-Safe Transaction (save final plan)
```

---

## Best Practices

### 1. Always Show Progress
```python
# Good
for i, item in enumerate(items):
    process(item)
    print(f"Processed {i+1}/{len(items)}")

# Bad
for item in items:
    process(item)  # User has no idea what's happening
```

### 2. Make Workflows Interruptible
```python
# Good
for item in items:
    if user_interrupted():
        save_state()
        return "Stopped by user"
    process(item)

# Bad
for item in items:
    process(item)  # Can't stop until done
```

### 3. Handle Errors Gracefully
```python
# Good
try:
    result = risky_operation()
except KnownError as e:
    show_user_friendly_message(e)
    try_fallback()

# Bad
result = risky_operation()  # Crashes on error
```

### 4. Validate Inputs Early
```python
# Good
def process(data):
    if not validate_input(data):
        return error("Invalid input")
    # ... rest of processing

# Bad
def process(data):
    # ... 100 lines of processing
    if not valid:  # Too late!
        return error()
```

### 5. Save State Frequently
```python
# Good
for batch in batches:
    process_batch(batch)
    save_state()  # Saved after each batch

# Bad
for batch in batches:
    process_batch(batch)
save_state()  # Only saved at end (lose progress if crash)
```

---

**Last Updated:** 2025-12-19
**Version:** 1.0.0
