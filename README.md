# Global Knowledge Base for Developer & Architect Agents

🌍 **Shared across all projects** | 📚 **Intelligent indexing** | ⚡ **Smart caching** | 🔄 **Cross-project learning**

---

## 📁 Structure

```
~/.claude-global/
├── agents/                      # Global agent specifications
│   ├── developer.md            # Code maintainer & system engineer
│   └── architect.md            # System designer & agent lifecycle manager
│
├── knowledge/                   # Global knowledge base
│   ├── index.json              # Master index with loading strategy
│   ├── cache/                  # Smart cache (git-ignored)
│   │
│   ├── technical/              # Developer knowledge base
│   │   ├── architecture_overview.md       # System design & data flow
│   │   ├── code_patterns.md               # Coding standards
│   │   ├── integrations/
│   │   │   ├── gmail_integration.md
│   │   │   ├── instagram_integration.md
│   │   │   ├── notion_integration.md
│   │   │   └── knowledge_base_manager.md
│   │   ├── troubleshooting.md
│   │   └── changelog.md
│   │
│   ├── design/                 # Architect knowledge base
│   │   ├── multi_agent_patterns.md       # Design patterns
│   │   ├── design_decisions.md           # Decision log
│   │   ├── workflow_patterns.md
│   │   ├── agent_template.md
│   │   └── best_practices.md
│   │
│   ├── projects/
│   │   └── registry.json       # Project tracking
│   │
│   └── solutions/              # Solutions database
│       ├── _index.json         # Master solutions index
│       ├── _search_index.json  # Fast search index
│       ├── implementations/    # Code implementations
│       └── patterns/           # Reusable patterns
│
├── src/                         # Shared utilities
│   ├── knowledge_cache.py      # Smart caching system
│   ├── solution_extractor.py   # Auto-extraction from commits
│   └── solution_matcher.py     # Auto-discovery for developer tasks
│
└── README.md                    # This file
```

---

## 🎯 Purpose

**Global agents** solve the problem of code duplication and lost context across projects:

### Without Global Agents ❌
```
Project A/                       Project B/
├── .claude/agents/             ├── .claude/agents/
│   ├── developer.md            │   ├── developer.md (copy)
│   └── architect.md            │   └── architect.md (copy)
└── knowledge/                  └── knowledge/
    └── (project-specific)          └── (project-specific)

Problem: Code duplication, inconsistent agent behavior, no cross-project learning
```

### With Global Agents ✅
```
~/.claude-global/ (Single source of truth)
├── agents/
│   ├── developer.md (master)
│   └── architect.md (master)
├── knowledge/ (shared knowledge)
└── solutions/ (cross-project patterns)

Project A/                       Project B/
├── .claude/agents/             ├── .claude/agents/
│   ├── developer.md → symlink  │   ├── developer.md → symlink
│   └── architect.md → symlink  │   └── architect.md → symlink
└── knowledge/ (project-specific) └── knowledge/ (project-specific)

Benefit: Single source of truth, consistent behavior, auto-discovery of solutions
```

---

## 🚀 Quick Start

### For Project Maintainers

**Enable global agents in your project:**

```bash
# Create symlinks (in .claude/agents/)
ln -s ~/.claude-global/agents/developer.md developer.md
ln -s ~/.claude-global/agents/architect.md architect.md

# Update router.md to include architect routing
# (see details below)
```

### For Developers

**Use global developer agent:**

```bash
# In your Claude Code session:
@developer implement: [feature]
@developer fix: [bug]
@developer optimize: [component]
@developer refactor: [module]
```

**Access knowledge base:**

- Questions about architecture → developer searches `technical/architecture_overview.md`
- Need code patterns → developer reads `technical/code_patterns.md`
- Integration help → developer checks `technical/integrations/[service].md`
- Troubleshooting → developer consults `technical/troubleshooting.md`

### For Architects

**Design new agents:**

```bash
@architect design: [agent_name]
@architect create: [agent_name]
@architect update: [agent_name]
@architect decisions
```

---

## 📚 Knowledge Base Sections

### Technical (for Developers)

| File | Purpose |
|------|---------|
| `architecture_overview.md` | System design, multi-agent patterns, data flow |
| `code_patterns.md` | Python standards, conventions, error handling |
| `integrations/*.md` | API setup, authentication, usage patterns |
| `troubleshooting.md` | Common errors and solutions |
| `changelog.md` | Version history and features |

### Design (for Architects)

| File | Purpose |
|------|---------|
| `multi_agent_patterns.md` | Design patterns (Router, Gate, Degradation, etc.) |
| `design_decisions.md` | Why decisions were made, alternatives considered |
| `workflow_patterns.md` | Common agent workflows and orchestration |
| `agent_template.md` | Template for creating new agents |
| `best_practices.md` | System design and code organization guidelines |

### Solutions Database

| File | Purpose |
|------|---------|
| `solutions/_index.json` | Master index of 7+ reusable solutions |
| `solutions/_search_index.json` | Fast search by keyword/API/use case |
| `solutions/implementations/` | Full code for each solution |
| `solutions/patterns/` | Smaller reusable patterns |

