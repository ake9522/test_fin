# import json
# import sys
# import time
# import requests

# from selenium import webdriver
# from selenium.webdriver.support.ui import WebDriverWait


# API_URL = "https://www.finnomena.com/fn3/api/fund/public/list/"
# PAGE_URL = "https://www.finnomena.com/fund/list"

# HEADERS = {
#     "Accept": "application/json, text/plain, */*",
#     "User-Agent": (
#         "Mozilla/5.0 (X11; Linux x86_64) "
#         "AppleWebKit/537.36 (KHTML, like Gecko) "
#         "Chrome/140.0.0.0 Safari/537.36"
#     ),
# }


# def preview(text, length=500):
#     return text[:length].replace("\n", " ").replace("\r", " ")


# def test_direct_request():
#     """ทดสอบ API ตรงๆ เพื่อดู HTTP status ที่แท้จริง"""
#     print("\n=== TEST 1: Direct requests ===")

#     try:
#         response = requests.get(
#             API_URL,
#             headers=HEADERS,
#             timeout=(20, 60),
#             allow_redirects=True,
#         )

#         print(f"Status       : {response.status_code}")
#         print(f"Final URL    : {response.url}")
#         print(f"Content-Type : {response.headers.get('content-type')}")
#         print(f"Server       : {response.headers.get('server')}")
#         print(f"Body size    : {len(response.content):,} bytes")
#         print(f"Body preview : {preview(response.text)}")

#         if response.status_code == 200:
#             try:
#                 data = response.json()
#                 print("Direct request returned valid JSON")
#                 print(f"Top-level type: {type(data).__name__}")
#                 return True, data
#             except ValueError as error:
#                 print(f"Status 200 แต่ไม่ใช่ JSON: {error}")

#         return False, None

#     except requests.RequestException as error:
#         print(f"Direct request error: {type(error).__name__}: {error}")
#         return False, None


# def test_selenium():
#     """ทดสอบผ่าน Chrome พร้อมรายงาน status ของ fetch"""
#     print("\n=== TEST 2: Selenium browser request ===")

#     options = webdriver.ChromeOptions()
#     options.add_argument("--headless=new")
#     options.add_argument("--no-sandbox")
#     options.add_argument("--disable-dev-shm-usage")
#     options.add_argument("--disable-gpu")
#     options.add_argument("--window-size=1920,1080")

#     driver = webdriver.Chrome(options=options)
#     driver.set_page_load_timeout(60)
#     driver.set_script_timeout(90)

#     try:
#         print(f"Opening page: {PAGE_URL}")
#         driver.get(PAGE_URL)

#         WebDriverWait(driver, 30).until(
#             lambda current_driver:
#             current_driver.execute_script(
#                 "return document.readyState"
#             ) == "complete"
#         )

#         time.sleep(3)

#         print(f"Page title : {driver.title}")
#         print(f"Current URL: {driver.current_url}")
#         print(f"Cookies    : {len(driver.get_cookies())}")

#         javascript = """
#             const callback = arguments[arguments.length - 1];
#             const apiUrl = arguments[0];

#             fetch(apiUrl, {
#                 method: "GET",
#                 credentials: "include",
#                 headers: {
#                     "Accept": "application/json, text/plain, */*"
#                 }
#             })
#             .then(async response => {
#                 const body = await response.text();

#                 callback({
#                     fetch_ok: response.ok,
#                     status: response.status,
#                     status_text: response.statusText,
#                     final_url: response.url,
#                     content_type: response.headers.get("content-type"),
#                     body: body
#                 });
#             })
#             .catch(error => {
#                 callback({
#                     fetch_ok: false,
#                     status: null,
#                     error: error.toString(),
#                     body: ""
#                 });
#             });
#         """

#         result = driver.execute_async_script(javascript, API_URL)

#         print(f"Fetch OK     : {result.get('fetch_ok')}")
#         print(f"Status       : {result.get('status')}")
#         print(f"Status text  : {result.get('status_text')}")
#         print(f"Final URL    : {result.get('final_url')}")
#         print(f"Content-Type : {result.get('content_type')}")

#         body = result.get("body", "")
#         print(f"Body size    : {len(body):,} characters")
#         print(f"Body preview : {preview(body)}")

#         if result.get("status") != 200:
#             return False, None

