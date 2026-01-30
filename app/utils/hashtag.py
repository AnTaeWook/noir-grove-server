import re

def extract_hashtags(text: str) -> list[str]:
    """Extract hashtags from text, return lowercase unique tags (max 30)"""
    if not text:
        return []
    
    # Find all words starting with #
    tags = re.findall(r'#(\w+)', text)
    
    # Convert to lowercase, remove duplicates, validate format
    unique_tags = []
    seen = set()
    
    for tag in tags:
        tag_lower = tag.lower()
        # Validate format: alphanumeric + underscore only
        if re.match(r'^[a-z0-9_]+$', tag_lower) and tag_lower not in seen and len(tag_lower) <= 50:
            unique_tags.append(tag_lower)
            seen.add(tag_lower)
            
            if len(unique_tags) >= 30:
                break
    
    return unique_tags
