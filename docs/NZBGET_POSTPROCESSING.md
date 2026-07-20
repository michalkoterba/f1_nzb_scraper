# NZBGet Post-Processing Setup

This guide explains how to configure the Formula 1 post-processing script in NZBGet to automatically move and rename downloaded episodes to your Sonarr library.

## Overview

The post-processing script (`postprocess/formula1_post_processor.py`) performs the following actions:

1. Validates that the download completed successfully
2. Finds the largest video file in the download directory
3. Renames the file with proper Sonarr-compatible naming (adds S{season}E{episode})
4. Moves the file to the Sonarr series library folder
5. Triggers Sonarr to rescan the series folder for immediate detection

## Prerequisites

- NZBGet installed and running
- Python 3.7+ available on the NZBGet server
- `requests` library installed: `pip install requests`
- Sonarr URL and API key configured

## Installation Steps

### Step 1: Copy the Script to NZBGet

1. Locate your NZBGet scripts directory:
   - Linux: `/usr/share/nzbget/scripts/` or `~/.nzbget/scripts/`
   - Windows: `C:\Program Files\NZBGet\scripts\`
   - Docker: `/config/scripts/` (mounted volume)

2. Copy the post-processing script:
   ```bash
   cp postprocess/formula1_post_processor.py /path/to/nzbget/scripts/
   ```

3. Make the script executable (Linux/macOS):
   ```bash
   chmod +x /path/to/nzbget/scripts/formula1_post_processor.py
   ```

### Step 2: Configure NZBGet Settings

1. **Open NZBGet Web Interface**
   - Navigate to: `http://your-nzbget-ip:6789`

2. **Add Extension Script Settings**
   - Go to: **Settings > EXTENSION SCRIPTS**
   - Click **Add Script** or edit existing script list
   - Add: `formula1_post_processor.py`

3. **Configure Script Options**

   Navigate to: **Settings > Extension Scripts > formula1_post_processor.py**

   Configure the following options:

   | Option | Value | Description |
   |--------|-------|-------------|
   | **SonarrUrl** | `http://192.168.1.100:8989` | Your Sonarr base URL |
   | **SonarrApiKey** | `your-sonarr-api-key` | Sonarr API key from Settings > General |
   | **VideoExtensions** | `.mkv,.mp4,.avi,.mov,.wmv,.flv,.webm` | Video file extensions to process |

   To find your Sonarr API key:
   - Open Sonarr Web Interface
   - Go to: **Settings > General > Security**
   - Copy the **API Key**

4. **Save Settings**
   - Click **Save all changes** at the top
   - NZBGet will reload configuration

### Step 3: Configure Category for Formula 1

1. **Create Formula1 Category**

   Go to: **Settings > CATEGORIES**

   Add or edit a category with:
   - **Name**: `Formula1`
   - **Post-processing Script**: Select `formula1_post_processor.py` from dropdown
   - **Unpack**: Enable (check the box)
   - **Delete**: Enable after successful post-processing

2. **Configure the Scraper to Use This Category**

   In your `.env` file, ensure:
   ```env
   NZBGET_CATEGORY=Formula1
   ```

3. **Save Settings**
   - Click **Save all changes**

## Testing the Setup

### Manual Test via NZBGet Web Interface

1. **Go to Settings > Extension Scripts**
2. **Find formula1_post_processor.py**
3. **Click the "Test" button** (wrench icon)
4. **Select "TestConnection"** task
5. **Check output** - Should show:
   ```
   [SUCCESS] Connected to Sonarr v4.x.x.xxxx
   ```

If connection fails, verify:
- Sonarr URL is accessible from NZBGet server
- API key is correct
- No firewall blocking the connection

### Test with a Real Download

1. **Add a Formula 1 NZB to NZBGet** with category set to `Formula1`
2. **Wait for download to complete**
3. **Check NZBGet History**:
   - Post-processing should show as **SUCCESS**
   - Check script output for:
     ```
     Successfully moved [filename] to [destination]
     Successfully triggered Sonarr rescan for series 5
     ```

4. **Verify in Sonarr**:
   - Go to your Formula 1 series
   - Episode should appear with the video file
   - Status should change from "Missing" to "Downloaded"

## Script Parameters

The scraper automatically passes these parameters to NZBGet when uploading:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `NZBPR_SERIES_ID` | Sonarr series ID | `5` |
| `NZBPR_SEASON_NUMBER` | Season number | `2025` |
| `NZBPR_EPISODE_NUMBER` | Episode number (zero-padded) | `20` |

These are set by the scraper in `src/f1_nzb_scraper/main.py`:

```python
pp_parameters = [
    ('series_id', str(Config.SONARR_SERIES_ID)),
    ('season_number', str(match_result.season_number)),
    ('episode_number', str(match_result.episode_number))
]
```

## File Naming Convention

The script renames files to ensure Sonarr compatibility:

### Original File
```
Formula1.2025.R20.Mexico.Race.720p.HEVC.AAC.mkv
```

