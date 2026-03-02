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
        time.sleep(1) # wait for form to switch
        
        username = f"bot_{str(uuid.uuid4())[:6]}"
        password = "password123"
        print(f"Registering with username: {username}")
        
        # Fill form
        username_input = driver.find_element(By.XPATH, "//input[@placeholder='Enter username']")
        password_input = driver.find_element(By.XPATH, "//input[@placeholder='Enter password']")
        confirm_password_input = driver.find_element(By.XPATH, "//input[@placeholder='Confirm password']")
        
        username_input.send_keys(username)
        password_input.send_keys(password)
        confirm_password_input.send_keys(password)
        
        submit_btn = driver.find_element(By.XPATH, "//button[@type='submit']")
        submit_btn.click()
        
        # Wait for game screen to load (Wait for the start game button to appear)
        print("Waiting for game screen...")
        time.sleep(5) # Generic wait since we don't know the exact selector yet
        
        body = driver.execute_script("return document.body.innerHTML;")
        with open("explore_game.html", "w", encoding="utf-8") as f:
            f.write(body)
        print("Saved explore_game.html")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        driver.quit()

if __name__ == "__main__":
    main()