#         try:
#             data = json.loads(body)
#         except json.JSONDecodeError as error:
#             print(f"Response ไม่ใช่ JSON: {error}")
#             return False, None

#         print("Selenium returned valid JSON")
#         print(f"Top-level type: {type(data).__name__}")

#         return True, data

#     except Exception as error:
#         print(f"Selenium error: {type(error).__name__}: {error}")
#         return False, None

#     finally:
#         driver.quit()


# def save_result(data):
#     with open("finnomena_fund_list.json", "w", encoding="utf-8") as file:
#         json.dump(data, file, ensure_ascii=False, indent=2)

#     print("Saved: finnomena_fund_list.json")


# def main():
#     direct_success, direct_data = test_direct_request()

#     if direct_success:
#         save_result(direct_data)
#         print("\nRESULT: Direct requests ใช้งานได้ ไม่จำเป็นต้องใช้ Selenium")
#         return

#     selenium_success, selenium_data = test_selenium()

#     if selenium_success:
#         save_result(selenium_data)
#         print("\nRESULT: Direct request ไม่ผ่าน แต่ Selenium ผ่าน")
#         return

#     print("\nRESULT: ทั้ง Direct request และ Selenium ไม่ผ่าน")
#     sys.exit(1)


# if __name__ == "__main__":
#     main()


# -------------------------------------------------------------------------------------------------------------------


import os
import time
import random
import threading
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests
import pandas as pd

# ==============================================================================
# 1. CONFIG (ตั้งค่าสำหรับ Test บน GitHub)
# ==============================================================================
# แนะนำให้เก็บ API Key ไว้ใน GitHub Secrets ชื่อ SEC_API_KEY
API_KEY = os.getenv("SEC_API_KEY", "9c1c0a5ac4084102af8e1f96d1ab3ade")

HDR = {
    "Cache-Control": "no-cache",
    "Ocp-Apim-Subscription-Key": API_KEY,
}

# โหมดทดสอบ: ดึงแค่ 2 หน้าต่อ Endpoint และไม่เขียนไฟล์ลงดิสก์
DRY_RUN = True
MAX_PAGES = 2          # ตั้งเป็น None เมื่อต้องการรันดึงทั้งหมดจริง
MAX_WORKERS = 2

SEC_REQUEST_DELAY = 0.35
SEC_MAX_RETRIES = 10
SEC_MAX_BACKOFF = 300

# ==============================================================================
# 2. GLOBAL RATE LIMITER & HTTP CLIENT (จาก v6)
# ==============================================================================
SEC_RATE_LOCK = threading.Lock()
SEC_NEXT_REQUEST_AT = 0.0
SEC_COOLDOWN_UNTIL = 0.0

def sec_wait_for_slot(delay=SEC_REQUEST_DELAY):
    global SEC_NEXT_REQUEST_AT
    with SEC_RATE_LOCK:
        now = time.monotonic()
        scheduled = max(now, SEC_NEXT_REQUEST_AT, SEC_COOLDOWN_UNTIL)
        SEC_NEXT_REQUEST_AT = scheduled + delay
    remaining = scheduled - time.monotonic()
    if remaining > 0:
        time.sleep(remaining)

def sec_set_cooldown(wait):
    global SEC_COOLDOWN_UNTIL, SEC_NEXT_REQUEST_AT
    with SEC_RATE_LOCK:
        SEC_COOLDOWN_UNTIL = max(SEC_COOLDOWN_UNTIL, time.monotonic() + wait)
        SEC_NEXT_REQUEST_AT = max(SEC_NEXT_REQUEST_AT, SEC_COOLDOWN_UNTIL)

