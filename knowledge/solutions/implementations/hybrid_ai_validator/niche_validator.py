"""
Niche Validation - AI Social Media Manager

Hybrid approach for validating content relevance to user's niche:
1. Quick keyword filter (free, instant)
2. AI validation with Haiku for edge cases (cheap, smart)

Cost optimization:
- Haiku API: ~$0.0002 per validation (12x cheaper than Sonnet)
- Keyword filter catches 70-80% cases → minimal API usage

Usage:
    validator = NicheValidator()
    result = validator.validate(content, user_profile)

    if result['relevant']:
        # Save to Notion
    else:
        # Skip this inspiration
"""

import os
import json
from pathlib import Path
from typing import Dict, Optional, List
import anthropic


class NicheValidator:
    """Validate content relevance to user's niche"""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize niche validator

        Args:
            api_key: Anthropic API key (optional, will use env var if not provided)
        """
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        self.client = None

        if self.api_key:
            self.client = anthropic.Anthropic(api_key=self.api_key)
        else:
            print("⚠️  ANTHROPIC_API_KEY not set - AI validation disabled")
            print("   Will use keyword-only validation (less accurate)")

        # Load user profile
        self.user_profile = self._load_user_profile()

        # Statistics
        self.stats = {
            'total_validations': 0,
            'keyword_accepts': 0,
            'keyword_rejects': 0,
            'ai_validations': 0,
            'ai_accepts': 0,
            'ai_rejects': 0
        }

    def _load_user_profile(self) -> Dict:
        """Load user profile from knowledge base"""
        profile_path = Path(__file__).parent.parent.parent / 'knowledge' / 'user' / 'profile.json'

        if profile_path.exists():
            with open(profile_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            # Default fallback
            return {
                'business': {
                    'niche': 'AI & Automation dla Biznesu',
                    'target_audience': {
                        'segments': ['Kancelarie prawne', 'Placówki medyczne', 'Firmy usługowe']
                    }
                },
                'goals': {
                    'primary': 'Leady i sprzedaż (kursy + automatyzacje)'
                }
            }

    def validate(
        self,
        content: Dict,
        method: str = 'hybrid'
    ) -> Dict:
        """
        Validate if content is relevant to user's niche

        Args:
            content: Content to validate with keys:
                - title: str
                - description: str (optional)
                - source: str (optional)
                - hashtags: list (optional)
            method: 'hybrid' (default), 'keyword', or 'ai'

        Returns:
            {
                'relevant': bool,
                'confidence': int (0-100),
                'method': str ('keyword' or 'ai'),
                'business_value': str (optional),
                'content_angle': str (optional),
                'reasoning': str,
                'cost': float (API cost in USD)
            }
        """
        self.stats['total_validations'] += 1

        if method == 'keyword':
            return self._keyword_validation(content)
        elif method == 'ai':
            return self._ai_validation(content)
        else:  # hybrid
            return self._hybrid_validation(content)

    def _keyword_validation(self, content: Dict) -> Dict:
        """Fast keyword-based validation"""

        # Combine all text
        text = ' '.join([
            content.get('title', ''),
            content.get('description', ''),
            ' '.join(content.get('hashtags', []))
        ]).lower()

        # Positive keywords (strong match = auto-accept)
        STRONG_POSITIVE = [
            'ai dla biznesu', 'business automation', 'legal tech',
            'medical ai', 'healthcare automation', 'law firm automation',
            'ai dla kancelarii', 'ai dla firm', 'automatyzacja procesów'
        ]

        # Positive keywords (good match)
        POSITIVE_KEYWORDS = [
            'ai', 'artificial intelligence', 'sztuczna inteligencja',
            'automation', 'automatyzacja', 'workflow',
            'chatgpt', 'gpt', 'claude', 'llm', 'language model',
            'n8n', 'zapier', 'make', 'integromat',
            'no-code', 'low-code', 'nocode',
            'agent', 'rag', 'embedding', 'vector',
            'business', 'biznes', 'firma', 'company',
            'productivity', 'efektywność', 'wydajność',
            'legal', 'prawny', 'kancelaria', 'lawyer',
            'medical', 'medyczny', 'healthcare', 'klinika'
        ]

        # Negative keywords (auto-reject)
        NEGATIVE_KEYWORDS = [
            'fitness', 'gym', 'workout', 'trening', 'ćwiczenia',
            'diet', 'dieta', 'odchudzanie', 'weight loss',
            'cooking', 'recipe', 'przepis', 'gotowanie',
            'gaming', 'gra', 'game', 'esport',
            'crypto', 'cryptocurrency', 'bitcoin', 'ethereum',
            'nft', 'blockchain', 'web3',
            'fashion', 'moda', 'beauty', 'makeup',
            'travel', 'podróż', 'tourism', 'turystyka',
            'dating', 'randki', 'relationship'
        ]

        # Check negative keywords first (auto-reject)
        for neg in NEGATIVE_KEYWORDS:
            if neg in text:
                self.stats['keyword_rejects'] += 1
                return {
                    'relevant': False,
                    'confidence': 95,
                    'method': 'keyword',
                    'reasoning': f'Znaleziono negative keyword: "{neg}" - nie pasuje do niszy',
                    'cost': 0.0
                }

        # Check strong positive (auto-accept)
        for strong in STRONG_POSITIVE:
            if strong in text:
                self.stats['keyword_accepts'] += 1
                return {
                    'relevant': True,
                    'confidence': 95,
                    'method': 'keyword',
                    'reasoning': f'Strong match: "{strong}" - idealnie pasuje do niszy',
                    'cost': 0.0
                }

        # Count positive keywords
        positive_count = sum(1 for kw in POSITIVE_KEYWORDS if kw in text)

        if positive_count >= 2:
            # Multiple positive keywords = high confidence accept
            self.stats['keyword_accepts'] += 1
            return {
                'relevant': True,
                'confidence': 85,
                'method': 'keyword',
                'reasoning': f'Znaleziono {positive_count} positive keywords - pasuje do niszy',
                'cost': 0.0
            }
        elif positive_count == 1:
            # Single keyword = uncertain (needs AI validation)
            return {
                'relevant': None,  # Uncertain
                'confidence': 50,
                'method': 'keyword',
                'reasoning': 'Tylko 1 positive keyword - wymaga AI validation',
                'cost': 0.0
            }
        else:
            # No positive keywords = likely reject
            self.stats['keyword_rejects'] += 1
            return {
                'relevant': False,
                'confidence': 70,
                'method': 'keyword',
                'reasoning': 'Brak positive keywords - prawdopodobnie nie pasuje',
                'cost': 0.0
            }

    def _ai_validation(self, content: Dict) -> Dict:
        """AI-powered validation using Claude Haiku"""

        if not self.client:
            # Fallback to keyword if no API key
            print("⚠️  No API key - falling back to keyword validation")
            return self._keyword_validation(content)

        # Prepare content text
        content_text = f"""
