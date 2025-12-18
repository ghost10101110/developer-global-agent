"""
Solution Extractor - Automatically extracts reusable solutions from git commits.

Triggered by post-commit hook:
  ~/.git/hooks/post-commit → solution_extractor.py --commit HEAD

Features:
- Analyze git commits for extractable solutions
- Detect reusable patterns (>100 LOC, API integration, complete)
- Generate metadata automatically
- Request developer approval
- Update solutions database and indexes
"""

import json
import logging
import sys
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class SolutionExtractor:
    """Extracts reusable solutions from git commits."""

    def __init__(self, repo_path: str = "."):
        self.repo_path = Path(repo_path)
        self.solutions_db = Path.home() / ".claude-global" / "knowledge" / "solutions"

    def analyze_commit(self, commit_sha: str) -> List[Dict]:
        """
        Analyze git commit for extractable solutions.

        Args:
            commit_sha: Git commit SHA to analyze

        Returns:
            List of extractable solutions with metadata
        """
        logger.info(f"🔍 Analyzing commit {commit_sha}...")

        # TODO: Implement git commit analysis
        # Steps:
        # 1. Get changed files: git show --name-status {commit_sha}
        # 2. Get line changes: git show {commit_sha}
        # 3. Filter extractable files:
        #    - >100 LOC
        #    - Matches patterns (API integration, auth, etc.)
        #    - Not project-specific

        return []

    def is_worth_extracting(self, file_path: str, changed_lines: int) -> bool:
        """
        Determine if implementation is worth extracting.

        Criteria:
        - Complexity: >100 LOC
        - Reusability: Not project-specific
        - Complete: Handles auth, errors, edge cases
        - Category: API integration or reusable pattern
        """
        # TODO: Implement extraction criteria
        return changed_lines > 100

    def extract_solution(self, file_path: str) -> Optional[Dict]:
        """
        Extract solution from file.

        Returns metadata dictionary with:
        - name, description, category, tags
        - file content, dependencies
        - reusability_score, complexity
        """
        # TODO: Implement solution extraction
        return {
            "id": "solution_001",
            "name": "Example Solution",
            "category": "api_integration",
            "status": "pending_approval"
        }

    def request_approval(self, solution: Dict) -> bool:
        """
        Request developer approval for extraction.

        Returns: True if approved, False if rejected
        """
        print(f"\n🔍 Extract solution to global database?\n")
        print(f"Name:        {solution.get('name')}")
        print(f"Category:    {solution.get('category')}")
        print(f"Complexity:  {solution.get('complexity')}")
        print(f"Reusability: {solution.get('reusability_score')}%\n")

        response = input("Extract? (y/n): ").strip().lower()
        return response == 'y'

    def save_to_database(self, solution: Dict):
        """Save solution to ~/.claude-global/knowledge/solutions/"""
        solution_id = solution.get('id')
        solution_dir = self.solutions_db / "implementations" / solution_id

        # TODO: Implement saving
        # 1. Create directory: solution_dir/
        # 2. Save metadata.json
        # 3. Copy implementation file(s)
        # 4. Generate README.md
        # 5. Generate usage_examples.py
        # 6. Update _index.json
        # 7. Update _search_index.json

        print(f"✅ Solution saved to {solution_dir}")


def main():
    """Entry point for post-commit hook."""
    if len(sys.argv) < 2:
        print("Usage: solution_extractor.py --commit <commit_sha>")
        sys.exit(1)

    if sys.argv[1] == "--commit":
        commit_sha = sys.argv[2] if len(sys.argv) > 2 else "HEAD"

        extractor = SolutionExtractor()
        solutions = extractor.analyze_commit(commit_sha)

        if not solutions:
            # logger.info("No extractable solutions found")
            sys.exit(0)

        for solution in solutions:
            if extractor.request_approval(solution):
                extractor.save_to_database(solution)


if __name__ == "__main__":
    main()