def sec_get_json(session, url, params, page):
    for attempt in range(SEC_MAX_RETRIES + 1):
        try:
            sec_wait_for_slot()
            response = session.get(url, params=params, timeout=60)
            if response.status_code == 200:
                return response.json()
            if response.status_code not in (429, 500, 502, 503, 504):
                response.raise_for_status()
            if attempt == SEC_MAX_RETRIES:
                raise RuntimeError(f"Page {page}: HTTP {response.status_code}, retries exhausted")

            retry_after = response.headers.get("Retry-After")
            wait = None
            if retry_after:
                try:
                    wait = max(0, float(retry_after))
                except ValueError:
                    try:
                        dt = parsedate_to_datetime(retry_after)
                        wait = max(0, (dt - datetime.now(timezone.utc)).total_seconds())
                    except (ValueError, TypeError, OverflowError):
                        pass
            if wait is None:
                wait = min(1.5 * (2 ** attempt), SEC_MAX_BACKOFF) + random.uniform(0, 1)
            if response.status_code == 429:
                sec_set_cooldown(wait)
            print(f"[RETRY] {url.split('/')[-1]} p.{page}: HTTP {response.status_code}, wait {wait:.1f}s")
        except (requests.Timeout, requests.ConnectionError) as exc:
            if attempt == SEC_MAX_RETRIES:
                raise
            wait = min(1.5 * (2 ** attempt), SEC_MAX_BACKOFF) + random.uniform(0, 1)
            print(f"[RETRY] {url.split('/')[-1]} p.{page}: {type(exc).__name__}, wait {wait:.1f}s")
        time.sleep(wait)
    raise RuntimeError(f"Page {page}: retries exhausted")

def sec_fetch_test(url, *, page_size=100, latest=False, max_pages=MAX_PAGES):
    base_params = {"page_size": page_size}
    if latest:
        base_params["latest"] = "true"

    cursor, page = None, 1
    records = []
    seen_cursors = set()

    session = requests.Session()
    session.headers.update(HDR)
    try:
        while True:
            params = dict(base_params)
            if cursor:
                params["next_cursor"] = cursor

            data = sec_get_json(session, url, params, page)
            items = data.get("items", [])
            if not isinstance(items, list):
                raise ValueError(f"Page {page}: items is not a list")

            records.extend(items)
            next_cursor = data.get("next_cursor")

            if not next_cursor or (max_pages and page >= max_pages):
                break
            if next_cursor == cursor or next_cursor in seen_cursors:
                raise RuntimeError(f"Repeated next_cursor on page {page}")

            seen_cursors.add(next_cursor)
            cursor = next_cursor
            page += 1
    finally:
        session.close()

    return pd.json_normalize(records)

# ==============================================================================
# 3. DEDUPLICATION HELPER (สำหรับงาน _lasted 08-19)
# ==============================================================================
def filter_latest(df, subset_cols, date_col="start_date", date_format=None, use_upd_date=True):
    if df.empty:
        return df
    df = df.copy()
    if date_format:
        df["_start_dt"] = pd.to_datetime(df[date_col].astype(str), format=date_format, errors="coerce")
    else:
        df["_start_dt"] = pd.to_datetime(df[date_col], errors="coerce")

    if use_upd_date and "last_upd_date" in df.columns:
        df["_upd_dt"] = pd.to_datetime(df["last_upd_date"], errors="coerce")
        sort_cols, asc = ["_start_dt", "_upd_dt"], [False, False]
        drop_cols = ["_start_dt", "_upd_dt"]
    else:
        sort_cols, asc = ["_start_dt"], [False]
        drop_cols = ["_start_dt"]

    df = (
        df.sort_values(by=sort_cols, ascending=asc, kind="stable")
        .drop_duplicates(subset=subset_cols, keep="first")
        .drop(columns=drop_cols)
        .sort_values(by=subset_cols)
        .reset_index(drop=True)
    )
    return df

# ==============================================================================
# 4. JOB DEFINITIONS (01-07, 20-21 เต็ม | 08-19 เฉพาะ lasted)
# ==============================================================================
def run_job(name, url, latest_param=False, dedup_cfg=None):
    df = sec_fetch_test(url, latest=latest_param)
    raw_count = len(df)
    if dedup_cfg:
        df = filter_latest(df, **dedup_cfg)
    final_count = len(df)

    if DRY_RUN:
        # ทดสอบแปลงเป็น CSV ใน RAM (ไม่เขียนไฟล์ลงเครื่อง) เพื่อเช็ก encoding/schema
        _ = df.to_csv(index=False, encoding="utf-8-sig")
    return name, raw_count, final_count, list(df.columns[:4])

