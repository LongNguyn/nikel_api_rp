from flask import Flask, jsonify
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup

app = Flask(__name__)

@app.route("/nickel")
def get_nickel():
    options = Options()
    # options.add_argument("--headless")  # tắt để test
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-blink-features=AutomationControlled")

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)

    # 🔥 chống detect
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

    driver.get("https://vn.investing.com/commodities/nickel-historical-data")

    # ✅ đợi table load scscsc
    wait = WebDriverWait(driver, 15)
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "table tbody tr")))

    soup = BeautifulSoup(driver.page_source, "html.parser")
    driver.quit()

    rows = soup.select("table tbody tr")

    result = []

    for row in rows:
        cols = [c.text.strip() for c in row.find_all("td")]
        if len(cols) >= 6:
            result.append({
                "date": cols[0],
                "last": cols[1],
                "open": cols[2],
                "high": cols[3],
                "low": cols[4],
                "volume": cols[5],
                "change": cols[6] if len(cols) > 6 else ""
            })

    return jsonify(result)

if __name__ == "__main__":
    app.run(debug=True)