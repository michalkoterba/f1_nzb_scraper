#!/usr/bin/env python3
import os
import sys
import requests
import shutil
from pathlib import Path

# Stałe kody wyjścia dla NZBGet [3]
POSTPROCESS_SUCCESS = 93
POSTPROCESS_ERROR = 94
POSTPROCESS_SKIPPED = 95

def test_sonarr_connection():
    """Test connection to Sonarr API for NZBGet web interface"""
    sonarr_url = os.environ.get('NZBPO_SonarrUrl')
    sonarr_api_key = os.environ.get('NZBPO_SonarrApiKey')

    if not sonarr_url or not sonarr_api_key:
        return False, "Sonarr URL or API Key not configured"

    try:
        headers = {'X-Api-Key': sonarr_api_key}
        response = requests.get(f"{sonarr_url.rstrip('/')}/api/v3/system/status", headers=headers, timeout=30)
        response.raise_for_status()

        system_status = response.json()
        return True, f"Connected to Sonarr v{system_status.get('version', 'Unknown')}"

    except requests.RequestException as e:
        return False, f"Connection failed: {e}"

def parse_parameters(param_string):
    """Parsuje parametry z NZBPP_PARAMETERS"""
    params = {}
    if param_string:
        for param in param_string.split(','):
            if '=' in param:
                key, value = param.split('=', 1)
                params[key.strip()] = value.strip()
    return params

def get_series_path_from_sonarr(series_id):
    """Pobiera ścieżkę serialu z API Sonarr"""
    # Pobieranie konfiguracji z opcji NZBGet zamiast z .env
    sonarr_url = os.environ.get('NZBPO_SonarrUrl')
    sonarr_api_key = os.environ.get('NZBPO_SonarrApiKey')

    if not sonarr_url or not sonarr_api_key:
        print("Error: Sonarr configuration missing in NZBGet options")
        return None

    try:
        headers = {'X-Api-Key': sonarr_api_key}
        response = requests.get(f"{sonarr_url.rstrip('/')}/api/v3/series/{series_id}", headers=headers, timeout=30)
        response.raise_for_status()

        series_data = response.json()
        return series_data.get('path')

    except requests.RequestException as e:
        print(f"Error connecting to Sonarr: {e}")
        return None

def trigger_sonarr_rescan(series_id):
    """Triggers Sonarr to rescan series folder for new files"""
    sonarr_url = os.environ.get('NZBPO_SonarrUrl')
    sonarr_api_key = os.environ.get('NZBPO_SonarrApiKey')

    if not sonarr_url or not sonarr_api_key:
        print("Error: Sonarr configuration missing")
        return False

    try:
        headers = {
            'X-Api-Key': sonarr_api_key,
            'Content-Type': 'application/json'
        }

        payload = {
            'name': 'RescanSeries',
            'seriesId': int(series_id)
        }

        response = requests.post(
            f"{sonarr_url.rstrip('/')}/api/v3/command",
            headers=headers,
            json=payload,
            timeout=30
        )
        response.raise_for_status()

        print(f"Successfully triggered Sonarr rescan for series {series_id}")
        return True

    except requests.RequestException as e:
        print(f"Warning: Could not trigger Sonarr rescan: {e}")
        # Don't fail the post-process if rescan fails
        return False

def find_video_files(directory, extensions):
    """Znajduje pliki wideo w katalogu"""
    video_extensions = [ext.strip().lower() for ext in extensions.split(',')]
    video_files = []

    for file_path in Path(directory).rglob('*'):
        if file_path.is_file() and file_path.suffix.lower() in video_extensions:
            video_files.append(file_path)

    return video_files

