#!/usr/bin/env python3
"""
Font Replacement Script
Replaces all non-Inter fonts with Inter across all CSS files
"""

import re
import os
from pathlib import Path

# Files to update
css_files = [
    "D:/IC-/main/static/assets/css/about-page.css",
    "D:/IC-/main/static/assets/css/brand-india.css",
    "D:/IC-/main/static/assets/css/entrepreneurship.css",
    "D:/IC-/main/static/assets/css/event-gallery.css",
    "D:/IC-/main/static/assets/css/exim.css",
    "D:/IC-/main/static/assets/css/healthcare.css",
    "D:/IC-/main/static/assets/css/innovation.css",
    "D:/IC-/main/static/assets/css/main.css",
    "D:/IC-/main/static/assets/css/overview-page.css",
    "D:/IC-/main/static/assets/css/partnerships.css",
    "D:/IC-/main/static/assets/css/platforms/brand-india.css",
    "D:/IC-/main/static/assets/css/platforms/exim.css",
    "D:/IC-/main/static/assets/css/platforms/healthcare.css",
    "D:/IC-/main/static/assets/css/platforms/innovation.css",
    "D:/IC-/main/static/assets/css/platforms/investments.css",
    "D:/IC-/main/static/assets/css/platforms/sustainability.css",
    "D:/IC-/main/static/assets/css/platforms/technology.css",
    "D:/IC-/main/static/assets/css/press-release.css",
    "D:/IC-/main/static/assets/css/project-one-future.css",
    "D:/IC-/main/static/assets/css/sustainability.css",
]

# Font replacements
# Replace any font-family that contains these fonts with just 'Inter'
fonts_to_replace = [
    "DM Sans",
    "Playfair Display",
    "Source Serif Pro",
    "Crimson Text",
    "IBM Plex Sans",
    "Georgia",
    "serif"
]

def replace_fonts_in_file(filepath):
    """Replace all non-Inter fonts with Inter in a CSS file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        original_content = content
        replacements_made = 0

        # Pattern to match font-family declarations
        # Matches: font-family: 'DM Sans', 'Inter', sans-serif;
        # Or: font-family: 'Playfair Display', Georgia, serif;
        pattern = r"font-family:\s*([^;]+);"

        def replace_font_family(match):
            nonlocal replacements_made
            full_declaration = match.group(1)

            # Check if it already has Inter and nothing else (or just fallbacks)
            if "Inter" in full_declaration:
                # If it's just Inter with fallbacks, keep it
                if all(font not in full_declaration for font in fonts_to_replace):
                    return match.group(0)  # Keep as is

            # Replace with Inter
            replacements_made += 1
            return "font-family: 'Inter', sans-serif;"

        # Replace all font-family declarations
        content = re.sub(pattern, replace_font_family, content)

        # Only write if changes were made
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✅ Updated: {os.path.basename(filepath)} ({replacements_made} replacements)")
            return True
        else:
            print(f"⏭️  Skipped: {os.path.basename(filepath)} (already using Inter)")
            return False

    except Exception as e:
        print(f"❌ Error processing {filepath}: {e}")
        return False

def main():
    print("=" * 80)
    print("FONT REPLACEMENT SCRIPT - Converting all fonts to Inter")
    print("=" * 80)
    print()

    updated_count = 0
    skipped_count = 0
    error_count = 0

    for filepath in css_files:
        if os.path.exists(filepath):
            result = replace_fonts_in_file(filepath)
            if result:
                updated_count += 1
            else:
                skipped_count += 1
        else:
            print(f"⚠️  File not found: {filepath}")
            error_count += 1

    print()
    print("=" * 80)
    print(f"SUMMARY:")
    print(f"  ✅ Files Updated: {updated_count}")
    print(f"  ⏭️  Files Skipped: {skipped_count}")
    print(f"  ⚠️  Errors: {error_count}")
    print(f"  📁 Total Files: {len(css_files)}")
    print("=" * 80)
    print()
    print("Next step: Run 'python manage.py collectstatic --noinput'")
    print()

if __name__ == "__main__":
    main()
