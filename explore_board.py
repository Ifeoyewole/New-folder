import time
import uuid
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

def main():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument("--window-size=1920,1080")
    
    driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=options)
    
    try:
        print("Navigating to game...")
        driver.get("https://toyan-memory-game.vercel.app/")
        wait = WebDriverWait(driver, 10)
        
        # Click Register tab
        print("Clicking Register tab...")
        register_tab = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[text()='Register']")))
        register_tab.click()
        time.sleep(1)
        
        username = f"bot_{str(uuid.uuid4())[:6]}"
        password = "password123"
        print(f"Registering with username: {username}")
        
        # Fill form
        driver.find_element(By.XPATH, "//input[@placeholder='Enter username']").send_keys(username)
        driver.find_element(By.XPATH, "//input[@placeholder='Enter password']").send_keys(password)
        driver.find_element(By.XPATH, "//input[@placeholder='Confirm password']").send_keys(password)
        
        submit_btn = driver.find_element(By.XPATH, "//button[@type='submit']")
        submit_btn.click()
        
        # Wait for "Start Game" button
        print("Waiting for Start Game button...")
        start_game_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[text()='Start Game']")))
        start_game_btn.click()
        
        # Wait for the game board to appear (we don't know the selector yet, so we wait 3 seconds)
        print("Waiting for game board...")
        time.sleep(3)
        
        # We might need to click the first card to see how it flips, let's try finding cards
        # Maybe class includes 'card' or button?
        # For now, just dump the board DOM
        body = driver.execute_script("return document.body.innerHTML;")
        with open("explore_board.html", "w", encoding="utf-8") as f:
            f.write(body)
        print("Saved explore_board.html")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        driver.quit()

if __name__ == "__main__":
    main()
