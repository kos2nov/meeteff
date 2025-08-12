#!/usr/bin/env python3
"""
Google Meet Review CLI - Combines meeting information and transcript data
"""

import os
import click
import json
from datetime import datetime, UTC
from typing import Dict, Any, Optional
from dotenv import load_dotenv
from vexa_client import VexaClient

from meeting_info import MeetingAPI
from transcript import get_transcript

# Load environment variables
load_dotenv()

# Constants
API_KEY = os.getenv("VEXA_API_KEY")

class ReviewAPI:
    def __init__(self, credentials_file: str = 'credentials.json'):
        """
        Initialize the Review API with both meeting and transcript capabilities.
        
        Args:
            credentials_file: Path to the OAuth 2.0 credentials JSON file.
        """
        self.meeting_api = MeetingAPI(credentials_file)
        self.transcript_client = VexaClient(api_key=API_KEY) if API_KEY else None
    
    def get_review(self, conf_id: str, date: Optional[datetime] = None, merge_transcript: bool = True) -> Dict[str, Any]:
        """
        Get a comprehensive review including both meeting details and transcript.
        
        Args:
            conf_id: The Google Meet conference ID.
            date: Optional date to search around (defaults to current time).
            merge_transcript: Whether to merge consecutive segments from the same speaker.

        Returns:
            Dict containing review object with meeting and transcript attributes.
        """
        review = {
            "conference_id": conf_id,
            "meeting": None,
            "transcript": None,
            "status": "success",
            "errors": []
        }
        
        # Get meeting details
        try:
            meeting_details = self.meeting_api.find_meeting(conf_id, date)
            if meeting_details:
                review["meeting"] = meeting_details
            else:
                review["errors"].append(f"No meeting found with conference ID: {conf_id}")
        except Exception as e:
            review["errors"].append(f"Error fetching meeting details: {str(e)}")
        
        # Get transcript if available
        if self.transcript_client:
            try:
                transcript_data = get_transcript(conf_id, merge=merge_transcript)
                if transcript_data:
                    review["transcript"] = transcript_data
                else:
                    review["errors"].append(f"No transcript found for conference ID: {conf_id}")
            except Exception as e:
                review["errors"].append(f"Error fetching transcript: {str(e)}")
        else:
            review["errors"].append("VEXA_API_KEY not configured - transcript unavailable")
        
        # Set overall status
        if review["errors"]:
            review["status"] = "partial" if (review["meeting"] or review["transcript"]) else "error"
        
        return review

@click.group()
def cli():
    """Google Meet Review CLI - Combines meeting information and transcript data."""
    pass

@cli.command()
@click.argument('conf_id')
@click.option('--date', '-d', default=None,
              help='Date to search for meeting (YYYY-MM-DD format, defaults to today)')
@click.option('--credentials', '-c', default='credentials.json',
              help='Path to Google OAuth 2.0 credentials JSON file')
@click.option('--pretty', '-p', is_flag=True,
              help='Pretty print the JSON output')
@click.option('--merge', '-m', is_flag=True, default=True,
              help='Merge consecutive transcript segments from the same speaker (default: True)')
