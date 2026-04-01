#!/usr/bin/env python3
"""
检查七猫作者后台作品列表
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from login import load_cookies
from playwright.sync_api import sync_playwright


def main():
    print("="*60)
    print("检查七猫作者后台作品")
    print("="*60)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(viewport={'width': 1920, 'height': 1080})
        
        cookies = load_cookies()
        if cookies:
            context.add_cookies(cookies)
            print(f"已加载Cookies ({len(cookies)}个)")
        
        page = context.new_page()
        
        # 访问七猫
        print("\n访问七猫...")
        page.goto("https://www.qimao.com")
        time.sleep(3)
        
        # 访问作者后台
        print("访问作者后台...")
        page.goto("https://www.qimao.com/author")
        time.sleep(5)
        
        print(f"当前URL: {page.url}")
        
        # 截图
        page.screenshot(path="works_list.png", full_page=True)
        print("已保存截图: works_list.png")
        
        # 获取页面文本
        text = page.inner_text("body")
        print("\n页面内容预览:")
        print(text[:1000])
        
        browser.close()
    
    print("\n" + "="*60)
    print("检查完成")
    print("="*60)


if __name__ == "__main__":
    main()
