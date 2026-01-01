#!/usr/bin/env python3
"""
OneDrive Leech Bot
Downloads videos from various sources and uploads them to OneDrive
"""
import os
import sys
import json
import argparse
from typing import Optional

from video_leecher import VideoLeecher
from onedrive_handler import OneDriveUploader


class LeechBot:
    """Main bot controller for leeching and uploading videos"""
    
    REQUIRED_CONFIG_FIELDS = ['client_id']
    
    def __init__(self, config_path: str = 'config.json'):
        """Initialize the leech bot with configuration"""
        self.config = self._load_config(config_path)
        
        # Initialize components
        self.leecher = VideoLeecher(
            download_path=self.config.get('download_path', './downloads'),
            format_string=self.config.get('format_string')
        )
        
        self.uploader = OneDriveUploader(
            client_id=self.config.get('client_id'),
            client_secret=self.config.get('client_secret'),
            tenant_id=self.config.get('tenant_id', 'common'),
            chunk_size=self.config.get('chunk_size', 10485760)
        )
    
    def _load_config(self, config_path: str) -> dict:
        """Load configuration from JSON file"""
        if not os.path.exists(config_path):
            print(f"✗ Configuration file not found: {config_path}")
            print("\nPlease create a config.json file. You can use config.example.json as a template.")
            print("\nTo get OneDrive credentials:")
            print("1. Go to https://portal.azure.com/")
            print("2. Register a new application in Azure AD")
            print("3. Add 'Files.ReadWrite.All' permission")
            print("4. Copy the Client ID and create a Client Secret")
            sys.exit(1)
        
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
            
            missing_fields = [field for field in self.REQUIRED_CONFIG_FIELDS if not config.get(field)]
            
            if missing_fields:
                print(f"✗ Missing required configuration fields: {', '.join(missing_fields)}")
                sys.exit(1)
            
            return config
        except json.JSONDecodeError as e:
            print(f"✗ Invalid JSON in configuration file: {e}")
            sys.exit(1)
    
    def authenticate(self) -> bool:
        """Authenticate with OneDrive"""
        print("\n=== OneDrive Authentication ===")
        return self.uploader.authenticate()
    
    def leech_and_upload(self, url: str, delete_after_upload: bool = True) -> bool:
        """
        Download video from URL and upload to OneDrive
        
        Args:
            url: Video URL to download
            delete_after_upload: Delete local file after successful upload
            
        Returns:
            True if successful, False otherwise
        """
        print("\n" + "="*60)
        print("Starting leech and upload process")
        print("="*60)
        
        # Authenticate if not already done
        if not self.uploader.access_token:
            if not self.authenticate():
                return False
        
        # Download video
        print("\n--- Step 1: Downloading Video ---")
        downloaded_file = self.leecher.download_video(url)
        
        if not downloaded_file:
            print("✗ Failed to download video")
            return False
        
        # Upload to OneDrive
        print("\n--- Step 2: Uploading to OneDrive ---")
        success = self.uploader.upload_file(downloaded_file)
        
        # Clean up local file if requested and upload was successful
        if success and delete_after_upload:
            try:
                os.remove(downloaded_file)
                print(f"✓ Deleted local file: {downloaded_file}")
            except Exception as e:
                print(f"⚠ Failed to delete local file: {e}")
        
        if success:
            print("\n" + "="*60)
            print("✓ Process completed successfully!")
            print("="*60)
        
        return success
    
    def get_info(self, url: str):
        """Get video information without downloading"""
        print("\n=== Video Information ===")
        info = self.leecher.get_video_info(url)
        
        if info:
            print(f"Title: {info['title']}")
            print(f"Uploader: {info['uploader']}")
            print(f"Duration: {self.leecher._format_duration(info['duration'])}")
            if info['filesize']:
                print(f"Filesize: {self.uploader._format_bytes(info['filesize'])}")
        else:
            print("✗ Failed to get video information")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='OneDrive Leech Bot - Download videos and upload to OneDrive',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Leech and upload a video
  python bot.py leech "https://youtube.com/watch?v=VIDEO_ID"
  
  # Get video information without downloading
  python bot.py info "https://youtube.com/watch?v=VIDEO_ID"
  
  # Authenticate with OneDrive
  python bot.py auth
  
  # Keep local file after upload
  python bot.py leech "URL" --keep-local
        """
    )
    
    parser.add_argument(
        'command',
        choices=['leech', 'info', 'auth'],
        help='Command to execute'
    )
    
    parser.add_argument(
        'url',
        nargs='?',
        help='Video URL (required for leech and info commands)'
    )
    
    parser.add_argument(
        '--config',
        default='config.json',
        help='Path to configuration file (default: config.json)'
    )
    
    parser.add_argument(
        '--keep-local',
        action='store_true',
        help='Keep local file after upload (default: delete after upload)'
    )
    
    args = parser.parse_args()
    
    # Validate URL requirement
    if args.command in ['leech', 'info'] and not args.url:
        parser.error(f"URL is required for '{args.command}' command")
    
    # Initialize bot
    bot = LeechBot(config_path=args.config)
    
    # Execute command
    if args.command == 'auth':
        success = bot.authenticate()
        sys.exit(0 if success else 1)
    
    elif args.command == 'info':
        bot.get_info(args.url)
    
    elif args.command == 'leech':
        delete_after = not args.keep_local
        success = bot.leech_and_upload(args.url, delete_after_upload=delete_after)
        sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
