"""
Newsletter State Tracking - AI Social Media Manager

Zarządza stanem newsletterów żeby uniknąć duplikacji.
Śledzi ostatnio przetworzone emaile dla każdego sendera.

Usage:
    state = load_newsletter_state()
    last_date = get_last_processed_date('newsletter@example.com')
    update_newsletter_state('newsletter@example.com', {
        'last_processed_date': '2025-12-15T10:00:00Z',
        'last_message_id': 'msg_123'
    })
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional


# Path to state file
STATE_FILE = Path(__file__).parent.parent.parent / 'knowledge' / 'sources' / 'newsletter_state.json'


def load_newsletter_state() -> Dict:
    """
    Load newsletter state from JSON file

    Returns:
        Dictionary with sender states
    """
    if not STATE_FILE.exists():
        # Create initial state if doesn't exist
        initial_state = {
            "version": "1.0.0",
            "last_updated": datetime.now().isoformat(),
            "senders": {}
        }
        save_newsletter_state(initial_state)
        return initial_state

    try:
        with open(STATE_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"⚠️ Error loading newsletter state: {e}")
        return {"version": "1.0.0", "last_updated": datetime.now().isoformat(), "senders": {}}


def save_newsletter_state(state: Dict) -> None:
    """
    Save newsletter state to JSON file

    Args:
        state: Complete state dictionary
    """
    try:
        # Update last_updated timestamp
        state['last_updated'] = datetime.now().isoformat()

        with open(STATE_FILE, 'w', encoding='utf-8') as f:
            json.dump(state, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"❌ Error saving newsletter state: {e}")


def get_sender_state(sender_email: str) -> Optional[Dict]:
    """
    Get state for specific sender

    Args:
        sender_email: Email address of sender

    Returns:
        Sender state dict or None if not found
    """
    state = load_newsletter_state()
    return state.get('senders', {}).get(sender_email)


def get_last_processed_date(sender_email: str) -> Optional[datetime]:
    """
    Get last processed date for sender

    Args:
        sender_email: Email address of sender

    Returns:
        datetime object or None if sender never processed
    """
    sender_state = get_sender_state(sender_email)

    if not sender_state or 'last_processed_date' not in sender_state:
        return None

    try:
        return datetime.fromisoformat(sender_state['last_processed_date'])
    except:
        return None


def update_newsletter_state(sender_email: str, email_data: Dict) -> None:
    """
    Update state after processing emails from sender

    Args:
        sender_email: Email address of sender
        email_data: Data from latest processed email:
            - last_processed_date: ISO datetime string
            - last_message_id: Gmail message ID
            - last_subject: Email subject (optional)
    """
    state = load_newsletter_state()

    # Get or create sender state
    if 'senders' not in state:
        state['senders'] = {}

    if sender_email not in state['senders']:
        state['senders'][sender_email] = {
            'first_processed': datetime.now().isoformat(),
            'total_processed': 0,
            'last_subjects': []
        }

    sender_state = state['senders'][sender_email]

    # Update with new data
    sender_state['last_processed_date'] = email_data.get('last_processed_date')
    sender_state['last_message_id'] = email_data.get('last_message_id')
    sender_state['total_processed'] = sender_state.get('total_processed', 0) + 1

    # Track last subjects (keep last 5)
    if 'last_subject' in email_data:
        if 'last_subjects' not in sender_state:
            sender_state['last_subjects'] = []

        sender_state['last_subjects'].insert(0, email_data['last_subject'])
        sender_state['last_subjects'] = sender_state['last_subjects'][:5]

    # Save updated state
    save_newsletter_state(state)

    print(f"✅ Updated state for {sender_email}")
    print(f"   Last processed: {email_data.get('last_processed_date')}")
    print(f"   Total processed: {sender_state['total_processed']}")


def should_process_email(sender_email: str, email_date: datetime) -> bool:
    """
    Check if email should be processed (is it newer than last processed?)

    Args:
        sender_email: Email address of sender
        email_date: Date of the email to check

    Returns:
        True if email should be processed, False if already processed
    """
    last_date = get_last_processed_date(sender_email)

    # If never processed this sender, process all emails
    if last_date is None:
        return True

    # Only process if email is newer than last processed
    return email_date > last_date


def get_new_emails_count(sender_email: str, all_emails: list) -> int:
    """
    Count how many emails are new (not yet processed)

    Args:
        sender_email: Email address of sender
        all_emails: List of email dicts with 'date' field (ISO format)

    Returns:
        Number of new emails
    """
    last_date = get_last_processed_date(sender_email)

    if last_date is None:
        return len(all_emails)

    new_count = 0
    for email in all_emails:
        try:
            email_date = datetime.fromisoformat(email.get('date', ''))
            if email_date > last_date:
                new_count += 1
        except:
            continue

    return new_count


def print_state_summary():
    """Print summary of current newsletter state"""
    state = load_newsletter_state()
    senders = state.get('senders', {})

    print("\n" + "=" * 70)
    print("NEWSLETTER STATE SUMMARY")
    print("=" * 70)

    if not senders:
        print("\n⏭️  No newsletters processed yet")
        return

    print(f"\n📊 Tracking {len(senders)} senders:")

    for sender_email, sender_state in senders.items():
        print(f"\n📧 {sender_email}")
        print(f"   Last processed: {sender_state.get('last_processed_date', 'N/A')}")
        print(f"   Total processed: {sender_state.get('total_processed', 0)}")

        if 'last_subjects' in sender_state and sender_state['last_subjects']:
            print(f"   Recent subjects:")
            for subject in sender_state['last_subjects'][:3]:
                print(f"      • {subject}")

    print("\n" + "=" * 70)


# Example usage and testing
if __name__ == '__main__':
    print("Testing Newsletter State Tracking...")

    # Test 1: Load state
    print("\n1️⃣ Loading state...")
    state = load_newsletter_state()
    print(f"   Version: {state.get('version')}")
    print(f"   Senders tracked: {len(state.get('senders', {}))}")

    # Test 2: Update state
    print("\n2️⃣ Updating state for test sender...")
    update_newsletter_state('test@example.com', {
        'last_processed_date': datetime.now().isoformat(),
        'last_message_id': 'msg_test_123',
        'last_subject': 'Test Newsletter #1'
    })

    # Test 3: Get last date
    print("\n3️⃣ Getting last processed date...")
    last_date = get_last_processed_date('test@example.com')
    if last_date:
        print(f"   Last processed: {last_date.isoformat()}")

    # Test 4: Check if should process
    print("\n4️⃣ Testing should_process_email...")

    # Old email (should not process)
    old_date = datetime(2025, 12, 1)
    should_process = should_process_email('test@example.com', old_date)
    print(f"   Old email (2025-12-01): {'Process' if should_process else 'Skip'}")

    # New email (should process)
    new_date = datetime.now()
    should_process = should_process_email('test@example.com', new_date)
    print(f"   New email (now): {'Process' if should_process else 'Skip'}")

    # Test 5: Print summary
    print_state_summary()

    print("\n✅ Newsletter state tracking tests complete!")
