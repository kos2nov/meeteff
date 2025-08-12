# Meeting Efficiency API and CLI

A command-line tool to start and retrieve Google Meet transcripts using the Vexa API.

## Features

- Start a transcription bot for a Google Meet
- Retrieve transcripts in real-time or after the meeting
- Support for multiple languages
- Clean, colorized output with rich formatting

## Prerequisites

- Python 3.7 or higher
- Vexa API key (get it from [Vexa](https://vexa.ai/))

## Installation

1. Create a `.env` file and add your Vexa API key:
   ```bash
   cp .env.example .env
   # Edit .env and add your Vexa API key
   ```

## Usage

### Start a Transcription

To start transcribing a Google Meet:

```bash
python transcript.py start MEETING_ID [OPTIONS]
```

Options:
- `-l, --language TEXT`: Language code (default: en)
- `-n, --bot-name TEXT`: Name of the bot in the meeting (default: TranscriptBot)

Example:
```bash
python transcript.py start abc-defg-hij -l en -n "MyBot"
```

### Get Transcript

To retrieve the transcript for a meeting:

```bash
python transcript.py get MEETING_ID
```

Example:
```bash
python transcript.py get abc-defg-hij
```

## How It Works

1. The tool uses the Vexa API to join your Google Meet as a bot
2. The bot transcribes the meeting in real-time
3. You can retrieve the transcript at any time during or after the meeting

## Notes

- The bot typically takes about 10 seconds to join the meeting after starting
- Only one bot can be active per meeting
- Make sure to allow the bot to join your Google Meet when prompted

## License

This project is open source and available under the [MIT License](LICENSE).
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Google Cloud Setup

1. Go to the [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the following APIs:
   - Google Calendar API
   - Google Meet API
4. Go to "APIs & Services" > "Credentials"
5. Click "Create Credentials" > "OAuth client ID"
6. Select "Desktop app" as the application type
7. Click "Create"
8. Download the JSON credentials file and save it as `credentials.json` in the project directory

## Usage

### Basic Usage

```bash
python meeting_info.py MEETING_OR_EVENT_ID
```

### Options

- `-c, --credentials PATH`: Path to the OAuth 2.0 credentials JSON file (default: `credentials.json`)
- `-o, --output FORMAT`: Output format: `json` or `pretty` (default: `pretty`)

### Examples

1. Get meeting details with pretty output:
   ```bash
   python meeting_info.py abc123xyz
   ```

2. Get meeting details in JSON format:
   ```bash
   python meeting_info.py abc123xyz --output json
   ```

3. Use a custom credentials file:
   ```bash
   python meeting_info.py abc123xyz --credentials /path/to/credentials.json
   ```

### Output Examples

#### Pretty Output
```
=== Meeting Details ===
Title: Team Standup
Description: Daily team sync
Time: 2025-08-07T10:00:00-07:00 to 2025-08-07T10:30:00-07:00
Meet Link: https://meet.google.com/abc-123-xyz
Meeting Code: abc-123-xyz
Organizer: user@example.com

Participants:
  1. participant1@example.com
  2. participant2@example.com
```

#### JSON Output
```json
{
  "meeting_id": "abc123xyz",
  "title": "Team Standup",
  "description": "Daily team sync",
  "start_time": "2025-08-07T10:00:00-07:00",
  "end_time": "2025-08-07T10:30:00-07:00",
  "meet_link": "https://meet.google.com/abc-123-xyz",
  "meeting_code": "abc-123-xyz",
  "organizer": "user@example.com",
  "attendees": [
    "participant1@example.com",
    "participant2@example.com"
  ]
}
```

## How It Works

The tool uses the Google Calendar API to fetch meeting details. It can look up meetings by:
- Google Calendar Event ID
- Google Meet conference ID (from the meeting URL)

## Troubleshooting

- **Authentication Errors**: Make sure you've downloaded the correct credentials file and have the necessary permissions.
- **Meeting Not Found**: Verify the meeting ID and that the meeting exists in your Google Calendar.
- **API Errors**: Check that the required APIs are enabled in the Google Cloud Console.

## Security Notes

- The OAuth token is stored in `token.pickle` in the current directory.
- Never commit `credentials.json` or `token.pickle` to version control.
- Add these files to your `.gitignore` file.

## License

MIT
