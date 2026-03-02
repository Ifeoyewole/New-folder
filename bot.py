import time
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import StaleElementReferenceException

def play_game(driver, wait):
    print("Game started! Analyzing board...")

    wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".game-circle")))
    time.sleep(0.1)

    total_cards = len(driver.find_elements(By.CSS_SELECTOR, ".game-circle"))
    print(f"Found {total_cards} cards.")

    memory = {}
    value_to_indices = {}
    matched = set()

    def click_card(idx):
        """Use Selenium native click - works with React event delegation."""
        for attempt in range(3):
            try:
                cards = driver.find_elements(By.CSS_SELECTOR, ".game-circle")
                cards[idx].click()
                return True
            except (StaleElementReferenceException, IndexError):
                time.sleep(0.05)
        return False

    def read_card_value(idx):
        """Use JS to read value - faster than chained Selenium calls."""
        return driver.execute_script(
            f"var c = document.querySelectorAll('.game-circle')[{idx}];"
            f"var cc = c ? c.querySelector('.circle-content') : null;"
            f"return cc ? cc.innerHTML.trim() : null;"
        )

    def remember(idx, val):
        memory[idx] = val
        if val not in value_to_indices:
            value_to_indices[val] = []
        if idx not in value_to_indices[val]:
            value_to_indices[val].append(idx)

    i = 0
    while len(matched) < total_cards:
        if i >= total_cards:
            i = 0
        if i in matched:
            i += 1
            continue

        click_card(i)
        time.sleep(0.05)
        val_i = read_card_value(i)
        if val_i is None:
            i += 1
            continue

        remember(i, val_i)

        known = [idx for idx in value_to_indices.get(val_i, []) if idx != i and idx not in matched]

        if known:
            match_idx = known[0]
            click_card(match_idx)
            time.sleep(0.05)
            matched.add(i)
            matched.add(match_idx)
            print(f"  Matched! {i} & {match_idx} ({len(matched)}/{total_cards})")
            time.sleep(0.1)
        else:
            next_card = -1
            for j in range(total_cards):
                if j != i and j not in matched and j not in memory:
                    next_card = j
                    break
            if next_card == -1:
                for j in range(total_cards):
                    if j != i and j not in matched:
                        next_card = j
                        break

            if next_card != -1:
                click_card(next_card)
                time.sleep(0.05)
                val_j = read_card_value(next_card)
                if val_j is not None:
                    remember(next_card, val_j)
                    if val_j == val_i:
                        matched.add(i)
                        matched.add(next_card)
                        print(f"  Matched! {i} & {next_card} ({len(matched)}/{total_cards})")
                        time.sleep(0.1)
                    else:
                        time.sleep(0.3)

        i += 1

    print(f"All {total_cards} cards matched! Game complete!")

    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'You did it')]"))
        )
        print("Victory popup detected!")
    except:
        pass
    time.sleep(2)

    screenshot_path = r"C:\Users\toyew\.gemini\antigravity\brain\a3bbfa4f-c607-4955-8083-752666396ee2\victory_screen_rocky.png"
    driver.save_screenshot(screenshot_path)
    print(f"Screenshot saved to {screenshot_path}")

    print("Keeping browser open for 5 minutes...")
    time.sleep(300)


def main():
    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-extensions")

    driver = webdriver.Chrome(options=options)

    try:
        print("Bot starting as Rocky...")
        driver.get("https://toyan-memory-game.vercel.app/")
        wait = WebDriverWait(driver, 10)

        print("Logging in...")
        login_tab = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[text()='Login']")))
        login_tab.click()
        time.sleep(0.3)

        driver.find_element(By.XPATH, "//input[@placeholder='Enter username']").send_keys("Rocky")
        driver.find_element(By.XPATH, "//input[@placeholder='Enter password']").send_keys("012345")
        driver.find_element(By.XPATH, "//button[@type='submit']").click()

        strt_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[text()='Start Game']")))
        print("Starting Solo Game...")
        strt_btn.click()

        play_game(driver, wait)

    except Exception as e:
        print(f"Error occurred: {e}")
        import traceback
        traceback.print_exc()
    finally:
        driver.quit()


if __name__ == "__main__":
    os.environ['WDM_LOCAL'] = '1'
    main()
