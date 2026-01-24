#!/usr/bin/env python3
"""
Add Governance/Leadership Member Script
Creates a new member page with bio data.
"""
import os
import sys

def slugify(text):
    """Convert text to URL-safe slug."""
    return text.lower().replace(' ', '-').replace('.', '').replace(',', '')

def main():
    print("=" * 50)
    print("  Add Governance Member")
    print("=" * 50)

    # Get member details
    name = input("Full Name: ").strip()
    title = input("Title/Position: ").strip()
    bio = input("Short Bio (1-2 sentences): ").strip()
    linkedin = input("LinkedIn URL (optional): ").strip()
    image = input("Image filename (e.g., revansh.jpg): ").strip()

    slug = slugify(name)

    # Create template content
    template = f'''<!-- {name} - Governance Member -->
<div class="governance-member" id="{slug}">
    <div class="member-image">
        <img src="{{% static 'assets/images/governance/{image}' %}}" alt="{name}">
    </div>
    <div class="member-info">
        <h3>{name}</h3>
        <p class="member-title">{title}</p>
        <p class="member-bio">{bio}</p>
        {f'<a href="{linkedin}" class="linkedin-link" target="_blank">LinkedIn</a>' if linkedin else ''}
    </div>
</div>
'''

    print("\n" + "=" * 50)
    print("Generated HTML (copy to governance template):")
    print("=" * 50)
    print(template)

    # Save to file
    output_file = f"governance_member_{slug}.html"
    with open(output_file, 'w') as f:
        f.write(template)
    print(f"\nSaved to: {output_file}")
    print(f"Image should be placed at: static/assets/images/governance/{image}")

if __name__ == "__main__":
    main()
