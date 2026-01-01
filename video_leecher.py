"""
Video downloader using yt-dlp
Supports various video sources including YouTube, Vimeo, and many others
"""
import os
import yt_dlp
from typing import Optional, Dict


class VideoLeecher:
    """Download videos from various sources"""
    
    DEFAULT_FORMAT = 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best'
    
    def __init__(self, download_path: str = './downloads', format_string: Optional[str] = None):
        """Initialize video leecher"""
        self.download_path = download_path
        self.format_string = format_string or self.DEFAULT_FORMAT
        os.makedirs(download_path, exist_ok=True)
    
    def download_video(self, url: str, output_filename: Optional[str] = None) -> Optional[str]:
        """
        Download video from URL
        
        Args:
            url: Video URL to download
            output_filename: Optional custom filename
            
        Returns:
            Path to downloaded file or None if failed
        """
        print(f"\nStarting download from: {url}")
        
        # Configure yt-dlp options
        ydl_opts = {
            'outtmpl': os.path.join(self.download_path, '%(title)s.%(ext)s'),
            'format': self.format_string,
            'merge_output_format': 'mp4',
            'quiet': False,
            'no_warnings': False,
            'progress_hooks': [self._progress_hook],
        }
        
        if output_filename:
            ydl_opts['outtmpl'] = os.path.join(self.download_path, output_filename)
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Extract info first
                info = ydl.extract_info(url, download=False)
                if info is None:
                    print("✗ Failed to extract video information")
                    return None
                
                # Get the filename that will be used
                filename = ydl.prepare_filename(info)
                
                print(f"Title: {info.get('title', 'Unknown')}")
                print(f"Duration: {self._format_duration(info.get('duration', 0))}")
                
                # Download the video
                ydl.download([url])
                
                if os.path.exists(filename):
                    print(f"\n✓ Download completed: {filename}")
                    return filename
                else:
                    print(f"\n✗ Download failed: file not found")
                    return None
                    
        except Exception as e:
            print(f"\n✗ Download error: {str(e)}")
            return None
    
    def get_video_info(self, url: str) -> Optional[Dict]:
        """Get video information without downloading"""
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                if info:
                    return {
                        'title': info.get('title', 'Unknown'),
                        'duration': info.get('duration', 0),
                        'uploader': info.get('uploader', 'Unknown'),
                        'description': info.get('description', ''),
                        'filesize': info.get('filesize', 0),
                    }
        except Exception as e:
            print(f"✗ Failed to get video info: {str(e)}")
        
        return None
    
    @staticmethod
    def _progress_hook(d):
        """Progress hook for yt-dlp downloads"""
        if d['status'] == 'downloading':
            if 'total_bytes' in d:
                percent = (d['downloaded_bytes'] / d['total_bytes']) * 100
                speed = d.get('speed', 0)
                speed_str = f"{speed / 1024 / 1024:.2f} MB/s" if speed else "N/A"
                print(f"\rDownloading: {percent:.1f}% | Speed: {speed_str}", end='')
            elif 'downloaded_bytes' in d:
                downloaded_mb = d['downloaded_bytes'] / 1024 / 1024
                print(f"\rDownloading: {downloaded_mb:.2f} MB", end='')
        elif d['status'] == 'finished':
            print("\nProcessing video...")
    
    @staticmethod
    def _format_duration(seconds: int) -> str:
        """Format duration in seconds to readable format"""
        if not seconds:
            return "Unknown"
        
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60
        
        if hours > 0:
            return f"{hours}h {minutes}m {secs}s"
        elif minutes > 0:
            return f"{minutes}m {secs}s"
        else:
            return f"{secs}s"