JOBS = [
    # --- 01-07: ดึงปกติทั้งหมด ---
    ("01_amc_company.csv", "https://api.sec.or.th/v2/fund/general-info/amcs", False, None),
    ("02_amc_all_fund.csv", "https://api.sec.or.th/v2/fund/general-info/profiles", False, None),
    ("03_specifications.csv", "https://api.sec.or.th/v2/fund/general-info/specifications", False, None),
    ("04_mutual_fund_fees.csv", "https://api.sec.or.th/v2/fund/general-info/mutual-fund-fees", False, None),
    ("05_involve_parties.csv", "https://api.sec.or.th/v2/fund/general-info/involve-parties", False, None),
    ("06_urls.csv", "https://api.sec.or.th/v2/fund/factsheet/urls", False, None),
    ("07_ipos.csv", "https://api.sec.or.th/v2/fund/factsheet/ipos", False, None),

    # --- 08-17: ดึงเฉพาะล่าสุด (latest=True + กรองซ้ำ) ---
    ("08_benchmarks_lasted.csv", "https://api.sec.or.th/v2/fund/factsheet/benchmarks", True,
     {"subset_cols": ["proj_id"]}),
    ("09_subscription_redemption_minimums_lasted.csv", "https://api.sec.or.th/v2/fund/factsheet/subscription-redemption-minimums", True,
     {"subset_cols": ["proj_id", "fund_class_name"]}),
    ("10_subscription_redemption_periods_lasted.csv", "https://api.sec.or.th/v2/fund/factsheet/subscription-redemption-periods", True,
     {"subset_cols": ["proj_id", "fund_class_name", "type"]}),
    ("11_risk_spectrum_lasted.csv", "https://api.sec.or.th/v2/fund/factsheet/risk-spectrum", True,
     {"subset_cols": ["proj_id"]}),
    ("12_statistics_lasted.csv", "https://api.sec.or.th/v2/fund/factsheet/statistics", True,
     {"subset_cols": ["proj_id", "fund_class_name"]}),
    ("13_dividend_policy_lasted.csv", "https://api.sec.or.th/v2/fund/factsheet/dividend-policy", True,
     {"subset_cols": ["proj_id", "fund_class_name"]}),
    ("14_fees_lasted.csv", "https://api.sec.or.th/v2/fund/factsheet/fees", True,
     {"subset_cols": ["proj_id", "fund_class_name", "fee_type_desc"]}),
    ("15_performance_lasted.csv", "https://api.sec.or.th/v2/fund/factsheet/performance", True,
     {"subset_cols": ["proj_id", "fund_class_name", "performance_type_desc", "reference_period"]}),
    ("16_asset_allocation_lasted.csv", "https://api.sec.or.th/v2/fund/factsheet/asset-allocation", True,
     {"subset_cols": ["proj_id", "asset_seq"]}),
    ("17_top5_holdings_lasted.csv", "https://api.sec.or.th/v2/fund/factsheet/top5-holdings", True,
     {"subset_cols": ["proj_id", "asset_seq"]}),

    # --- 18-19: API ไม่รองรับ latest=True -> ดึงปกติแล้วค่อยกรอง ---
    ("18_outstanding_portfolio_lasted.csv", "https://api.sec.or.th/v2/fund/outstanding/portfolio", False,
     {"subset_cols": ["proj_id", "assetliab_id", "isin_code"], "date_col": "as_of_date"}),
    ("19_outstanding_portfolio_asset_type_lasted.csv", "https://api.sec.or.th/v2/fund/outstanding/portfolio-asset-type", False,
     {"subset_cols": ["proj_id", "assetliab_code"], "date_col": "period", "date_format": "%Y%m", "use_upd_date": False}),

    # --- 20-21: ดึงปกติทั้งหมด ---
    ("20_daily_nav.csv", "https://api.sec.or.th/v2/fund/daily-info/nav", False, None),
    ("21_daily_dividend_history.csv", "https://api.sec.or.th/v2/fund/daily-info/dividend-history", False, None),
]

def main():
    start = time.time()
    print(f"=== START TEST (DRY_RUN={DRY_RUN}, MAX_PAGES={MAX_PAGES}, WORKERS={MAX_WORKERS}) ===")
    ok, fail = 0, 0

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        futures = {pool.submit(run_job, *job): job[0] for job in JOBS}
        for future in as_completed(futures):
            name = futures[future]
            try:
                _, raw_cnt, final_cnt, cols = future.result()
                ok += 1
                print(f"[OK] {name:<48} | raw={raw_cnt:>3} -> final={final_cnt:>3} | cols={cols}")
            except Exception as exc:
                fail += 1
                print(f"[ERROR] {name}: {exc}")

    print(f"=== DONE in {time.time() - start:.1f}s | {ok} OK, {fail} FAILED ===")
    if fail > 0:
        raise SystemExit(1)

if __name__ == "__main__":
    main()