### Renamed File
```
Formula1.S2025E20.R20.Mexico.Race.720p.HEVC.AAC.mkv
```

The script inserts `S{season}E{episode}` after the first dot in the filename, preserving all other information.

## Troubleshooting

### Script Fails with "Sonarr configuration missing"

**Cause:** Script options not configured in NZBGet

**Solution:**
1. Go to NZBGet Settings > Extension Scripts > formula1_post_processor.py
2. Set `SonarrUrl` and `SonarrApiKey`
3. Save settings

### Script Fails with "Could not retrieve series path"

**Cause:** Invalid series ID or Sonarr connection issue

**Solution:**
1. Verify series ID in Sonarr (check URL when viewing series)
2. Test connection using NZBGet's script test feature
3. Check Sonarr logs for API errors

### Script Succeeds but Sonarr Doesn't Show File

**Cause:** Sonarr rescan failed or file moved to wrong location

**Solution:**
1. Check NZBGet script output for rescan success message
2. Manually trigger rescan in Sonarr (Series > Update)
3. Verify file exists in Sonarr's series path
4. Check file permissions (Sonarr needs read access)

### "No video files found to process"

**Cause:** Download didn't contain video files or wrong extensions

**Solution:**
1. Verify download completed and was unpacked
2. Check `VideoExtensions` setting includes your file type
3. Look in NZBPP_DIRECTORY for actual files

### Python Import Error

**Cause:** `requests` library not installed on NZBGet server

**Solution:**
```bash
pip install requests
# or
pip3 install requests
```

## Script Environment Variables

The script receives these from NZBGet automatically:

| Variable | Description | Example |
|----------|-------------|---------|
| `NZBPP_STATUS` | Download status | `SUCCESS/ALL` |
| `NZBPP_DIRECTORY` | Download directory | `/downloads/Formula1.Race` |
| `NZBPR_SERIES_ID` | Sonarr series ID (from scraper) | `5` |
| `NZBPR_SEASON_NUMBER` | Season number (from scraper) | `2025` |
| `NZBPR_EPISODE_NUMBER` | Episode number (from scraper) | `20` |
| `NZBPO_SonarrUrl` | Sonarr URL (from script config) | `http://192.168.1.100:8989` |
| `NZBPO_SonarrApiKey` | Sonarr API key (from script config) | `your-api-key` |
| `NZBPO_VideoExtensions` | Video extensions (from script config) | `.mkv,.mp4,.avi` |

## Advanced Configuration

### Custom Video Extensions

To support additional video formats:

1. Go to: **Settings > Extension Scripts > formula1_post_processor.py**
2. Edit **VideoExtensions**: `.mkv,.mp4,.avi,.mov,.wmv,.flv,.webm,.m4v,.ts`
3. Save settings

### Multiple Series Support

To use the same script for multiple series:

1. Create separate categories in NZBGet: `Formula1`, `Formula2`, etc.
2. Configure each with the same script
3. Modify scraper to pass appropriate `SONARR_SERIES_ID` per category

## Integration with Scraper

The scraper (`src/f1_nzb_scraper/main.py`) automatically:

1. Matches episodes using AI (OpenRouter)
2. Uploads NZB to NZBGet with Formula1 category
3. Passes post-processing parameters (series_id, season, episode)
4. NZBGet downloads, unpacks, and runs post-processor
5. Post-processor moves file and triggers Sonarr rescan
6. Next scrape cycle (15 min), Sonarr has the file, no more matches

This creates a fully automated workflow from RSS feed to Sonarr library.

## NZBGet Exit Codes

The script uses standard NZBGet exit codes:

| Code | Constant | Meaning |
|------|----------|---------|
| `93` | `POSTPROCESS_SUCCESS` | Processing completed successfully |
| `94` | `POSTPROCESS_ERROR` | Processing failed (will be marked as failed) |
| `95` | `POSTPROCESS_SKIPPED` | Processing skipped (not an error) |

## Security Considerations

- **API Keys**: Never commit NZBGet settings with real API keys
- **File Permissions**: Ensure post-processor has write access to Sonarr library
- **Network Security**: Use HTTPS if NZBGet/Sonarr are exposed to internet
- **Script Validation**: Review script before adding to NZBGet

## Monitoring

Check post-processing status in:

1. **NZBGet Web Interface**:
   - Go to **History** tab
   - Click on completed download
   - View **Post-processing Log**

2. **NZBGet Logs**:
   ```bash
   tail -f /var/log/nzbget.log
   ```

3. **Sonarr Activity**:
   - Go to **Activity > Queue**
   - Check for import activity after post-processing

## Summary

Once configured, the complete workflow is:

```
RSS Feed
   ↓
Scraper (matches episode with AI)
   ↓
NZBGet (downloads + unpacks)
   ↓
Post-processor (renames + moves + rescans)
   ↓
Sonarr (detects and catalogs file)
   ↓
Ready to watch!
```

All automatic, every 15 minutes, one episode at a time!