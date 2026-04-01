#!/usr/bin/env python3
"""
简单测试 - 验证Cookies登录
"""

import pickle
from pathlib import Path
from playwright.sync_api import sync_playwright

def main():
    print("=" * 50)
    print("简单Cookies登录测试")
    print("=" * 50)
    
    # 加载Cookies
    with open(".qimao_cookies.pkl", 'rb') as f:
        cookies = pickle.load(f)
    
    print(f"\nCookies数量: {len(cookies)}")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        context.add_cookies(cookies)
        
        page = context.new_page()
        print("\n访问七猫作者后台...")
        page.goto("https://zuozhe.qimao.com/")
        
        # 等待页面加载
        import time
        time.sleep(5)
        
        url = page.url
        content = page.content()
        
        print(f"\n当前URL: {url}")
        
        if "login" in url:
            print("❌ 需要重新登录")
        else:
            print("✅ 已登录！")
            print("\n页面特征:")
            if "作品管理" in content:
                print("  - 作品管理 ✓")
            if "新建章节" in content:
                print("  - 新建章节 ✓")
            if "天机秘录" in content:
                print("  - 天机秘录 ✓")
        
        input("\n按回车关闭...")
        browser.close()

if __name__ == "__main__":
    main()
