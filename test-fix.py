from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os

os.environ["PATH"] += os.pathsep + "/opt/homebrew/bin"

options = webdriver.ChromeOptions()
options.add_argument('--headless=new')
driver = webdriver.Chrome(options=options)

try:
    print("Navigating to app...")
    driver.get("http://localhost:8000/")
    
    print("Running analysis...")
    driver.execute_script("goStep(3)")
    time.sleep(1)
    
    driver.find_element(By.ID, "inp-role").send_keys("Software Engineer")
    with open("dummy.pdf", "w") as f:
        f.write("dummy pdf content")
    
    driver.find_element(By.ID, "inp-file").send_keys(os.path.abspath("dummy.pdf"))
    
    # 50+ chars
    driver.find_element(By.ID, "inp-jd").send_keys("We need a Software Engineer with Python and SQL experience. We need a Software Engineer with Python and SQL experience.")
    
    time.sleep(1)
    
    btn = driver.find_element(By.ID, "analyze-btn")
    print("Button enabled:", btn.is_enabled())
    btn.click()
    
    # wait for dashboard
    WebDriverWait(driver, 60).until(EC.visibility_of_element_located((By.ID, "dashboard-section")))
    print("Dashboard loaded successfully.")
    
    logs = driver.get_log('browser')
    for log in logs:
        print("BROWSER LOG:", log)
        
    print("Checking roadmap resources...")
    resources = driver.find_elements(By.CLASS_NAME, "resource-card")
    print(f"Found {len(resources)} resource cards.")
    for r in resources[:3]:
        print(" ->", r.get_attribute('outerHTML')[:100])
        
except Exception as e:
    print("EXCEPTION:", str(e))
    logs = driver.get_log('browser')
    for log in logs:
        print("BROWSER LOG:", log)
finally:
    try:
        os.remove('dummy.pdf')
        os.remove('test-fix.py')
    except:
        pass
    driver.quit()
