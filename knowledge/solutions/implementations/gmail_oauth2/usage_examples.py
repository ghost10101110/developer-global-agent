"""
Usage Examples for Gmail OAuth2 Email Collector

Demonstrates common patterns and use cases for collecting emails from Gmail.
"""

from gmail_collector import GmailCollector
from datetime import datetime
import json


# ============================================================================
# EXAMPLE 1: Simple Email Collection
# ============================================================================

def example_1_simple_collection():
    """Collect emails from a single newsletter"""
    print("\n" + "=" * 70)
    print("EXAMPLE 1: Simple Email Collection")
    print("=" * 70)

    gmail = GmailCollector()

    # Get emails from last week
    emails = gmail.get_emails_from_sender(
        'newsletter@example.com',
        days=7,
        max_results=20
    )

    print(f"\n📧 Found {len(emails)} emails")

    # Process first email as example
    if emails:
        email = emails[0]
        print(f"\n📋 Sample Email:")
        print(f"   Subject: {email['subject']}")
        print(f"   From: {email['sender']}")
        print(f"   Date: {email['date_str']}")
        print(f"   Links found: {email['link_count']}")
        print(f"   Preview: {email['body_preview'][:100]}...")


# ============================================================================
# EXAMPLE 2: Bulk Collection from Multiple Newsletters
# ============================================================================

def example_2_bulk_collection():
    """Collect from multiple newsletter sources"""
    print("\n" + "=" * 70)
    print("EXAMPLE 2: Bulk Collection from Multiple Senders")
    print("=" * 70)

    gmail = GmailCollector()

    newsletters = [
        'newsletter@hackernews.com',
        'digest@medium.com',
        'updates@substack.com',
    ]

    results = gmail.get_all_emails_from_senders(
        newsletters,
        days=14,
        max_per_sender=30
    )

    print(f"\n📊 Collection Results:")
    total_emails = 0
    for sender, emails in results.items():
        print(f"\n   {sender}")
        print(f"      📧 {len(emails)} emails")

        if emails:
            latest = emails[0]
            print(f"      📅 Latest: {latest['date_str']}")
            print(f"      🔗 Links: {latest['link_count']}")

        total_emails += len(emails)

    print(f"\n✅ Total: {total_emails} emails collected")


# ============================================================================
# EXAMPLE 3: Date-Based Filtering
# ============================================================================

def example_3_date_filtering():
    """Collect emails from specific date range"""
    print("\n" + "=" * 70)
    print("EXAMPLE 3: Date-Based Filtering")
    print("=" * 70)

    gmail = GmailCollector()

    # Get emails from past 30 days
    print("\n📅 Collecting emails from last 30 days...")
    emails_30d = gmail.get_emails_from_sender(
        'newsletter@example.com',
        days=30,
        max_results=50
    )
    print(f"   Found: {len(emails_30d)} emails")

    # Get emails from last 7 days
    print("\n📅 Collecting emails from last 7 days...")
    emails_7d = gmail.get_emails_from_sender(
        'newsletter@example.com',
        days=7,
        max_results=50
    )
    print(f"   Found: {len(emails_7d)} emails")

    # Difference
    new_emails = len(emails_30d) - len(emails_7d)
    print(f"\n   📧 New emails in past week: {new_emails}")


# ============================================================================
# EXAMPLE 4: Link Extraction
# ============================================================================

def example_4_link_extraction():
    """Extract all links from collected emails"""
    print("\n" + "=" * 70)
    print("EXAMPLE 4: Link Extraction")
    print("=" * 70)

    gmail = GmailCollector()

    emails = gmail.get_emails_from_sender(
        'newsletter@example.com',
        days=7,
        max_results=10
    )

    print(f"\n📧 Processing {len(emails)} emails...\n")

    all_links = set()

    for i, email in enumerate(emails, 1):
        print(f"{i}. {email['subject']}")
        print(f"   🔗 Links: {email['link_count']}")

        for link in email['links'][:3]:  # Show first 3 links
            print(f"      • {link}")
            all_links.add(link)

        if email['link_count'] > 3:
            print(f"      ... and {email['link_count'] - 3} more")

    print(f"\n📊 Total unique links: {len(all_links)}")


# ============================================================================
# EXAMPLE 5: Save to JSON for Further Processing
# ============================================================================

