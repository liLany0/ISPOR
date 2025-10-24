from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import time

# === SETUP SELENIUM DRIVER ===
options = Options()
options.add_argument("--headless")  # run without opening a browser window
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

# === VARIABLES ===
base_url = "https://www.ispor.org/heor-resources/presentations-database/results?resultsPage={}&sort=lastmodified&sortdir=desc"
titles, links, metas = [], [], []

# === SCRAPE LOOP ===
for page in range(1, 10):
    url = base_url.format(page)
    print(f"Scraping page {page} -> {url}")
    driver.get(url)
    time.sleep(2)  # wait for page to load

    results = driver.find_elements(By.CSS_SELECTOR, "div.mg-search-result__body")
    if not results:
        print(f"No results on page {page}, stopping.")
        break

    for result in results:
        try:
            title_elem = result.find_element(By.CSS_SELECTOR, "div.mg-search-result__title a")
            title = title_elem.text.strip()
            href = title_elem.get_attribute("href")
        except:
            title, href = "", ""

        try:
            meta_elem = result.find_element(By.CSS_SELECTOR, "div.presentation-search__meta span")
            meta = meta_elem.text.strip()
        except:
            meta = ""

        if title and href:
            titles.append(title)
            links.append(href)
            metas.append(meta)

# === SAVE TO EXCEL ===
df = pd.DataFrame({
    "Title": titles,
    "URL": links,
    "Meta": metas
})
df.to_excel("ISPOR.xlsx", index=False)
print("✅ Data saved to ISPOR.xlsx")

driver.quit()
