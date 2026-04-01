#!/usr/bin/env python3
"""
七猫验证码处理 - 手动辅助方案
显示浏览器让用户手动完成验证码
然后自动继续
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from login import load_cookies
from playwright.sync_api import sync_playwright


def main():
    print("="*60)
    print("七猫验证码处理")
    print("="*60)
    print("\n请在浏览器中手动完成滑动验证码")
    print("完成后按回车键继续...")
    print()
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(viewport={'width': 1920, 'height': 1080})
        
        cookies = load_cookies()
        if cookies:
            context.add_cookies(cookies)
            print(f"已加载Cookies ({len(cookies)}个)")
        
        page = context.new_page()
        
        # 访问七猫
        print("打开七猫...")
        page.goto("https://www.qimao.com")
        time.sleep(2)
        
        # 访问作者后台
        print("打开作者后台...")
        page.goto("https://www.qimao.com/author")
        
        print("\n" + "="*60)
        print("请手动完成滑动验证码")
        print("="*60)
        input("\n完成后按回车键继续...")
        
        print(f"\n当前URL: {page.url}")
        
        # 截图
        page.screenshot(path="after_captcha.png", full_page=True)
        print("已保存截图: after_captcha.png")
        
        # 获取页面内容
        text = page.inner_text("body")
        print("\n页面内容:")
        print("-"*60)
        print(text[:1000])
        print("-"*60)
        
        browser.close()
    
    print("\n" + "="*60)
    print("完成")
    print("="*60)


if __name__ == "__main__":
    main()
