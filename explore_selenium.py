import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.edge.service import Service as EdgeService
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.microsoft import EdgeChromiumDriverManager

def main():
    driver = None
    try:
        # Try Chrome first
        print("Trying Chrome...")
        options = webdriver.ChromeOptions()
        options.add_argument("--headless")
        driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=options)
    except Exception as e:
        print(f"Chrome failed: {e}")
        try:
            # Fallback to Edge
            print("Trying Edge...")
            options = webdriver.EdgeOptions()
            options.add_argument("--headless")
            driver = webdriver.Edge(service=EdgeService(EdgeChromiumDriverManager().install()), options=options)
        except Exception as e2:
            print(f"Edge failed: {e2}")
            return
    
    if driver:
        print("Driver initialized. Navigating...")
        driver.get("https://toyan-memory-game.vercel.app/")
        time.sleep(3) # Wait for initial render
        
        # We also need to click the 'Play' or 'Solo' button to see the game board.
        # Let's save the initial HTML first.
        body = driver.execute_script("return document.body.innerHTML;")
        with open("explore_initial.html", "w", encoding="utf-8") as f:
            f.write(body)
        print("Saved explore_initial.html")
        
        driver.quit()

if __name__ == "__main__":
    main()
