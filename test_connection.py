import requests
import urllib3

# ปิดการแจ้งเตือน Insecure Request
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def test_api(name, url, headers=None):
    print(f"--- Testing: {name} ---")
    try:
        response = requests.get(url, headers=headers, timeout=15, verify=False)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print("✅ Success: Connection established!")
            # ลองพิมพ์ข้อมูลออกมาดูสั้นๆ
            print(f"Snippet: {response.text[:100]}")
        elif response.status_code == 403:
            print("❌ Error 403: Forbidden (IP Blocked or WAF detected)")
        else:
            print(f"❓ Status: {response.status_code}")
    except Exception as e:
        print(f"🔥 Connection Failed: {e}")
    print("-" * 30)

url = "https://www.finnomena.com/fn3/api/fund/public/list/"

# Test 1: No Headers (เหมือนบอททั่วไป)
test_api("Standard Request (No Headers)", url)

# Test 2: With Browser Headers (หลอกว่าเป็น Chrome)
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
    'Accept': 'application/json, text/plain, */*',
    'Referer': 'https://www.finnomena.com/fund/list'
}
test_api("Request with Browser Headers", url, headers=headers)
