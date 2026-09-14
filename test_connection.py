import json
import sys
import time
import requests

from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait


API_URL = "https://www.finnomena.com/fn3/api/fund/public/list/"
PAGE_URL = "https://www.finnomena.com/fund/list"

HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/140.0.0.0 Safari/537.36"
    ),
}


def preview(text, length=500):
    return text[:length].replace("\n", " ").replace("\r", " ")


def test_direct_request():
    """ทดสอบ API ตรงๆ เพื่อดู HTTP status ที่แท้จริง"""
    print("\n=== TEST 1: Direct requests ===")

    try:
        response = requests.get(
            API_URL,
            headers=HEADERS,
            timeout=(20, 60),
            allow_redirects=True,
        )

        print(f"Status       : {response.status_code}")
        print(f"Final URL    : {response.url}")
        print(f"Content-Type : {response.headers.get('content-type')}")
        print(f"Server       : {response.headers.get('server')}")
        print(f"Body size    : {len(response.content):,} bytes")
        print(f"Body preview : {preview(response.text)}")

        if response.status_code == 200:
            try:
                data = response.json()
                print("Direct request returned valid JSON")
                print(f"Top-level type: {type(data).__name__}")
                return True, data
            except ValueError as error:
                print(f"Status 200 แต่ไม่ใช่ JSON: {error}")

        return False, None

    except requests.RequestException as error:
        print(f"Direct request error: {type(error).__name__}: {error}")
        return False, None


def test_selenium():
    """ทดสอบผ่าน Chrome พร้อมรายงาน status ของ fetch"""
    print("\n=== TEST 2: Selenium browser request ===")

    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")

    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(60)
    driver.set_script_timeout(90)

    try:
        print(f"Opening page: {PAGE_URL}")
        driver.get(PAGE_URL)

        WebDriverWait(driver, 30).until(
            lambda current_driver:
            current_driver.execute_script(
                "return document.readyState"
            ) == "complete"
        )

        time.sleep(3)

        print(f"Page title : {driver.title}")
        print(f"Current URL: {driver.current_url}")
        print(f"Cookies    : {len(driver.get_cookies())}")

        javascript = """
            const callback = arguments[arguments.length - 1];
            const apiUrl = arguments[0];

            fetch(apiUrl, {
                method: "GET",
                credentials: "include",
                headers: {
                    "Accept": "application/json, text/plain, */*"
                }
            })
            .then(async response => {
                const body = await response.text();

                callback({
                    fetch_ok: response.ok,
                    status: response.status,
                    status_text: response.statusText,
                    final_url: response.url,
                    content_type: response.headers.get("content-type"),
                    body: body
                });
            })
            .catch(error => {
                callback({
                    fetch_ok: false,
                    status: null,
                    error: error.toString(),
                    body: ""
                });
            });
        """

        result = driver.execute_async_script(javascript, API_URL)

        print(f"Fetch OK     : {result.get('fetch_ok')}")
        print(f"Status       : {result.get('status')}")
        print(f"Status text  : {result.get('status_text')}")
        print(f"Final URL    : {result.get('final_url')}")
        print(f"Content-Type : {result.get('content_type')}")

        body = result.get("body", "")
        print(f"Body size    : {len(body):,} characters")
        print(f"Body preview : {preview(body)}")

        if result.get("status") != 200:
            return False, None

        try:
            data = json.loads(body)
        except json.JSONDecodeError as error:
            print(f"Response ไม่ใช่ JSON: {error}")
            return False, None

        print("Selenium returned valid JSON")
        print(f"Top-level type: {type(data).__name__}")

        return True, data

    except Exception as error:
        print(f"Selenium error: {type(error).__name__}: {error}")
        return False, None

    finally:
        driver.quit()


def save_result(data):
    with open("finnomena_fund_list.json", "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)

    print("Saved: finnomena_fund_list.json")


def main():
    direct_success, direct_data = test_direct_request()

    if direct_success:
        save_result(direct_data)
        print("\nRESULT: Direct requests ใช้งานได้ ไม่จำเป็นต้องใช้ Selenium")
        return

    selenium_success, selenium_data = test_selenium()

    if selenium_success:
        save_result(selenium_data)
        print("\nRESULT: Direct request ไม่ผ่าน แต่ Selenium ผ่าน")
        return

    print("\nRESULT: ทั้ง Direct request และ Selenium ไม่ผ่าน")
    sys.exit(1)


if __name__ == "__main__":
    main()