def move_file_to_sonarr_library(source_files, series_path, season_number, episode_number):
    """Move the largest video file to Sonarr library with proper naming"""

    # 1. Find the biggest video file
    if not source_files:
        print("Error: No source files provided")
        return False

    largest_file = max(source_files, key=lambda x: x.stat().st_size)
    print(f"Selected largest file: {largest_file.name} ({largest_file.stat().st_size} bytes)")

    # 2. Rename the file
    original_name = largest_file.stem  # Filename without extension
    file_extension = largest_file.suffix  # File extension with dot

    # Split the original name at the first dot
    name_parts = original_name.split('.', 1)

    # Create new filename with S{season}E{episode} format after first dot
    if len(name_parts) > 1:
        # If there's at least one dot, insert season/episode between parts
        new_filename = f"{name_parts[0]}.S{season_number}E{episode_number}.{name_parts[1]}{file_extension}"
    else:
        # If no dots, add season/episode at the end
        new_filename = f"{original_name}.S{season_number}E{episode_number}{file_extension}"

    # 3. Move to series_path folder
    try:
        # Create destination directory if it doesn't exist
        destination_dir = Path(series_path)
        destination_dir.mkdir(parents=True, exist_ok=True)

        # Use os.path.join for path construction
        destination_path = os.path.join(str(destination_dir), new_filename)

        # Check if destination file already exists
        if os.path.exists(destination_path):
            print(f"Warning: Destination file {destination_path} already exists. Overwriting.")

        # Move the file
        shutil.move(str(largest_file), destination_path)
        print(f"Successfully moved {largest_file.name} to {destination_path}")

        return True

    except Exception as e:
        print(f"Error moving file: {e}")
        return False

def main():
    nzbpp_status = os.environ.get('NZBPP_STATUS')
    nzbpp_directory = os.environ.get('NZBPP_DIRECTORY')

    # Sprawdzenie czy pobieranie zakończyło się sukcesem [3]
    if nzbpp_status != 'SUCCESS/ALL':
        print(f"NZBPP_STATUS: {nzbpp_status} - skipping processing")
        sys.exit(POSTPROCESS_SKIPPED)

    # Sprawdzenie czy katalog istnieje
    if not nzbpp_directory or not os.path.exists(nzbpp_directory):
        print(f"Error: Directory {nzbpp_directory} does not exist")
        sys.exit(POSTPROCESS_ERROR)

    # Pobieranie konfiguracji z opcji NZBGet
    video_extensions = os.environ.get('NZBPO_VideoExtensions', '.mkv,.mp4,.avi,.mov,.wmv,.flv,.webm')

    # Parsowanie parametrów użytkownika
    series_id = os.environ.get('NZBPR_SERIES_ID')
    season_number = os.environ.get('NZBPR_SEASON_NUMBER')
    episode_number = os.environ.get('NZBPR_EPISODE_NUMBER')

    if not all([series_id, season_number, episode_number]):
        print("Error: Missing required parameters (series_id, season_number, episode_number)")
        sys.exit(POSTPROCESS_ERROR)

    # Pobieranie ścieżki serialu z Sonarr
    series_path = get_series_path_from_sonarr(series_id)
    if not series_path:
        print(f"Error: Could not retrieve series path for series_id: {series_id}")
        sys.exit(POSTPROCESS_ERROR)

    # Znajdowanie plików wideo
    video_files = find_video_files(nzbpp_directory, video_extensions)
    if not video_files:
        print("No video files found to process")
        sys.exit(POSTPROCESS_SKIPPED)

    # Przenoszenie plików do biblioteki Sonarr
    success = move_file_to_sonarr_library(video_files, series_path, season_number, episode_number)

    if success:
        print("Post-processing completed successfully")

        # Trigger Sonarr to rescan series folder
        trigger_sonarr_rescan(series_id)

        sys.exit(POSTPROCESS_SUCCESS)  # [3]
    else:
        print("Post-processing failed during file move operation")
        sys.exit(POSTPROCESS_ERROR)  # [3]


if __name__ == "__main__":
    # Sprawdzenie czy to wywołanie testowe z web UI
    # NZBGet przekazuje komendy przez zmienną środowiskową NZBSP_TASK
    nzbsp_task = os.environ.get('NZBCP_COMMAND')
    if nzbsp_task == 'TestConnection':
        success, message = test_sonarr_connection()
        if success:
            print(f"[SUCCESS] {message}")
            sys.exit(POSTPROCESS_SUCCESS)
        else:
            print(f"[ERROR] {message}")
            sys.exit(POSTPROCESS_ERROR)
    if nzbsp_task == 'TestSonarrFolder':
        message = get_series_path_from_sonarr(5)
        if message:
            print(message)
            sys.exit(POSTPROCESS_SUCCESS)
        else:
            sys.exit(POSTPROCESS_ERROR)
    else:
        main()