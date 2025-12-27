#!/usr/bin/env python3
"""
Script to download all MP3 files from the BK Dr Luhar Audio Songs page.
https://bkdrluhar.com/901.%20English/02.%20Audio%20Songs/00.%20Htm/901.02.%20Audio%20Songs.htm
"""

import os
import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, unquote
from pathlib import Path
import time

# Configuration
PAGE_URL = "https://bkdrluhar.com/901.%20English/02.%20Audio%20Songs/00.%20Htm/901.02.%20Audio%20Songs.htm"
BASE_URL = "https://bkdrluhar.com/901.%20English/02.%20Audio%20Songs/00.%20Htm/"
DOWNLOAD_DIR = Path("./audio_songs")  # Change this to your preferred download location
DELAY_BETWEEN_DOWNLOADS = 0.5  # Seconds between downloads to be polite to the server


def get_mp3_links(page_url):
    """Fetch the page and extract all MP3 links."""
    print(f"Fetching page: {page_url}")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    response = requests.get(page_url, headers=headers)
    response.raise_for_status()
    
    soup = BeautifulSoup(response.content, 'html.parser')
    
    mp3_links = []
    
    # Find all anchor tags with href containing .mp3
    for link in soup.find_all('a', href=True):
        href = link['href']
        if href.lower().endswith('.mp3'):
            # Resolve relative URLs to absolute URLs
            absolute_url = urljoin(page_url, href)
            mp3_links.append(absolute_url)
    
    # Remove duplicates while preserving order
    seen = set()
    unique_links = []
    for link in mp3_links:
        if link not in seen:
            seen.add(link)
            unique_links.append(link)
    
    return unique_links


def get_filename_from_url(url):
    """Extract and clean filename from URL."""
    # Get the last part of the URL path
    filename = url.split('/')[-1]
    # Decode URL encoding
    filename = unquote(filename)
    # Clean up filename - remove invalid characters
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    return filename


def download_file(url, download_dir, existing_files):
    """Download a single file."""
    filename = get_filename_from_url(url)
    filepath = download_dir / filename
    
    # Skip if file already exists
    if filename in existing_files:
        print(f"  Skipping (already exists): {filename}")
        return True, "skipped"
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(url, headers=headers, stream=True, timeout=60)
        response.raise_for_status()
        
        # Get file size
        total_size = int(response.headers.get('content-length', 0))
        
        # Write file
        with open(filepath, 'wb') as f:
            downloaded = 0
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
        
        size_mb = os.path.getsize(filepath) / (1024 * 1024)
        print(f"  Downloaded: {filename} ({size_mb:.2f} MB)")
        return True, "downloaded"
        
    except requests.exceptions.RequestException as e:
        print(f"  Error downloading {filename}: {e}")
        return False, "error"


def main():
    """Main function to orchestrate the download process."""
    print("=" * 60)
    print("MP3 Downloader for BK Dr Luhar Audio Songs")
    print("=" * 60)
    
    # Create download directory
    DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
    print(f"\nDownload directory: {DOWNLOAD_DIR.absolute()}")
    
    # Get existing files to skip re-downloading
    existing_files = set(f.name for f in DOWNLOAD_DIR.iterdir() if f.is_file())
    if existing_files:
        print(f"Found {len(existing_files)} existing files in download directory")
    
    # Get all MP3 links
    try:
        mp3_links = get_mp3_links(PAGE_URL)
    except requests.exceptions.RequestException as e:
        print(f"Error fetching page: {e}")
        return
    
    print(f"\nFound {len(mp3_links)} MP3 files to process")
    print("-" * 60)
    
    if not mp3_links:
        print("No MP3 links found on the page.")
        return
    
    # Download statistics
    stats = {"downloaded": 0, "skipped": 0, "error": 0}
    
    # Download each file
    for i, url in enumerate(mp3_links, 1):
        print(f"\n[{i}/{len(mp3_links)}] Processing: {get_filename_from_url(url)}")
        success, status = download_file(url, DOWNLOAD_DIR, existing_files)
        stats[status] += 1
        
        # Be polite to the server
        if status == "downloaded":
            time.sleep(DELAY_BETWEEN_DOWNLOADS)
    
    # Print summary
    print("\n" + "=" * 60)
    print("Download Summary")
    print("=" * 60)
    print(f"Total files processed: {len(mp3_links)}")
    print(f"  Downloaded: {stats['downloaded']}")
    print(f"  Skipped (existing): {stats['skipped']}")
    print(f"  Errors: {stats['error']}")
    print(f"\nFiles saved to: {DOWNLOAD_DIR.absolute()}")


if __name__ == "__main__":
    main()