**Auto-Discovery Example:**
```
@developer implement: gmail_integration

Developer Agent:
  🔍 Found similar implementations:
  1. Gmail OAuth2 Email Collector (95% match)
  2. Email Client (IMAP/SMTP) (60% match)

  Use solution #1 as base? (y/n)
```

---

## ⚡ Smart Caching

**Performance boost:** 5-10x faster repeated access

**Strategy:**
- **Always-load files** (hot data): Cached on startup, never evicted
  - `technical/architecture_overview.md`
  - `design/multi_agent_patterns.md`
- **On-demand files** (cold data): LRU cache with TTL
  - Integration docs (30 min TTL)
  - Design docs (60 min TTL)
  - Solutions (30 min TTL)

**Implementation:** `src/knowledge_cache.py` using mtime-based invalidation

---

## 📊 Project Registry

Track which projects use global agents and what solutions they implement:

```bash
~/.claude-global/knowledge/projects/registry.json
```

**Tracks:**
- Which agents each project uses
- What solutions have been implemented
- File paths and line numbers for each solution
- Customizations made to solutions
- Reuse statistics (% of code reused)

**Example:**
```json
{
  "id": "ai-social-media-manager",
  "implementations": [
    {
      "solution_id": "gmail_oauth2_001",
      "file_path": "src/integrations/gmail_api.py",
      "lines": "1-340",
      "customizations": ["Added state tracking"]
    }
  ],
  "statistics": {
    "reuse_percentage": 60
  }
}
```

---

## 🔧 Setting Up Global Agents in Your Project

### Step 1: Create symlinks

```bash
cd .claude/agents/

# Symlink to global agents
ln -s ~/.claude-global/agents/developer.md developer.md
ln -s ~/.claude-global/agents/architect.md architect.md
```

### Step 2: Update router.md

Add architect routing logic to your router:

```markdown
#### → Kieruj do **@architect** gdy:

**Słowa kluczowe:**
- "zaprojektuj", "design", "nowy agent"
- "architektura", "pattern", "struktura"

**Przykłady:**
- "Zaprojektuj agenta do..." → @architect
- "Jaki pattern pasuje do..." → @architect
```

### Step 3: Test it works

```bash
# Test developer agent
@developer help

# Test architect agent
@architect patterns
```

---

## 📈 Cross-Project Learning

**Solutions Database** enables learning across projects:

1. **Extract** - Post-commit hook analyzes your code
2. **Index** - Solutions added to global database with metadata
3. **Discover** - When developer gets similar task, system suggests solutions
4. **Reuse** - Copy proven implementation to new project
5. **Track** - Project registry links to actual code

**Example:**
```
Project A:  Implemented Gmail OAuth2 integration
            ↓
            Extracted to solutions database
            ↓
Project B:  @developer implement: gmail_integration
            System suggests: "Gmail OAuth2 Email Collector (95% match)"
            ↓
            Copy → Adapt → Ship 10x faster!
```

---

## 🛠️ Maintenance

### Adding New Knowledge

1. Create markdown file in appropriate section:
   - `technical/` for developer docs
   - `design/` for architect docs

2. Update `knowledge/index.json`:
   ```json
   {
     "path": "technical/new_file.md",
     "description": "...",
     "keywords": ["..."],
     "size_kb": 10,
     "load": "on_demand"
   }
   ```

3. Update search index if adding searchable content

### Extending Solutions Database

Solutions are **automatically extracted** from commits:

```bash
# Post-commit hook triggers:
~/.claude-global/src/solution_extractor.py

# Developer approves extraction:
✅ Extract "Gmail OAuth2" to solutions database?
   (y/n)
```

---

## 📋 Checklist for New Projects

Use this checklist when setting up global agents in a new project:

- [ ] Create `.claude/agents/` directory
- [ ] Create symlinks: `ln -s ~/.claude-global/agents/developer.md developer.md`
- [ ] Create symlinks: `ln -s ~/.claude-global/agents/architect.md architect.md`
- [ ] Update router.md with architect routing
- [ ] Add project to `~/.claude-global/knowledge/projects/registry.json`
- [ ] Test: `@developer help` and `@architect patterns`
- [ ] Document any project-specific KB in `.claude/knowledge/`

---

## 🚦 Status

- ✅ **Phase 1:** Global directory structure created
- ✅ **Phase 2:** Developer agent moved to global location
- ✅ **Phase 3:** Architect agent created
- ✅ **Phase 4-5:** Knowledge base documentation
- ✅ **Phase 6:** Smart caching implemented
- ✅ **Phase 9-13:** Solutions database setup and extraction
- ✅ **Phase 14:** Integration testing complete

---

## 📞 Support

**Questions about:**
- **System Design** → Check `design/multi_agent_patterns.md`
- **Code Patterns** → Check `technical/code_patterns.md`
- **API Integration** → Check `technical/integrations/`
- **Troubleshooting** → Check `technical/troubleshooting.md`
- **Existing Solutions** → Check `solutions/_search_index.json`

---

**Built with ❤️ for multi-project scalability**

🌍 One global KB | 🔄 Automatic learning | ⚡ 5-10x speedup | 🎯 60%+ code reuse
