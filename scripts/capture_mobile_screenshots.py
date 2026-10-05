import asyncio
from playwright.async_api import async_playwright
import os

async def main():
    os.makedirs('artifacts_screenshots', exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        
        # 1. Mobile iPhone 13/14 viewport (390x844) - English Header & Top Hero
        context_mobile = await browser.new_context(
            viewport={'width': 390, 'height': 844},
            device_scale_factor=2,
            is_mobile=True,
            has_touch=True
        )
        page = await context_mobile.new_page()
        await page.goto('http://127.0.0.1:5000/?v=4#/landing', wait_until='networkidle')
        await page.wait_for_timeout(1000)
        
        # Screenshot 1: Mobile Header + Hero
        await page.screenshot(path='artifacts_screenshots/mobile_header_1row.png')
        print("Captured mobile_header_1row.png")
        
        # Screenshot 2: Mobile Features section (2 cards per row)
        await page.locator('#features-section').scroll_into_view_if_needed()
        await page.wait_for_timeout(500)
        await page.screenshot(path='artifacts_screenshots/mobile_features_2per_row.png')
        print("Captured mobile_features_2per_row.png")
        
        # Screenshot 3: Mobile How it Works section (2 cards per row)
        await page.locator('.landing-section-how').scroll_into_view_if_needed()
        await page.wait_for_timeout(500)
        await page.screenshot(path='artifacts_screenshots/mobile_how_it_works_2per_row.png')
        print("Captured mobile_how_it_works_2per_row.png")

        # Screenshot 4: Arabic Mobile Version
        await page.locator('.landing-lang-btn').click()
        await page.wait_for_timeout(800)
        await page.locator('#features-section').scroll_into_view_if_needed()
        await page.wait_for_timeout(500)
        await page.screenshot(path='artifacts_screenshots/mobile_arabic_features_2per_row.png')
        print("Captured mobile_arabic_features_2per_row.png")

        await context_mobile.close()
        
        # Screenshot 5: Desktop 1440x900 view
        context_desktop = await browser.new_context(
            viewport={'width': 1440, 'height': 900},
            device_scale_factor=1
        )
        page_desk = await context_desktop.new_page()
        await page_desk.goto('http://127.0.0.1:5000/?v=4#/landing', wait_until='networkidle')
        await page_desk.wait_for_timeout(1000)
        await page_desk.screenshot(path='artifacts_screenshots/desktop_landing_clean.png')
        print("Captured desktop_landing_clean.png")
        
        await context_desktop.close()
        await browser.close()

if __name__ == '__main__':
    asyncio.run(main())
