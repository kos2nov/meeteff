#!/usr/bin/env python3
"""
Example usage of the find_meeting functionality
"""

from datetime import datetime, UTC
from meef.meeting_info import MeetingAPI

def example_usage():
    """
    Demonstrate how to use the find_meeting functionality.
    
    Note: This requires valid Google OAuth credentials and authentication.
    """
    
    print("=== Google Meet Conference ID Lookup Example ===\n")
    
    try:
        # Initialize the API (requires credentials.json)
        print("1. Initializing Google Meet API...")
        api = MeetingAPI('credentials.json')
        print("   ✓ Authentication successful\n")
        
        # Example 1: Find meeting by conference ID (current date)
        print("2. Finding meeting by conference ID (today)...")
        conf_id = "abc-defg-hij"  # Replace with actual conference ID
        meeting_details = api.find_meeting(conf_id)
        
        if meeting_details:
            print(f"   ✓ Found meeting: {meeting_details['title']}")
            print(f"   ✓ Meeting code: {meeting_details['meeting_code']}")
            print(f"   ✓ Start time: {meeting_details['start_time']}")
            print(f"   ✓ Participants: {len(meeting_details['participants'])}")
        else:
            print(f"   ✗ No meeting found with conference ID: {conf_id}")
        
        print()
        
        # Example 2: Find meeting by conference ID with specific date
        print("3. Finding meeting by conference ID (specific date)...")
        specific_date = datetime(2025, 8, 12, tzinfo=UTC)
        meeting_details = api.find_meeting(conf_id, specific_date)
        
        if meeting_details:
            print(f"   ✓ Found meeting on {specific_date.date()}: {meeting_details['title']}")
        else:
            print(f"   ✗ No meeting found with conference ID: {conf_id} on {specific_date.date()}")
        
        print()
        
        # Example 3: Using the get_conference method (wrapper)
        print("4. Using get_conference method...")
        meeting_details = api.get_conference(conf_id)
        
        if meeting_details:
            print(f"   ✓ Meeting found via get_conference: {meeting_details['title']}")
        else:
            print(f"   ✗ No meeting found via get_conference")
            
    except Exception as e:
        print(f"Error: {e}")
        print("\nNote: This example requires:")
        print("1. Valid Google OAuth credentials in 'credentials.json'")
        print("2. Proper authentication with Google Calendar API")
        print("3. A real conference ID from your Google Calendar")

def cli_examples():
    """Show CLI usage examples."""
    print("\n=== CLI Usage Examples ===\n")
    
    print("1. Find meeting by conference ID (today):")
    print("   python meef/meeting_info.py conf-info abc-defg-hij")
    print()
    
    print("2. Find meeting by conference ID (specific date):")
    print("   python meef/meeting_info.py conf-info abc-defg-hij --date 2025-08-12")
    print()
    
    print("3. Find meeting by event/meeting ID:")
    print("   python meef/meeting_info.py get-meeting-info event123xyz")
    print()
    
    print("4. Use custom credentials file:")
    print("   python meef/meeting_info.py conf-info abc-defg-hij --credentials /path/to/creds.json")
    print()

if __name__ == "__main__":
    # Show CLI examples (these don't require authentication)
    cli_examples()
    
    # Uncomment the line below to run the actual API examples
    # (requires valid credentials and authentication)
    # example_usage()
