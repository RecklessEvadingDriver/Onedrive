"""
OneDrive authentication and upload handler
"""
import json
import os
import msal
import requests
from typing import Optional


class OneDriveUploader:
    """Handle OneDrive authentication and file uploads"""
    
    AUTHORITY_URL = 'https://login.microsoftonline.com/{tenant_id}'
    SCOPE = ['https://graph.microsoft.com/.default']
    GRAPH_API_ENDPOINT = 'https://graph.microsoft.com/v1.0'
    
    def __init__(self, client_id: str, client_secret: Optional[str] = None, 
                 tenant_id: str = 'common', chunk_size: int = 10485760):
        """Initialize OneDrive uploader with credentials"""
        self.client_id = client_id
        self.client_secret = client_secret
        self.tenant_id = tenant_id
        self.chunk_size = chunk_size
        self.access_token = None
        self.token_file = 'token.json'
        
    def authenticate(self) -> bool:
        """Authenticate with OneDrive using client credentials or device flow"""
        # Try to load existing token
        if os.path.exists(self.token_file):
            try:
                with open(self.token_file, 'r') as f:
                    token_data = json.load(f)
                    self.access_token = token_data.get('access_token')
                    if self._test_token():
                        print("✓ Using cached authentication token")
                        return True
            except Exception as e:
                print(f"Failed to load cached token: {e}")
        
        # Perform device code flow authentication
        print("Starting OneDrive authentication...")
        app = msal.PublicClientApplication(
            self.client_id,
            authority=self.AUTHORITY_URL.format(tenant_id=self.tenant_id)
        )
        
        # Device flow for user authentication
        flow = app.initiate_device_flow(scopes=['Files.ReadWrite.All'])
        
        if 'user_code' not in flow:
            raise Exception("Failed to create device flow")
        
        print(f"\n{flow['message']}\n")
        
        # Wait for user to authenticate
        result = app.acquire_token_by_device_flow(flow)
        
        if 'access_token' in result:
            self.access_token = result['access_token']
            # Save token
            with open(self.token_file, 'w') as f:
                json.dump({'access_token': self.access_token}, f)
            print("✓ Authentication successful!")
            return True
        else:
            print(f"✗ Authentication failed: {result.get('error_description', 'Unknown error')}")
            return False
    
    def _test_token(self) -> bool:
        """Test if the current token is valid"""
        if not self.access_token:
            return False
        
        headers = {'Authorization': f'Bearer {self.access_token}'}
        response = requests.get(f'{self.GRAPH_API_ENDPOINT}/me/drive', headers=headers)
        return response.status_code == 200
    
    def upload_file(self, file_path: str, onedrive_path: str = None) -> bool:
        """Upload a file to OneDrive"""
        if not self.access_token:
            print("✗ Not authenticated. Please authenticate first.")
            return False
        
        if not os.path.exists(file_path):
            print(f"✗ File not found: {file_path}")
            return False
        
        file_name = os.path.basename(file_path)
        if onedrive_path is None:
            onedrive_path = f'/LeechedVideos/{file_name}'
        
        file_size = os.path.getsize(file_path)
        print(f"Uploading {file_name} ({self._format_bytes(file_size)})...")
        
        # For files larger than 4MB, use upload session
        if file_size > 4 * 1024 * 1024:
            return self._upload_large_file(file_path, onedrive_path)
        else:
            return self._upload_small_file(file_path, onedrive_path)
    
    def _upload_small_file(self, file_path: str, onedrive_path: str) -> bool:
        """Upload small file (< 4MB) directly"""
        headers = {
            'Authorization': f'Bearer {self.access_token}',
            'Content-Type': 'application/octet-stream'
        }
        
        with open(file_path, 'rb') as f:
            file_content = f.read()
        
        upload_url = f"{self.GRAPH_API_ENDPOINT}/me/drive/root:{onedrive_path}:/content"
        response = requests.put(upload_url, headers=headers, data=file_content)
        
        if response.status_code in [200, 201]:
            print(f"✓ Successfully uploaded {os.path.basename(file_path)}")
            return True
        else:
            print(f"✗ Upload failed: {response.status_code} - {response.text}")
            return False
    
    def _upload_large_file(self, file_path: str, onedrive_path: str) -> bool:
        """Upload large file using upload session"""
        headers = {
            'Authorization': f'Bearer {self.access_token}',
            'Content-Type': 'application/json'
        }
        
        # Create upload session
        session_url = f"{self.GRAPH_API_ENDPOINT}/me/drive/root:{onedrive_path}:/createUploadSession"
        session_data = {
            'item': {
                '@microsoft.graph.conflictBehavior': 'replace'
            }
        }
        
        response = requests.post(session_url, headers=headers, json=session_data)
        if response.status_code not in [200, 201]:
            print(f"✗ Failed to create upload session: {response.status_code}")
            return False
        
        upload_url = response.json()['uploadUrl']
        
        # Upload file in chunks
        file_size = os.path.getsize(file_path)
        
        with open(file_path, 'rb') as f:
            chunk_number = 0
            while True:
                chunk_data = f.read(self.chunk_size)
                if not chunk_data:
                    break
                
                start_byte = chunk_number * self.chunk_size
                end_byte = start_byte + len(chunk_data) - 1
                
                chunk_headers = {
                    'Content-Length': str(len(chunk_data)),
                    'Content-Range': f'bytes {start_byte}-{end_byte}/{file_size}'
                }
                
                response = requests.put(upload_url, headers=chunk_headers, data=chunk_data)
                
                if response.status_code not in [200, 201, 202]:
                    print(f"✗ Upload failed at chunk {chunk_number}: {response.status_code}")
                    return False
                
                progress = ((end_byte + 1) / file_size) * 100
                print(f"Progress: {progress:.1f}%", end='\r')
                
                chunk_number += 1
        
        print(f"\n✓ Successfully uploaded {os.path.basename(file_path)}")
        return True
    
    @staticmethod
    def _format_bytes(bytes_size: int) -> str:
        """Format bytes to human readable format"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes_size < 1024.0:
                return f"{bytes_size:.2f} {unit}"
            bytes_size /= 1024.0
        return f"{bytes_size:.2f} TB"
