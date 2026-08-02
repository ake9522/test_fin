import requests
import urllib3

# ปิดการแจ้งเตือน Insecure Request
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def test_api_with_session():
    # สร้าง Session เพื่อช่วยเก็บบันทึก Cookie อัตโนมัติเหมือนเบราว์เซอร์จริง
    session = requests.Session()
    
    # กำหนด Header พื้นฐานเสมือนใช้งานผ่าน Google Chrome บน Windows
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
        'Accept-Language': 'th-TH,th;q=0.9,en-US;q=0.8,en;q=0.7',
        'Referer': 'https://www.finnomena.com/fund/list'
    }
    
    print("--- Step 1: Visiting main page to get cookies/session ---")
    try:
        # เข้าหน้าเว็บหลักก่อน เพื่อให้ Cloudflare/WAF แจก Cookie ให้ Session นี้
        main_page_url = "https://www.finnomena.com/fund/list"
        response_main = session.get(main_page_url, headers=headers, timeout=15, verify=False)
        print(f"Main Page Status Code: {response_main.status_code}")
        print(f"Cookies received: {dict(session.cookies)}")
    except Exception as e:
        print(f"🔥 Failed to load main page: {e}")
        return

    print("-" * 30)

    # ปรับ Header ให้เหมาะกับการยิงขอข้อมูล JSON API ในขั้นตอนถัดไป
    api_headers = {
        'User-Agent': headers['User-Agent'],
        'Accept': 'application/json, text/plain, */*',
        'Referer': 'https://www.finnomena.com/fund/list',
        'X-Requested-With': 'XMLHttpRequest'
    }

    print("--- Step 2: Requesting API with Session & Cookies ---")
    api_url = "https://www.finnomena.com/fn3/api/fund/public/list/"
    
    try:
        # ใช้ session เดิมที่ติด Cookie มาแล้วยิงไปที่ API
        response = session.get(api_url, headers=api_headers, timeout=15, verify=False)
        print(f"API Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ Success: Connection established and bypassed WAF!")
            print(f"Snippet: {response.text[:150]}")
        elif response.status_code == 403:
            print("❌ Error 403: Still blocked by WAF / Cloudflare.")
        else:
            print(f"❓ Status: {response.status_code}")
            print(f"Snippet: {response.text[:100]}")
            
    except Exception as e:
        print(f"🔥 Connection Failed: {e}")
    print("-" * 30)

if __name__ == "__main__":
    test_api_with_session()