def example_5_save_to_json():
    """Collect emails and save to JSON file"""
    print("\n" + "=" * 70)
    print("EXAMPLE 5: Save to JSON")
    print("=" * 70)

    gmail = GmailCollector()

    emails = gmail.get_emails_from_sender(
        'newsletter@example.com',
        days=7,
        max_results=20
    )

    # Save to file
    output_file = 'emails.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(emails, f, indent=2, ensure_ascii=False)

    print(f"\n✅ Saved {len(emails)} emails to {output_file}")

    # Show file size
    import os
    size_kb = os.path.getsize(output_file) / 1024
    print(f"   File size: {size_kb:.1f} KB")


# ============================================================================
# EXAMPLE 6: With State Tracking (Deduplication)
# ============================================================================

def example_6_with_state_tracking():
    """Collect emails with automatic deduplication"""
    print("\n" + "=" * 70)
    print("EXAMPLE 6: With State Tracking (Deduplication)")
    print("=" * 70)

    # This requires the newsletter_state module
    try:
        from utils.newsletter_state import get_last_processed_date, update_newsletter_state

        gmail = GmailCollector()

        sender = 'newsletter@example.com'

        # Get last processed date
        last_date = get_last_processed_date(sender)

        if last_date:
            print(f"\n📅 Last processed: {last_date.isoformat()}")
            print(f"   Collecting emails since then...")

            emails = gmail.get_emails_since(sender, last_date, max_results=50)
        else:
            print(f"\n📅 First collection for {sender}")
            print(f"   Collecting from last 7 days...")

            emails = gmail.get_emails_from_sender(sender, days=7, max_results=50)

        print(f"   ✅ Found {len(emails)} NEW emails")

        # Update state
        if emails:
            latest = emails[0]
            update_newsletter_state(sender, {
                'last_processed_date': latest['date'],
                'last_message_id': latest['id'],
                'last_subject': latest['subject']
            })
            print(f"\n✅ State updated")

    except ImportError:
        print("\n⚠️  State tracking module not available")
        print("   Requires: src/utils/newsletter_state.py")


# ============================================================================
# EXAMPLE 7: Batch Collection with State Tracking
# ============================================================================

def example_7_batch_with_state():
    """Collect from multiple senders with automatic deduplication"""
    print("\n" + "=" * 70)
    print("EXAMPLE 7: Batch Collection with State Tracking")
    print("=" * 70)

    try:
        gmail = GmailCollector()

        newsletters = [
            'newsletter1@example.com',
            'newsletter2@example.com',
            'newsletter3@example.com',
        ]

        print(f"\n📧 Collecting from {len(newsletters)} newsletters...\n")

        results = gmail.collect_with_state_tracking(
            senders=newsletters,
            max_per_sender=20,
            update_state=True  # Automatically track progress
        )

        # Summary
        total = 0
        for sender, emails in results.items():
            count = len(emails)
            total += count
            status = "✅" if count > 0 else "⏭️"
            print(f"{status} {sender}: {count} NEW emails")

        print(f"\n📊 Total NEW emails: {total}")
        print("✅ State automatically updated for next run")

    except ImportError:
        print("\n⚠️  State tracking module not available")


# ============================================================================
# EXAMPLE 8: Error Handling
# ============================================================================

def example_8_error_handling():
    """Demonstrate error handling"""
    print("\n" + "=" * 70)
    print("EXAMPLE 8: Error Handling")
    print("=" * 70)

    try:
        gmail = GmailCollector()

        emails = gmail.get_emails_from_sender(
            'newsletter@example.com',
            days=7,
            max_results=20
        )

        if not emails:
            print("\n⏭️  No emails found")
            print("   This is normal if:")
            print("   - No emails from this sender")
            print("   - All emails older than requested days")
            print("   - Sender email address incorrect")
        else:
            print(f"\n✅ Successfully collected {len(emails)} emails")

    except ImportError as e:
        print(f"\n❌ Import Error: {e}")
        print("   Install dependencies:")
        print("   pip install google-auth google-auth-oauthlib google-api-python-client")

    except ValueError as e:
        print(f"\n❌ Configuration Error: {e}")
        print("   Ensure GMAIL_API_CREDENTIALS is set in .env")

    except Exception as e:
        print(f"\n❌ Unexpected Error: {e}")
        print("   Check:")
        print("   - Gmail API enabled in Google Cloud Console")
        print("   - Credentials file valid")
        print("   - Token file not corrupted (delete and re-authenticate)")


