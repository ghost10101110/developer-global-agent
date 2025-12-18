"""
Solution Matcher - Auto-discovers matching solutions when developer gets task.

Workflow:
1. Developer gets task: @developer implement: gmail_integration
2. TaskAnalyzer extracts keywords: [gmail, integration, api]
3. SolutionMatcher searches database
4. Scores relevance (0-100)
5. Auto-suggests top 3 matches
"""

import json
import logging
from pathlib import Path
from typing import List, Dict, Optional, Tuple

logger = logging.getLogger(__name__)


class TaskAnalyzer:
    """Analyzes developer tasks to extract requirements."""

    def analyze_task(self, task_description: str) -> Dict:
        """
        Parse task to extract requirements.

        Example:
            Task: "gmail_integration"
            → Keywords: [gmail, integration, api, oauth2, email]
            → Use case: email_collection
            → Complexity: medium
        """
        # TODO: Implement task analysis
        # 1. Extract keywords
        # 2. Detect use case (api_integration, validation, etc.)
        # 3. Estimate complexity (low/medium/high)
        # 4. Identify language (python, javascript, etc.)

        return {
            "keywords": [],
            "use_case": "",
            "complexity": "",
            "language": "python"
        }


class SolutionMatcher:
    """Matches developer tasks to existing solutions."""

    def __init__(self):
        self.solutions_db_path = Path.home() / ".claude-global" / "knowledge" / "solutions"
        self.index = self._load_index()
        self.search_index = self._load_search_index()
        self.analyzer = TaskAnalyzer()

    def _load_index(self) -> Dict:
        """Load master solutions index."""
        index_file = self.solutions_db_path / "_index.json"
        if index_file.exists():
            with open(index_file, 'r') as f:
                return json.load(f)
        return {}

    def _load_search_index(self) -> Dict:
        """Load search index."""
        search_file = self.solutions_db_path / "_search_index.json"
        if search_file.exists():
            with open(search_file, 'r') as f:
                return json.load(f)
        return {}

    def search_solutions(self, requirements: Dict) -> List[Tuple[str, float]]:
        """
        Search solutions database by requirements.

        Returns:
            List of (solution_id, relevance_score) tuples, sorted by relevance
        """
        # TODO: Implement solution search
        # 1. Search by keywords (from search_index)
        # 2. Search by API (from by_api)
        # 3. Search by use case (from by_use_case)
        # 4. Combine results

        return []

    def score_relevance(self, solution_id: str, requirements: Dict) -> float:
        """
        Score solution relevance (0-100).

        Factors:
        - Keyword overlap (40%)
        - API match (30%)
        - Use case match (20%)
        - Complexity match (10%)
        """
        # TODO: Implement relevance scoring
        return 0.0

    def auto_suggest(self, task_description: str) -> List[Dict]:
        """
        Analyze task and auto-suggest matching solutions.

        Returns:
            Top 3 matching solutions with metadata
        """
        # Analyze task
        requirements = self.analyzer.analyze_task(task_description)

        # Search for matching solutions
        matches = self.search_solutions(requirements)

        # Get solution details
        suggestions = []
        for solution_id, score in matches[:3]:
            solution = self.index.get('solutions', {}).get(solution_id)
            if solution:
                suggestions.append({
                    "id": solution_id,
                    "name": solution.get('name'),
                    "description": solution.get('description'),
                    "relevance": f"{int(score)}%",
                    "used_in": solution.get('used_in_projects', 0),
                    "reusability": solution.get('reusability_score')
                })

        return suggestions

    def display_suggestions(self, suggestions: List[Dict]):
        """Display auto-suggestions to developer."""
        if not suggestions:
            print("❌ No matching solutions found")
            return

        print(f"\n🔍 Found {len(suggestions)} matching implementations:\n")

        for i, suggestion in enumerate(suggestions, 1):
            print(f"{i}. {suggestion['name']} (relevance: {suggestion['relevance']})")
            print(f"   Reusability: {suggestion['reusability']}%")
            print(f"   Used in: {suggestion['used_in']} project(s)")
            print()

        response = input("Use solution #1 as base? (y/n): ").strip().lower()
        if response == 'y':
            print(f"✅ Copying {suggestions[0]['name']} to current project...")
            # TODO: Implement solution copying


def main():
    """Demo of solution matcher."""
    matcher = SolutionMatcher()

    # Test with example tasks
    test_tasks = [
        "gmail_integration",
        "notion_export",
        "instagram_collection"
    ]

    for task in test_tasks:
        print(f"\n📋 Task: {task}")
        suggestions = matcher.auto_suggest(task)
        matcher.display_suggestions(suggestions)


if __name__ == "__main__":
    main()
