import time
import json
import urllib3
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def fetch_finnomena_api_via_selenium():
    options = webdriver.ChromeOptions()
    # ถ้าจะรันบน GitHub Actions ให้เปิดเป็น True (Headless)
    # แต่ถ้าทดสอบบนเครื่องตัวเองแล้วติด 403 ลองเปลี่ยนเป็น False เพื่อดูหน้าจอจริงได้
    options.add_argument("--headless=new") 
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument('--ignore-certificate-errors')
    options.add_argument("--window-size=1920,1080")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    
    try:
        print("🔧 กำลังเปิดเว็บไซต์ Finnomena เพื่อสร้าง Session ผ่าน Selenium...")
        # 1. เข้าหน้าเว็บหลักก่อนเพื่อให้ผ่านด่าน Cloudflare และได้ Cookies/Session ที่ถูกต้อง
        driver.get("https://www.finnomena.com/fund/list")
        time.sleep(5) # รอให้หน้าเว็บโหลดและผ่านด่าน WAF สมบูรณ์
        
        print("📥 กำลังดึงข้อมูลจาก API Endpoint...")
        # 2. ใช้ JavaScript ของเบราว์เซอร์ในการ fetch ข้อมูล API ออกมาตรงๆ 
        # (วิธีนี้เบราว์เซอร์จะแนบ Cookie และ Header อัตโนมัติ ทำให้ไม่โดนบล็อก 403)
        api_url = "https://www.finnomena.com/fn3/api/fund/public/list/"
        script = f"""
            var callback = arguments[arguments.length - 1];
            fetch("{api_url}")
                .then(response => response.text())
                .then(data => callback(data))
                .catch(err => callback(err.toString()));
        """
        
        # รัน Script ดึง JSON ผ่านเบราว์เซอร์
        json_result = driver.execute_async_script(script)
        
        if json_result and "html" not in json_result[:50].lower():
            print("✅ Success: ดึงข้อมูล API สำเร็จ!")
            data = json.loads(json_result)
            print(f"จำนวนกองทุนที่ดึงได้: {len(data.get('data', []))}")
            # สามารถนำ data ไปแปลงเป็น DataFrame หรือบันทึกไฟล์ต่อได้ที่นี่
        else:
            print("❌ ไม่สามารถดึงข้อมูล JSON ได้ (อาจจะยังติดหน้า Block)")
            print(f"Snippet: {json_result[:150]}")
            
    except Exception as e:
        print(f"🔥 เกิดข้อผิดพลาด: {e}")
    finally:
        driver.quit()
        print("♻️ ปิดเบราว์เซอร์เรียบร้อย")

if __name__ == "__main__":
    fetch_finnomena_api_via_selenium()