# ============================================================================
# EXAMPLE 9: Content Analysis
# ============================================================================

def example_9_content_analysis():
    """Analyze email content"""
    print("\n" + "=" * 70)
    print("EXAMPLE 9: Content Analysis")
    print("=" * 70)

    gmail = GmailCollector()

    emails = gmail.get_emails_from_sender(
        'newsletter@example.com',
        days=7,
        max_results=20
    )

    print(f"\n📊 Analyzing {len(emails)} emails...\n")

    # Statistics
    total_links = 0
    avg_body_length = 0
    senders = set()

    for email in emails:
        total_links += email['link_count']
        avg_body_length += len(email['body'])
        senders.add(email['sender'])

    print("📈 Statistics:")
    print(f"   Total emails: {len(emails)}")
    print(f"   Total links: {total_links}")
    print(f"   Avg email length: {avg_body_length / len(emails) if emails else 0:.0f} chars")
    print(f"   Unique senders: {len(senders)}")

    # Find longest email
    longest = max(emails, key=lambda e: len(e['body']), default=None)
    if longest:
        print(f"\n📧 Longest email:")
        print(f"   Subject: {longest['subject']}")
        print(f"   Length: {len(longest['body'])} chars")

    # Find most links
    most_links = max(emails, key=lambda e: e['link_count'], default=None)
    if most_links:
        print(f"\n🔗 Most links:")
        print(f"   Subject: {most_links['subject']}")
        print(f"   Links: {most_links['link_count']}")


# ============================================================================
# EXAMPLE 10: Integration with Data Pipeline
# ============================================================================

def example_10_data_pipeline():
    """Integrate into a data processing pipeline"""
    print("\n" + "=" * 70)
    print("EXAMPLE 10: Integration with Data Pipeline")
    print("=" * 70)

    class EmailPipeline:
        """Example data pipeline for email processing"""

        def __init__(self):
            self.gmail = GmailCollector()
            self.collected = []
            self.processed = []

        def collect(self, sender, days=7):
            """Step 1: Collect emails"""
            print(f"\n📧 Collecting from {sender}...")
            emails = self.gmail.get_emails_from_sender(sender, days=days, max_results=50)
            self.collected.extend(emails)
            print(f"   ✅ Collected {len(emails)} emails")

        def filter_by_links(self):
            """Step 2: Filter emails with links"""
            print(f"\n🔗 Filtering emails with links...")
            with_links = [e for e in self.collected if e['link_count'] > 0]
            print(f"   ✅ {len(with_links)} emails have links")
            self.collected = with_links

        def extract_metadata(self):
            """Step 3: Extract metadata"""
            print(f"\n📊 Extracting metadata...")
            for email in self.collected:
                self.processed.append({
                    'title': email['subject'],
                    'source': 'email',
                    'sender': email['sender'],
                    'date': email['date'],
                    'links': email['links'],
                    'content_preview': email['body_preview']
                })
            print(f"   ✅ Extracted {len(self.processed)} items")

        def save(self, filename='pipeline_output.json'):
            """Step 4: Save results"""
            print(f"\n💾 Saving to {filename}...")
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.processed, f, indent=2, ensure_ascii=False)
            print(f"   ✅ Saved {len(self.processed)} items")

    # Run pipeline
    pipeline = EmailPipeline()
    pipeline.collect('newsletter@example.com', days=7)
    pipeline.filter_by_links()
    pipeline.extract_metadata()
    pipeline.save()


# ============================================================================
# Run Examples
# ============================================================================

if __name__ == '__main__':
    print("\n" + "=" * 70)
    print("GMAIL OAUTH2 EMAIL COLLECTOR - USAGE EXAMPLES")
    print("=" * 70)

    # Uncomment examples to run them

    # example_1_simple_collection()
    # example_2_bulk_collection()
    # example_3_date_filtering()
    # example_4_link_extraction()
    # example_5_save_to_json()
    # example_6_with_state_tracking()
    # example_7_batch_with_state()
    # example_8_error_handling()
    # example_9_content_analysis()
    # example_10_data_pipeline()

    print("\n" + "=" * 70)
    print("✅ Examples ready to run!")
    print("=" * 70)
    print("\nTo run examples:")
    print("1. Uncomment desired example function at bottom of file")
    print("2. Run: python usage_examples.py")
    print("\nStart with: example_1_simple_collection()")
