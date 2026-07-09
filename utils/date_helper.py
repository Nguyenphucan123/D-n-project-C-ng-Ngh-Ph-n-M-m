from datetime import datetime, timezone, timedelta

def to_vietnam_time(dt_val):
    """
    Converts a datetime object or datetime string to Vietnam Time (UTC+7).
    Returns the formatted datetime string 'YYYY-MM-DD HH:MM:SS'.
    """
    if not dt_val:
        return ""
    
    # If it's a string, try parsing it with standard formats
    if isinstance(dt_val, str):
        # Strip trailing 'Z' if present
        clean_str = dt_val
        if clean_str.endswith('Z'):
            clean_str = clean_str[:-1]
        
        for fmt in ('%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M:%S.%f', '%Y-%m-%dT%H:%M:%S', '%Y-%m-%dT%H:%M:%S.%f'):
            try:
                dt_val = datetime.strptime(clean_str, fmt)
                break
            except ValueError:
                continue
        else:
            # If parsing fails, just return the original string
            return dt_val

    # Ensure dt_val is timezone-aware. If naive, assume it's UTC (as database default is UTC)
    if dt_val.tzinfo is None:
        dt_val = dt_val.replace(tzinfo=timezone.utc)
    
    # Convert to Vietnam Time (UTC+7)
    vietnam_tz = timezone(timedelta(hours=7))
    vietnam_dt = dt_val.astimezone(vietnam_tz)
    
    return vietnam_dt.strftime('%Y-%m-%d %H:%M:%S')
