# OneDrive Leech Bot

A powerful video leeching bot that downloads videos from various sources (YouTube, Vimeo, and many more) and automatically uploads them to your OneDrive account.

## Features

- 🎥 **Multi-source Support**: Download videos from YouTube, Vimeo, Dailymotion, and 1000+ other sites
- ☁️ **OneDrive Integration**: Automatic upload to your OneDrive account
- 📊 **Progress Tracking**: Real-time download and upload progress
- 🔄 **Large File Support**: Handles videos of any size with chunked uploads
- 🧹 **Auto-cleanup**: Optional deletion of local files after upload
- 🔐 **Secure Authentication**: OAuth2 authentication with Microsoft
- 📝 **Video Info**: Preview video information before downloading

## Prerequisites

- Python 3.7 or higher
- A Microsoft Azure account (free tier works)
- OneDrive account

## Installation

1. Clone this repository:
```bash
git clone https://github.com/RecklessEvadingDriver/Onedrive.git
cd Onedrive
```

2. Install required dependencies:
```bash
pip install -r requirements.txt
```

3. Set up OneDrive API credentials:
   - Go to [Azure Portal](https://portal.azure.com/)
   - Navigate to "Azure Active Directory" → "App registrations" → "New registration"
   - Name your app (e.g., "OneDrive Leech Bot")
   - Set redirect URI to `http://localhost:8080` (type: Public client/native)
   - Click "Register"
   - Note down the **Application (client) ID**
   - Go to "API permissions" → "Add a permission" → "Microsoft Graph" → "Delegated permissions"
   - Add `Files.ReadWrite.All` permission
   - Click "Grant admin consent"

4. Create configuration file:
```bash
cp config.example.json config.json
```

5. Edit `config.json` with your credentials:
```json
{
    "client_id": "YOUR_CLIENT_ID_HERE",
    "client_secret": "",
    "tenant_id": "common",
    "redirect_uri": "http://localhost:8080",
    "download_path": "./downloads",
    "max_concurrent_downloads": 3,
    "chunk_size": 10485760
}
```

**Note**: For public client applications, you typically don't need a client_secret. Just leave it empty.

## Usage

### Authenticate with OneDrive

First, authenticate with your OneDrive account:
```bash
python bot.py auth
```

Follow the instructions to complete the device code flow authentication.

### Download and Upload a Video

```bash
python bot.py leech "https://www.youtube.com/watch?v=VIDEO_ID"
```

The bot will:
1. Download the video in the best available quality
2. Upload it to your OneDrive (in `/LeechedVideos/` folder)
3. Delete the local file (unless you specify `--keep-local`)

### Get Video Information

Preview video information without downloading:
```bash
python bot.py info "https://www.youtube.com/watch?v=VIDEO_ID"
```

### Keep Local File After Upload

```bash
python bot.py leech "VIDEO_URL" --keep-local
```

### Use Custom Config File

```bash
python bot.py --config my_config.json leech "VIDEO_URL"
```

## Examples

```bash
# Download and upload a YouTube video
python bot.py leech "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

# Download from Vimeo
python bot.py leech "https://vimeo.com/123456789"

# Check video info before downloading
python bot.py info "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

# Keep local copy after upload
python bot.py leech "https://www.youtube.com/watch?v=dQw4w9WgXcQ" --keep-local
```

## Supported Sites

Thanks to [yt-dlp](https://github.com/yt-dlp/yt-dlp), this bot supports 1000+ websites including:
- YouTube
- Vimeo
- Dailymotion
- Facebook
- Instagram
- Twitter/X
- TikTok
- Reddit
- And many more!

See the [full list of supported sites](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md).

## Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `client_id` | Your Azure App client ID | Required |
| `client_secret` | Your Azure App client secret | Optional |
| `tenant_id` | Azure AD tenant ID | `common` |
| `redirect_uri` | OAuth redirect URI | `http://localhost:8080` |
| `download_path` | Local download directory | `./downloads` |
| `max_concurrent_downloads` | Max parallel downloads | `3` |
| `chunk_size` | Upload chunk size (bytes) | `10485760` (10MB) |

## Troubleshooting

### Authentication Issues

If you get authentication errors:
1. Make sure you've granted `Files.ReadWrite.All` permission in Azure Portal
2. Try deleting `token.json` and re-authenticating
3. Verify your client_id is correct

### Download Failures

If downloads fail:
1. Check if the video is available in your region
2. Update yt-dlp: `pip install --upgrade yt-dlp`
3. Try a different video URL to test

### Upload Failures

If uploads fail:
1. Check your internet connection
2. Verify you have enough OneDrive storage space
3. Re-authenticate: `python bot.py auth`

## Security Notes

- Never commit `config.json` or `token.json` to git (they're in `.gitignore`)
- Keep your Azure credentials secure
- The bot uses OAuth2 for secure authentication
- Tokens are stored locally and never shared

## License

MIT License - feel free to use and modify as needed!

## Contributing

Contributions are welcome! Feel free to open issues or submit pull requests.

## Disclaimer

This bot is for personal use only. Respect copyright laws and terms of service of the websites you're downloading from. Only download content you have the right to download.