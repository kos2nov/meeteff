#!/usr/bin/env python3
"""
Test script for meeting_info.py find_meeting functionality
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, UTC
import sys
import os

# Add the meef directory to the path so we can import the module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'meef'))

from meeting_info import MeetingAPI


class TestFindMeeting(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures."""
        # Mock the authentication and service creation
        with patch('meeting_info.os.path.exists'), \
             patch('meeting_info.pickle.load'), \
             patch('meeting_info.build') as mock_build:
            
            # Create a mock service
            self.mock_service = Mock()
            mock_build.return_value = self.mock_service
            
            # Create the API instance
            self.api = MeetingAPI('test_credentials.json')
            self.api.service = self.mock_service
    
    def test_find_meeting_by_meeting_code(self):
        """Test finding a meeting by exact meeting code match."""
        # Mock event data
        mock_event = {
            'id': 'event123',
            'summary': 'Test Meeting',
            'description': 'Test description',
            'start': {'dateTime': '2025-08-12T10:00:00Z'},
            'end': {'dateTime': '2025-08-12T11:00:00Z'},
            'conferenceData': {
                'entryPoints': [
                    {
                        'entryPointType': 'video',
                        'uri': 'https://meet.google.com/abc-defg-hij',
                        'meetingCode': 'abc-defg-hij'
                    }
                ]
            },
            'attendees': [
                {'email': 'user1@example.com', 'self': False},
                {'email': 'user2@example.com', 'self': False}
            ],
            'organizer': {'email': 'organizer@example.com'}
        }
        
        # Mock the API response
        mock_events_result = {
            'items': [mock_event]
        }
        
        self.mock_service.events.return_value.list.return_value.execute.return_value = mock_events_result
        
        # Test the find_meeting method
        result = self.api.find_meeting('abc-defg-hij')
        
        # Verify the result
        self.assertIsNotNone(result)
        self.assertEqual(result['event_id'], 'event123')
        self.assertEqual(result['title'], 'Test Meeting')
        self.assertEqual(result['meeting_code'], 'abc-defg-hij')
        self.assertEqual(result['meet_link'], 'https://meet.google.com/abc-defg-hij')
        self.assertEqual(len(result['attendees']), 2)
    
    def test_find_meeting_by_uri_match(self):
        """Test finding a meeting by conference ID in URI."""
        # Mock event data
        mock_event = {
            'id': 'event456',
            'summary': 'Another Meeting',
            'description': 'Another test description',
            'start': {'dateTime': '2025-08-12T14:00:00Z'},
            'end': {'dateTime': '2025-08-12T15:00:00Z'},
            'conferenceData': {
                'entryPoints': [
                    {
                        'entryPointType': 'video',
                        'uri': 'https://meet.google.com/xyz-uvw-rst',
                        'meetingCode': 'different-code'
                    }
                ]
            },
            'attendees': [],
            'organizer': {'email': 'organizer@example.com'}
        }
        
        # Mock the API response
        mock_events_result = {
            'items': [mock_event]
        }
        
        self.mock_service.events.return_value.list.return_value.execute.return_value = mock_events_result
        
        # Test the find_meeting method with conference ID that appears in URI
        result = self.api.find_meeting('xyz-uvw-rst')
        
        # Verify the result
        self.assertIsNotNone(result)
        self.assertEqual(result['event_id'], 'event456')
        self.assertEqual(result['title'], 'Another Meeting')
    
    def test_find_meeting_not_found(self):
        """Test when no meeting is found."""
        # Mock empty API response
        mock_events_result = {
            'items': []
        }
        
        self.mock_service.events.return_value.list.return_value.execute.return_value = mock_events_result
        
        # Test the find_meeting method
        result = self.api.find_meeting('nonexistent-meeting')
        
        # Verify no result is returned
        self.assertIsNone(result)
    
    def test_find_meeting_with_specific_date(self):
        """Test finding a meeting with a specific date."""
        # Mock event data
        mock_event = {
            'id': 'event789',
            'summary': 'Scheduled Meeting',
            'description': 'Meeting on specific date',
            'start': {'dateTime': '2025-08-15T09:00:00Z'},
            'end': {'dateTime': '2025-08-15T10:00:00Z'},
            'conferenceData': {
                'entryPoints': [
                    {
                        'entryPointType': 'video',
                        'uri': 'https://meet.google.com/scheduled-meet',
                        'meetingCode': 'scheduled-meet'
                    }
                ]
            },
            'attendees': [],
            'organizer': {'email': 'organizer@example.com'}
        }
        
        # Mock the API response
        mock_events_result = {
            'items': [mock_event]
        }
        
        self.mock_service.events.return_value.list.return_value.execute.return_value = mock_events_result
        
        # Test with specific date
        test_date = datetime(2025, 8, 15, tzinfo=UTC)
        result = self.api.find_meeting('scheduled-meet', test_date)
        
        # Verify the result
        self.assertIsNotNone(result)
        self.assertEqual(result['event_id'], 'event789')
        
        # Verify that the API was called with the correct date range
        call_args = self.mock_service.events.return_value.list.call_args
        self.assertIn('timeMin', call_args[1])
        self.assertIn('timeMax', call_args[1])
        self.assertEqual(call_args[1]['timeMin'], '2025-08-15T00:00:00Z')
        self.assertEqual(call_args[1]['timeMax'], '2025-08-15T23:59:59Z')


if __name__ == '__main__':
    unittest.main()
