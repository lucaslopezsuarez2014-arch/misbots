from DrissionPage import ChromiumPage, ChromiumOptions
import time
import sys
import os
 
def main():
    print("=== rplace.live Bot - Horizontal Line Filler ===")
    print("Starting bot to fill horizontal line from (0,0)")
 
    try:
        # Always start at 0,0 as requested
        x = 0
        y = 0
        
        url = "https://rplace.live/?x={}&y={}".format(x, y)
        print("Opening rplace.live at coordinates (0,0)")
        print("URL:", url)
        
        # Configure Chromium options for stability
        options = ChromiumOptions()
        options.set_argument("--no-sandbox")
        options.set_argument("--disable-dev-shm-usage")
        options.set_argument("--disable-background-timer-throttling")
        options.set_argument("--disable-backgrounding-occluded-windows")
        options.set_argument("--disable-renderer-backgrounding")
        
        # Try to use Google Chrome if available
        chrome_paths = [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/usr/bin/google-chrome",
            "/usr/bin/chromium-browser"
        ]
        
        chrome_path = None
        for path in chrome_paths:
            if os.path.exists(path):
                chrome_path = path
                break
        
        if chrome_path:
            options.set_browser_path(chrome_path)
            print(f"Using Chrome from: {chrome_path}")
        
        # Initialize browser
        print("Initializing browser...")
        page = ChromiumPage(addr_or_opts=options)
        
        # Navigate to the site
        print("Loading rplace.live...")
        page.get(url, retry=3)
        
        # Wait longer for page to fully load
        print("Waiting for page to load completely...")
        time.sleep(5)
        
        print("\n✅ Page loaded successfully!")
        print("Bot will start placing pixels automatically in 3 seconds...")
        print("⚠️  Cooldown delay of 1300ms added to prevent skipping pixels")
        time.sleep(3)
 
        print("\n🚀 Starting automatic pixel placement!")
        print("Bot will:")
        print("1. Press '1' (select color)")
        print("2. Press 'Enter' (place pixel)")
        print("3. Move RIGHT 1 pixel")
        print("4. Wait 1300ms (cooldown)")
        print("5. Repeat until stopped with Ctrl+C")
        print()
 
        # Bot loop - horizontal line filling to the RIGHT
        current_x = 0
        current_y = 0
        pixels_placed = 0
        
        try:
            while True:
                # Print status every 10 pixels
                if pixels_placed % 10 == 0 and pixels_placed > 0:
                    print(f"📍 Placed {pixels_placed} pixels! Current position: ({current_x}, {current_y})")
                
                # STEP 1: Press '1' to select color
                page.actions.key_down('1')
                page.actions.key_up('1')
                time.sleep(0.1)
                
                # STEP 2: Press 'Enter' to place pixel
                page.actions.key_down('Enter')
                page.actions.key_up('Enter')
                time.sleep(0.1)
                
                # STEP 3: Move RIGHT 1 pixel
                page.actions.key_down('Right')
                page.actions.key_up('Right')
                time.sleep(0.1)
                
                pixels_placed += 1
                
                # Update coordinate counter (moving right = increasing X)
                current_x += 1
                
                # STEP 4: WAIT 1300ms for cooldown (at the END of the cycle)
                print("⏳ Waiting for cooldown (1300ms)...")
                time.sleep(1.3)
 
        except KeyboardInterrupt:
            print(f"\n🎉 Bot stopped!")
            print(f"📊 Final stats: {pixels_placed} pixels placed")
            print(f"📍 Last position: ({current_x-1}, {current_y})")
            page.quit()
            print("Browser closed successfully!")
 
    except Exception as e:
        print(f"❌ An error occurred: {e}")
        print("Please check:")
        print("1. Internet connection")
        print("2. Chrome browser installation")
        print("3. rplace.live website availability")
        try:
            if 'page' in locals():
                page.quit()
        except:
            pass
 
if __name__ == "__main__":
    main()
