#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test script to verify YouTube Shorts support"""

import sys
import io
from recipe_app import extract_video_id

# Set UTF-8 encoding for console output
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Test cases for different YouTube URL formats
test_urls = [
    # Regular YouTube videos
    ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", "dQw4w9WgXcQ"),
    ("https://youtu.be/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
    ("https://www.youtube.com/embed/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
    ("https://www.youtube.com/v/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
    
    # YouTube Shorts
    ("https://www.youtube.com/shorts/ABC123XYZ", "ABC123XYZ"),
    ("https://youtube.com/shorts/TEST_VIDEO_ID", "TEST_VIDEO_ID"),
    ("https://www.youtube.com/shorts/short_id_123?feature=share", "short_id_123"),
    
    # Edge cases
    ("https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=10s", "dQw4w9WgXcQ"),
    ("https://youtu.be/dQw4w9WgXcQ?t=10", "dQw4w9WgXcQ"),
]

print("Testing YouTube URL extraction (including Shorts support):")
print("=" * 70)

all_passed = True
for url, expected_id in test_urls:
    extracted_id = extract_video_id(url)
    passed = extracted_id == expected_id
    all_passed = all_passed and passed
    
    status = "[PASS]" if passed else "[FAIL]"
    print(f"{status}: {url}")
    print(f"  Expected: {expected_id}")
    print(f"  Got:      {extracted_id}")
    print()

print("=" * 70)
if all_passed:
    print("[SUCCESS] All tests passed! YouTube Shorts support is working.")
else:
    print("[FAILURE] Some tests failed.")

