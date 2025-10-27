# Duplicate Download Prevention

## Problem
When multiple releases for the same episode are available in the RSS feed, the scraper would previously process all of them and add multiple downloads to NZBGet for the same episode.

## Solution
**Stop After First Successful Upload**

The scraper now stops processing remaining RSS items after successfully uploading one episode to NZBGet.

## How It Works

### Before (Multiple Downloads)
```
Scrape Cycle 1:
├─ Process Item 1: Mexico Race 720p → Match S2025E20 → Upload ✓
├─ Process Item 2: Mexico Race 1080p → Match S2025E20 → Upload ✓
└─ Process Item 3: Mexico Race 4K → Match S2025E20 → Upload ✓

Result: 3 downloads for same episode!
```

### After (Single Download)
```
Scrape Cycle 1:
├─ Process Item 1: Mexico Race 720p → Match S2025E20 → Upload ✓
└─ STOP (wait for next cycle)

Scrape Cycle 2 (15 minutes later):
├─ Item 1: Already processed (skip)
├─ Item 2: Mexico Race 1080p → No match (Sonarr already has the file)
└─ Item 3: Mexico Race 4K → No match (Sonarr already has the file)

Result: Only 1 download!
```

## Implementation Details

### Changes Made

**File: `src/f1_nzb_scraper/main.py`**

1. **Modified `process_single_item()` function**
   - Now returns `bool` instead of `None`
   - Returns `True` if item was successfully uploaded to NZBGet
   - Returns `False` for all other cases (no match, already processed, errors, etc.)

2. **Updated `scrape_and_process()` loop**
   - Captures return value from `process_single_item()`
   - Breaks out of loop when `uploaded == True`
   - Logs informative message about why processing stopped

### Code Example

```python
# Process each item
for item in f1_items:
    try:
        uploaded = process_single_item(item, storage, sonarr, matcher, nzbget)

        # Stop processing if item was successfully uploaded
        if uploaded:
            logger.info("Episode successfully uploaded to NZBGet, stopping this cycle")
            logger.info("Remaining items will be processed in next cycle after Sonarr scans the file")
            break

    except Exception as e:
        logger.error(f"Error processing item '{item.title}': {e}", exc_info=True)
        continue
```

## Benefits

✅ **No Duplicate Downloads** - Only one release per episode added to NZBGet
✅ **Natural Rate Limiting** - One episode per 15-minute cycle
✅ **Sonarr Integration** - Gives Sonarr time to scan downloaded files
✅ **Simple Implementation** - Minimal code changes
✅ **Efficient** - Stops processing unnecessary items

## Trade-offs

⚠️ **Slower Processing** - If many episodes are available, they'll be processed one per cycle
✅ **Acceptable** - Formula 1 rarely releases many episodes at once

## Log Output Example

```
2025-01-15 10:00:00 - INFO - Processing 24 Formula 1 items
2025-01-15 10:00:01 - INFO - Processing: Formula1.2025.R20.Mexico.Race.720p
2025-01-15 10:00:02 - INFO - Matched to S2025E20
2025-01-15 10:00:03 - INFO - Successfully added to NZBGet
2025-01-15 10:00:03 - INFO - Episode successfully uploaded to NZBGet, stopping this cycle
2025-01-15 10:00:03 - INFO - Remaining items will be processed in next cycle after Sonarr scans the file
2025-01-15 10:00:03 - INFO - Scrape cycle completed
```

## Testing

To test this functionality:

1. **Start the application**
   ```bash
   python run.py
   ```

2. **Monitor logs** for the "stopping this cycle" message

3. **Check NZBGet** - Should only have one item per episode

4. **Wait for next cycle** - Sonarr will have scanned the file, and remaining releases won't match

## Configuration

No new configuration needed! This works with your existing setup:

```env
SCRAPE_INTERVAL_MINUTES=15  # Time between cycles
```

## Future Enhancements

If needed in the future, we could add:
- Quality-based selection (always pick 4K over 1080p)
- Configurable behavior (stop after upload vs. process all)
- Episode-specific preferences

But for now, this simple solution solves your duplicate download problem! 🎉