Tytuł: {content.get('title', 'N/A')}
Opis: {content.get('description', 'N/A')}
Źródło: {content.get('source', 'N/A')}
Hashtagi: {', '.join(content.get('hashtags', []))}
        """.strip()

        # Prepare user profile text
        niche = self.user_profile.get('business', {}).get('niche', 'AI & Automation')
        target_audience = ', '.join(
            self.user_profile.get('business', {}).get('target_audience', {}).get('segments', [])
        )
        business_goal = self.user_profile.get('goals', {}).get('primary', 'Sprzedaż kursów')

        # Build prompt
        prompt = f"""Jesteś ekspertem content marketingu dla AI & Automation Agency.

USER PROFILE:
- Nisza: {niche}
- Target audience: {target_audience}
- Cel biznesowy: {business_goal}

INSPIRACJA DO OCENY:
{content_text}

PYTANIA DO ROZWAŻENIA:
1. Czy to pasuje do niszy "{niche}"?
2. Jaką wartość da audience ({target_audience})?
3. Po co tworzyć ten content z perspektywy biznesu ({business_goal})?
4. Czy wspiera cel biznesowy?

Odpowiedz TYLKO w formacie JSON (bez markdown, tylko czysty JSON):
{{
  "relevant": true lub false,
  "confidence": 0-100,
  "business_value": "konkretna wartość dla target audience (lub null jeśli nie pasuje)",
  "content_angle": "jak przedstawić ten temat dla mojej niszy (lub null jeśli nie pasuje)",
  "recommendation": "ACCEPT" lub "REJECT",
  "reasoning": "krótkie wyjaśnienie decyzji (1-2 zdania)"
}}"""

        try:
            # Call Claude Haiku API
            response = self.client.messages.create(
                model="claude-3-5-haiku-20241022",  # Haiku = cheap
                max_tokens=500,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            # Parse response
            response_text = response.content[0].text.strip()

            # Try to extract JSON (in case there's markdown)
            if '```json' in response_text:
                response_text = response_text.split('```json')[1].split('```')[0].strip()
            elif '```' in response_text:
                response_text = response_text.split('```')[1].split('```')[0].strip()

            result = json.loads(response_text)

            # Calculate approximate cost
            # Haiku: $0.25 per 1M input tokens, $1.25 per 1M output tokens
            input_tokens = len(prompt.split()) * 1.3  # Rough estimate
            output_tokens = len(response_text.split()) * 1.3
            cost = (input_tokens / 1_000_000 * 0.25) + (output_tokens / 1_000_000 * 1.25)

            # Update stats
            self.stats['ai_validations'] += 1
            if result.get('relevant'):
                self.stats['ai_accepts'] += 1
            else:
                self.stats['ai_rejects'] += 1

            return {
                'relevant': result.get('relevant', False),
                'confidence': result.get('confidence', 50),
                'method': 'ai',
                'business_value': result.get('business_value'),
                'content_angle': result.get('content_angle'),
                'reasoning': result.get('reasoning', 'AI validation completed'),
                'cost': cost
            }

        except Exception as e:
            print(f"❌ AI validation error: {e}")
            # Fallback to keyword validation
            return self._keyword_validation(content)

    def _hybrid_validation(self, content: Dict) -> Dict:
        """
        Hybrid validation: keyword filter → AI for edge cases

        This is the most cost-effective approach:
        - 70-80% cases handled by keywords (free, instant)
        - 20-30% edge cases go to AI (cheap, accurate)
        """

        # Step 1: Keyword filter
        keyword_result = self._keyword_validation(content)

        # If keyword result is certain (confident), use it
        if keyword_result['relevant'] is not None and keyword_result['confidence'] >= 80:
            return keyword_result

        # Step 2: Uncertain cases → AI validation
        print(f"   🤖 Keyword uncertain ({keyword_result['confidence']}%) → using AI...")
        return self._ai_validation(content)

    def print_stats(self):
        """Print validation statistics"""
        total = self.stats['total_validations']

        if total == 0:
            print("\n📊 No validations yet")
            return

        print("\n" + "=" * 70)
        print("NICHE VALIDATION STATISTICS")
        print("=" * 70)

        print(f"\n📊 Total validations: {total}")

        print(f"\n🔤 Keyword validations:")
        print(f"   Accepts: {self.stats['keyword_accepts']} ({self.stats['keyword_accepts']/total*100:.1f}%)")
        print(f"   Rejects: {self.stats['keyword_rejects']} ({self.stats['keyword_rejects']/total*100:.1f}%)")

        print(f"\n🤖 AI validations:")
        print(f"   Total: {self.stats['ai_validations']} ({self.stats['ai_validations']/total*100:.1f}%)")
        print(f"   Accepts: {self.stats['ai_accepts']}")
        print(f"   Rejects: {self.stats['ai_rejects']}")

        # Calculate cost savings
        keyword_pct = (self.stats['keyword_accepts'] + self.stats['keyword_rejects']) / total * 100
        print(f"\n💰 Cost savings:")
        print(f"   Keyword filter handled: {keyword_pct:.1f}% (saved ~${self.stats['ai_validations'] * 0.0002:.4f})")
        print(f"   AI validations: {self.stats['ai_validations']} (cost ~${self.stats['ai_validations'] * 0.0002:.4f})")

        print("=" * 70)


# Testing
if __name__ == '__main__':
    print("Testing Niche Validator...")

    validator = NicheValidator()

    # Test cases
    test_cases = [
        {
            'title': 'ChatGPT for Legal Document Automation',
            'description': 'How law firms can save 5 hours daily using AI',
            'source': 'AI Breakfast Newsletter',
            'expected': True
        },
        {
            'title': 'Best Fitness AI Apps for 2025',
            'description': 'Track your workouts with artificial intelligence',
            'source': 'Fitness Newsletter',
            'expected': False
        },
        {
            'title': 'New AI Features in Google Workspace',
            'description': 'Productivity improvements for business users',
            'source': 'Tech Newsletter',
            'expected': True  # Uncertain → AI will decide
        },
        {
            'title': 'n8n Automation Workflows for Healthcare',
            'description': 'Automate patient record management',
            'source': 'Automation Weekly',
            'expected': True
        }
    ]

    print("\n" + "=" * 70)
    print("TESTING HYBRID VALIDATION")
    print("=" * 70)

    for i, test in enumerate(test_cases, 1):
        print(f"\n{'='*70}")
        print(f"TEST {i}: {test['title']}")
        print(f"{'='*70}")

        result = validator.validate({
            'title': test['title'],
            'description': test['description'],
            'source': test['source']
        })

        print(f"\n📊 Result:")
        print(f"   Relevant: {result['relevant']}")
        print(f"   Confidence: {result['confidence']}%")
        print(f"   Method: {result['method']}")
        print(f"   Cost: ${result['cost']:.6f}")
        print(f"   Reasoning: {result['reasoning']}")

        if result.get('business_value'):
            print(f"   Business Value: {result['business_value']}")
        if result.get('content_angle'):
            print(f"   Content Angle: {result['content_angle']}")

        match = "✅" if result['relevant'] == test['expected'] else "❌"
        print(f"\n{match} Expected: {test['expected']}, Got: {result['relevant']}")

    # Print stats
    validator.print_stats()

    print("\n✅ Niche validator testing complete!")
