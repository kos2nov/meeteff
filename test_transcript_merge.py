#!/usr/bin/env python3
"""
Test script for transcript merge functionality
"""

import unittest
from unittest.mock import Mock, patch
import sys
import os

# Add the meef directory to the path so we can import the module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'meef'))

from transcript import get_transcript, merge_segments


class TestTranscriptMerge(unittest.TestCase):
    
    def test_merge_segments(self):
        """Test the merge_segments function with sample data."""
        # Sample segments with consecutive segments from the same speaker
        segments = [
            {
                "start": 10.0,
                "end": 15.0,
                "text": "Hello everyone,",
                "speaker": "John Doe",
                "absolute_start_time": "2025-08-12T10:00:10Z",
                "absolute_end_time": "2025-08-12T10:00:15Z"
            },
            {
                "start": 15.5,
                "end": 20.0,
                "text": "welcome to the meeting.",
                "speaker": "John Doe",
                "absolute_start_time": "2025-08-12T10:00:15.5Z",
                "absolute_end_time": "2025-08-12T10:00:20Z"
            },
            {
                "start": 21.0,
                "end": 25.0,
                "text": "Thank you John.",
                "speaker": "Jane Smith",
                "absolute_start_time": "2025-08-12T10:00:21Z",
                "absolute_end_time": "2025-08-12T10:00:25Z"
            },
            {
                "start": 26.0,
                "end": 30.0,
                "text": "Let's get started.",
                "speaker": "Jane Smith",
                "absolute_start_time": "2025-08-12T10:00:26Z",
                "absolute_end_time": "2025-08-12T10:00:30Z"
            }
        ]
        
        merged = merge_segments(segments)
        
        # Should have 2 merged segments instead of 4
        self.assertEqual(len(merged), 2)
        
        # First merged segment (John Doe)
        self.assertEqual(merged[0]['speaker'], 'John Doe')
        self.assertEqual(merged[0]['text'], 'Hello everyone, welcome to the meeting.')
        self.assertEqual(merged[0]['start'], 10.0)
        self.assertEqual(merged[0]['end'], 20.0)
        
        # Second merged segment (Jane Smith)
        self.assertEqual(merged[1]['speaker'], 'Jane Smith')
        self.assertEqual(merged[1]['text'], 'Thank you John. Let\'s get started.')
        self.assertEqual(merged[1]['start'], 21.0)
        self.assertEqual(merged[1]['end'], 30.0)
    
    def test_merge_segments_empty(self):
        """Test merge_segments with empty input."""
        result = merge_segments([])
        self.assertEqual(result, [])
    
    def test_merge_segments_single(self):
        """Test merge_segments with single segment."""
        segments = [
            {
                "start": 10.0,
                "end": 15.0,
                "text": "Hello",
                "speaker": "John Doe"
            }
        ]
        
        merged = merge_segments(segments)
        self.assertEqual(len(merged), 1)
        self.assertEqual(merged[0]['text'], 'Hello')
    
    @patch('transcript.client')
    def test_get_transcript_with_merge(self, mock_client):
        """Test get_transcript function with merge parameter."""
        # Mock transcript data
        mock_transcript = {
            'id': 'test123',
            'status': 'completed',
            'segments': [
                {
                    "start": 10.0,
                    "end": 15.0,
                    "text": "Hello",
                    "speaker": "John Doe"
                },
                {
                    "start": 15.5,
                    "end": 20.0,
                    "text": "world",
                    "speaker": "John Doe"
                }
            ]
        }
        
        mock_client.get_transcript.return_value = mock_transcript
        
        # Test without merge
        result = get_transcript('test123', merge=False)
        self.assertEqual(len(result['segments']), 2)
        
        # Test with merge
        result = get_transcript('test123', merge=True)
        self.assertEqual(len(result['segments']), 1)
        self.assertEqual(result['segments'][0]['text'], 'Hello world')
    
    @patch('transcript.client')
    def test_get_transcript_no_segments(self, mock_client):
        """Test get_transcript when transcript has no segments."""
        mock_transcript = {
            'id': 'test123',
            'status': 'completed'
        }
        
        mock_client.get_transcript.return_value = mock_transcript
        
        # Should not crash when no segments exist
        result = get_transcript('test123', merge=True)
        self.assertEqual(result['id'], 'test123')
        self.assertNotIn('segments', result)


if __name__ == '__main__':
    unittest.main()
