"""
Full Page Screenshot Generator for India Chamber Website
=========================================================

This script takes full-page screenshots of all pages on your website
Everything runs locally - NO external services, completely confidential

Requirements:
    pip install selenium pillow

Usage:
    python take_screenshots.py

Output:
    screenshots/ folder with all page screenshots
"""

import os
import time
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from PIL import Image
import io

class FullPageScreenshot:
    """Takes full-page screenshots of websites"""

    def __init__(self, base_url="http://127.0.0.1:8000"):
        self.base_url = base_url
        self.screenshot_dir = "screenshots"
        self.driver = None

        # Create screenshots directory
        if not os.path.exists(self.screenshot_dir):
            os.makedirs(self.screenshot_dir)
            print(f"✓ Created {self.screenshot_dir}/ directory")

    def setup_driver(self):
        """Setup Chrome driver with headless mode"""
        chrome_options = Options()

        # Headless mode (no browser window)
        chrome_options.add_argument('--headless')

        # Window size (desktop view)
        chrome_options.add_argument('--window-size=1920,1080')

        # Disable GPU (for headless)
        chrome_options.add_argument('--disable-gpu')

        # Disable sandbox for compatibility
        chrome_options.add_argument('--no-sandbox')

        # Disable dev shm usage
        chrome_options.add_argument('--disable-dev-shm-usage')

        # Hide scrollbars in screenshot
        chrome_options.add_argument('--hide-scrollbars')

        # Ignore certificate errors
        chrome_options.add_argument('--ignore-certificate-errors')

        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            print("✓ Chrome driver initialized")
        except Exception as e:
            print(f"✗ Chrome driver error: {e}")
            print("\nPlease install ChromeDriver:")
            print("1. Download: https://chromedriver.chromium.org/")
            print("2. Or install: pip install webdriver-manager")
            raise

    def take_full_page_screenshot(self, url, filename):
        """
        Take full-page screenshot by scrolling and stitching

        Args:
            url: Full URL to screenshot
            filename: Output filename
        """
        print(f"\n📸 Capturing: {url}")

        try:
            # Load the page
            self.driver.get(url)
            print("  → Page loaded")

            # Wait for page to fully load
            time.sleep(3)

            # Execute JavaScript to get full page dimensions
            total_width = self.driver.execute_script("return document.body.scrollWidth")
            total_height = self.driver.execute_script("return document.body.scrollHeight")

            print(f"  → Page size: {total_width}x{total_height}px")

            # Set window size to capture entire page
            self.driver.set_window_size(total_width, total_height)

            # Wait for resize
            time.sleep(1)

            # Take screenshot
            screenshot_path = os.path.join(self.screenshot_dir, filename)
            self.driver.save_screenshot(screenshot_path)

            print(f"  ✓ Saved: {screenshot_path}")

            return screenshot_path

        except Exception as e:
            print(f"  ✗ Error: {e}")
            return None

    def take_scrolling_screenshot(self, url, filename):
        """
        Alternative method: Take screenshots while scrolling, then stitch

        Args:
            url: Full URL to screenshot
            filename: Output filename
        """
        print(f"\n📸 Capturing (scroll method): {url}")

        try:
            # Load the page
            self.driver.get(url)
            print("  → Page loaded")

            # Wait for page to fully load
            time.sleep(3)

            # Get page dimensions
            total_height = self.driver.execute_script("return document.body.scrollHeight")
            viewport_height = self.driver.execute_script("return window.innerHeight")
            total_width = self.driver.execute_script("return document.body.scrollWidth")

            print(f"  → Page height: {total_height}px")
            print(f"  → Viewport height: {viewport_height}px")

            # Set window width
            self.driver.set_window_size(total_width, viewport_height)

            # Calculate number of scrolls needed
            scroll_count = (total_height // viewport_height) + 1

            # Take screenshots while scrolling
            screenshots = []
            for i in range(scroll_count):
                # Scroll to position
                scroll_position = i * viewport_height
                self.driver.execute_script(f"window.scrollTo(0, {scroll_position});")

                # Wait for content to load
                time.sleep(0.5)

                # Take screenshot
                screenshot = self.driver.get_screenshot_as_png()
                screenshots.append(Image.open(io.BytesIO(screenshot)))

                print(f"  → Captured section {i+1}/{scroll_count}")

            # Stitch screenshots together
            total_screenshot_height = sum(img.height for img in screenshots)
            stitched_image = Image.new('RGB', (total_width, total_height))

            current_height = 0
            for img in screenshots:
                stitched_image.paste(img, (0, current_height))
                current_height += img.height

            # Save stitched screenshot
            screenshot_path = os.path.join(self.screenshot_dir, filename)
            stitched_image.save(screenshot_path)

            print(f"  ✓ Saved: {screenshot_path}")

            return screenshot_path

        except Exception as e:
            print(f"  ✗ Error: {e}")
            return None

    def capture_website(self, urls):
        """
        Capture screenshots of all URLs

        Args:
            urls: Dictionary of {name: url_path}
        """
        print("="*70)
        print("  INDIA CHAMBER - WEBSITE SCREENSHOT GENERATOR")
        print("="*70)
        print(f"\nBase URL: {self.base_url}")
        print(f"Total Pages: {len(urls)}")
        print(f"Output Directory: {self.screenshot_dir}/")

        # Setup driver
        self.setup_driver()

        successful = 0
        failed = 0

        # Capture each URL
        for name, url_path in urls.items():
            full_url = f"{self.base_url}{url_path}"
            filename = f"{name}.png"

            # Try full page method first
            result = self.take_full_page_screenshot(full_url, filename)

            if result:
                successful += 1
            else:
                failed += 1

        # Summary
        print("\n" + "="*70)
        print("  SUMMARY")
        print("="*70)
        print(f"✓ Successful: {successful}")
        print(f"✗ Failed: {failed}")
        print(f"📁 Screenshots saved in: {self.screenshot_dir}/")
        print("="*70)

        # Cleanup
        self.driver.quit()

    def __del__(self):
        """Cleanup driver on exit"""
        if self.driver:
            try:
                self.driver.quit()
            except:
                pass


# =============================================================================
# URL CONFIGURATION
# =============================================================================

URLS_TO_CAPTURE = {
    # Main Pages
    "01_homepage": "/",
    "02_about": "/about/",
    "03_contact": "/contact/",

    # Authentication
    "04_login": "/auth/login/",
    "05_signup": "/auth/signup/",

    # Platforms
    "06_platforms_overview": "/platforms/",
    "07_india_investor_hub": "/platforms/india-investor-hub/",
    "08_india_health_dialogue": "/platforms/india-health-dialogue/",
    "09_rural_economic_forum": "/platforms/rural-economic-forum/",
    "10_project_one_future": "/platforms/project-one-future/",
    "11_smart_sustainable_gaushala": "/platforms/smart-sustainable-gaushala/",

    # REF Summit
    "12_ref_2026_summit": "/platforms/ref-2026-summit/",
    "13_ref_registration": "/platforms/ref-2026-registration/",

    # Centers
    "14_centers_germany": "/centers/germany/",
    "15_centers_russia": "/centers/russia/",
    "16_centers_singapore": "/centers/singapore/",
    "17_centers_uae": "/centers/uae/",
    "18_centers_usa": "/centers/usa/",

    # Governance
    "19_governance": "/governance/",

    # Events
    "20_events": "/events/",
    "21_events_gallery": "/events/gallery/",

    # Programs
    "22_programs": "/programs/",

    # Partnerships
    "23_partnerships": "/partnerships/",

    # Join
    "24_join_membership": "/join/",

    # Press & News
    "25_press_release": "/press-release/",
    "26_news": "/news/",

    # Reports (if accessible)
    "27_nutritional_security": "/nutritional-security-report/",
    "28_assistive_technology": "/assistive-technology-report/",
    "29_new_economy": "/new-economy-report/",
}


# =============================================================================
# MAIN EXECUTION
# =============================================================================

if __name__ == "__main__":
    # Create screenshot generator
    generator = FullPageScreenshot()

    try:
        # Capture all pages
        generator.capture_website(URLS_TO_CAPTURE)

        print("\n✅ Screenshot generation completed!")
        print(f"\n📂 Open folder: {os.path.abspath(generator.screenshot_dir)}")

    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")

    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

    finally:
        # Cleanup
        if generator.driver:
            generator.driver.quit()

    print("\n" + "="*70)
    print("  DONE!")
    print("="*70)
