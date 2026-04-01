#!/usr/bin/env python3
"""
登录书旗并保存cookies
"""
import os
import sys
import time
import pickle
from pathlib import Path

os.environ['DISPLAY'] = ':1'

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("❌ Playwright未安装")
    sys.exit(1)

USERNAME = "15867209881"
PASSWORD = "Lj164599"
COOKIES_FILE = Path('.shuqi_cookies.pkl')

def main():
    print("="*60)
    print("书旗登录 - 保存Cookies")
    print("="*60)
    
    with sync_playwright() as p:
        print("启动浏览器...")
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(viewport={'width': 1280, 'height': 800})
        page = context.new_page()
        
        print("访问登录页...")
        page.goto("https://write.shuqi.com/login")
        time.sleep(3)
        
        print("填写手机号...")
        page.fill("input[type='tel']", USERNAME)
        time.sleep(0.5)
        
        print("填写密码...")
        page.fill("input[type='password']", PASSWORD)
        time.sleep(0.5)
        
        print("勾选协议...")
        try:
            page.check("input[type='checkbox']")
        except:
            pass
        time.sleep(0.5)
        
        print("点击登录...")
        page.click("button:has-text('登录')")
        time.sleep(8)
        
        print(f"当前URL: {page.url}")
        
        if 'login' not in page.url:
            print("✅ 登录成功！")
            # 保存cookies
            cookies = context.cookies()
            with open(COOKIES_FILE, 'wb') as f:
                pickle.dump(cookies, f)
            print(f"✅ Cookies已保存: {COOKIES_FILE} ({len(cookies)}个)")
            
            # 访问作者后台确认
            page.goto("https://write.shuqi.com/author")
            time.sleep(3)
            print(f"作者后台URL: {page.url}")
            
            if 'login' not in page.url:
                print("✅ 登录状态有效！")
                browser.close()
                return 0
        
        print("❌ 登录失败")
        page.screenshot(path='login_failed.png')
        browser.close()
        return 1

if __name__ == '__main__':
    sys.exit(main())