def review(conf_id: str, date: str, credentials: str, pretty: bool, merge: bool):
    """
    Get a comprehensive review of a Google Meet session including meeting details and transcript.
    
    Args:
        conf_id: The Google Meet conference ID (e.g., 'abc-defg-hij')
        date: Optional date to search around (YYYY-MM-DD format)
        credentials: Path to Google OAuth 2.0 credentials JSON file
        pretty: Whether to pretty print the JSON output
        merge: Whether to merge consecutive transcript segments from the same speaker
    
    Example:
        python meef/review.py review abc-defg-hij
        python meef/review.py review abc-defg-hij --date 2025-08-12
        python meef/review.py review abc-defg-hij --pretty
    """
    try:
        # Validate credentials file
        if not os.path.exists(credentials):
            raise click.ClickException(
                f"Credentials file not found: {credentials}\n"
                "Please download your OAuth 2.0 credentials from Google Cloud Console:\n"
                "1. Go to https://console.cloud.google.com/apis/credentials\n"
                "2. Create credentials > OAuth client ID > Desktop app\n"
                f"3. Download the JSON and save as '{credentials}'"
            )
        
        # Parse date if provided
        search_date = None
        if date:
            try:
                search_date = datetime.fromisoformat(date).replace(tzinfo=UTC)
            except ValueError:
                raise click.ClickException(f"Invalid date format: {date}. Use YYYY-MM-DD format.")
        
        click.echo(f"Generating review for conference ID: {conf_id}", err=True)
        if search_date:
            click.echo(f"Searching around date: {search_date.strftime('%Y-%m-%d')}", err=True)
        
        # Initialize the review API
        review_api = ReviewAPI(credentials)
        
        # Get the comprehensive review
        review_data = review_api.get_review(conf_id, search_date, merge_transcript=merge)
        
        # Output the results
        if pretty:
            click.echo(json.dumps(review_data, indent=2))
        else:
            click.echo(json.dumps(review_data))
        
        # Exit with appropriate code based on status
        if review_data["status"] == "error":
            return 1
        elif review_data["status"] == "partial":
            click.echo("Warning: Some data could not be retrieved (see errors)", err=True)
            return 0
        else:
            return 0
            
    except Exception as e:
        click.echo(f"Error: {str(e)}", err=True)
        return 1

@cli.command()
@click.argument('conf_id')
@click.option('--date', '-d', default=None,
              help='Date to search for meeting (YYYY-MM-DD format, defaults to today)')
@click.option('--credentials', '-c', default='credentials.json',
              help='Path to Google OAuth 2.0 credentials JSON file')
def meeting_only(conf_id: str, date: str, credentials: str):
    """
    Get only meeting details for a conference ID (no transcript).
    
    Args:
        conf_id: The Google Meet conference ID (e.g., 'abc-defg-hij')
        date: Optional date to search around (YYYY-MM-DD format)
        credentials: Path to Google OAuth 2.0 credentials JSON file
    """
    try:
        # Parse date if provided
        search_date = None
        if date:
            try:
                search_date = datetime.fromisoformat(date).replace(tzinfo=UTC)
            except ValueError:
                raise click.ClickException(f"Invalid date format: {date}. Use YYYY-MM-DD format.")
        
        # Initialize the meeting API
        meeting_api = MeetingAPI(credentials)
        
        # Get meeting details
        meeting_details = meeting_api.find_meeting(conf_id, search_date)
        
        if not meeting_details:
            raise click.ClickException(f"No meeting found with conference ID: {conf_id}")
        
        click.echo(json.dumps(meeting_details, indent=2))
        
    except Exception as e:
        click.echo(f"Error: {str(e)}", err=True)
        return 1
    
    return 0

@cli.command()
@click.argument('conf_id')
@click.option('--merge', '-m', is_flag=True, default=True,
              help='Merge consecutive segments from the same speaker (default: True)')
def transcript_only(conf_id: str, merge: bool):
    """
    Get only transcript data for a conference ID (no meeting details).

    Args:
        conf_id: The Google Meet conference ID (e.g., 'abc-defg-hij')
        merge: Whether to merge consecutive segments from the same speaker
    """
    try:
        if not API_KEY:
            raise click.ClickException(
                "VEXA_API_KEY environment variable not set.\n"
                "Please set your Vexa API key in the environment or .env file."
            )
        
        # Get transcript using the updated function
        transcript_data = get_transcript(conf_id, merge=merge)
        
        if not transcript_data:
            raise click.ClickException(f"No transcript found for conference ID: {conf_id}")
        
        click.echo(json.dumps(transcript_data, indent=2))
        
    except Exception as e:
        click.echo(f"Error: {str(e)}", err=True)
        return 1
    
    return 0

if __name__ == "__main__":
    cli()
