import requests
import urllib3

# ปิดการแจ้งเตือน Insecure Request
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

url = "https://www.finnomena.com/fn3/api/fund/public/list/"

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
    'Accept': 'application/json, text/plain, */*',
    'Referer': 'https://www.finnomena.com/fn3/api/fund/public/list/'
}

try:
    response = requests.get(url, headers=headers, timeout=15, verify=False)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        print("✅ Success: Connection established!")
        print(f"Snippet: {response.text[:150]}")
    else:
        print(f"❌ Error: Status Code {response.status_code}")
except Exception as e:
    print(f"🔥 Connection Failed: {e}")
