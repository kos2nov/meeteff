#!/usr/bin/env python3
"""
Google Meet Transcript CLI using Vexa API
"""

import os
import click
import json
from dotenv import load_dotenv
from vexa_client import VexaClient


# Load environment variables
load_dotenv()

# Constants
BASE_URL = "https://gateway.dev.vexa.ai"
API_KEY = os.getenv("VEXA_API_KEY")

client = VexaClient(
    api_key=API_KEY,
)


def start_bot(meeting_id: str, language: str, bot_name: str) -> dict:
    """Start a transcription bot for a Google Meet session.

    Args:
        meeting_id (str): The unique identifier for the Google Meet session
        language (str): Language code for transcription (e.g., 'en' for English)
        bot_name (str): Display name for the transcription bot

    Returns:
        dict: Meeting information including bot details
    """
    meeting = client.request_bot(
        platform="google_meet",
        native_meeting_id=meeting_id,
        bot_name=bot_name,
        language=language  # Optional - auto-detected if not provided
    )
    return meeting


def get_transcript(meeting_id: str, merge: bool = False) -> dict:
    """Retrieve the transcript for a specific Google Meet session.

    Args:
        meeting_id (str): The unique identifier for the Google Meet session
        merge (bool): Whether to merge consecutive segments from the same speaker

    Returns:
        dict: Transcript data including text, timestamps, and speaker information
    """
    transcript = client.get_transcript("google_meet", meeting_id)

    if merge and transcript and 'segments' in transcript:
        transcript['segments'] = merge_segments(transcript['segments'])

    return transcript


def stop_bot(meeting_id: str) -> None:
    """Stop the transcription bot for a specific Google Meet session.

    Args:
        meeting_id (str): The unique identifier for the Google Meet session

    Note:
        Prints an error message if the operation fails
    """
    try:
        client.stop_bot("google_meet", meeting_id)
    except Exception as e:
        print(f"Error: {e}")


@click.group()
def cli():
    """Google Meet Transcript CLI using Vexa API."""
    pass

@cli.command()
@click.argument('meeting_id')
@click.option('--language', '-l', default='en', help='Language code (default: en)')
@click.option('--bot-name', '-n', default='VexaTranscriptBot', help='Bot display name')
def start(meeting_id: str, language: str, bot_name: str) -> None:
    """Start a transcription bot for a Google Meet session.

    Args:
        meeting_id (str): The Google Meet meeting ID or link
        language (str, optional): Language code for transcription. Defaults to 'en'.
        bot_name (str, optional): Display name for the bot. Defaults to 'VexaTranscriptBot'.
    """
    try:
        meeting = start_bot(meeting_id, language, bot_name)
        print(json.dumps(meeting, indent=2))
    except Exception as e:
        print(f"Error: {e}")


def merge_segments(segments):
    """Merge consecutive segments from the same speaker.
    
    Args:
        segments: List of transcript segments

    Returns:
        List of merged segments
    """
    if not segments:
        return []
        
    merged = []
    current = segments[0].copy()
    
    for segment in segments[1:]:
        if segment.get('speaker') == current.get('speaker'):
            # Merge with current segment
            current['end'] = segment['end']
            current['text'] = current['text'].rstrip() + ' ' + segment['text'].lstrip()
            if 'absolute_end_time' in segment:
                current['absolute_end_time'] = segment['absolute_end_time']
        else:
            # Start a new segment
            merged.append(current)
            current = segment.copy()
    
    # Add the last segment
    merged.append(current)
    return merged


@cli.command()
@click.argument('meeting_id')
@click.option('--merge', '-m', is_flag=True, help='Merge segments from the same speaker')
def get(meeting_id: str, merge: bool) -> None:
    """Retrieve and display the transcript for a Google Meet session.

    Args:
        meeting_id (str): The Google Meet meeting ID or link
        merge (bool): Whether to merge segments from the same speaker
    """
    try:
        transcript = get_transcript(meeting_id, merge=merge)

        print("============================")
        print(transcript['id'], transcript['status'])
        print(json.dumps(transcript, indent=2))
    except Exception as e:
        print(f"Error: {e}")


@cli.command()
@click.argument('meeting_id')
def stop(meeting_id: str) -> None:
    """Stop an active transcription bot for a Google Meet session.

    Args:
        meeting_id (str): The Google Meet meeting ID or link
    """
    try:
        stop_bot(meeting_id)
        print(f"Successfully stopped transcription for meeting: {meeting_id}")
    except Exception as e:
        print(f"Error stopping bot: {e}")


@cli.command()
def status() -> None:
    """Retrieve and display the status of the transcription bot."""
    try:
        res = client.get_running_bots_status()
        print("Running bots:")
        print(json.dumps(res, indent=4))
    except Exception as e:
        print(f"Error: {e}")


@cli.command()
def list() -> None:
    """Retrieve and display the list of all meeting transcriptions."""
    try:
        meetings = client.get_meetings()
        print("Meetings:")
        print(json.dumps(meetings, indent=4))
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    cli()
