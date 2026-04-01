#!/usr/bin/env python3
"""
测试脚本 - 带截图验证
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from login import load_cookies
from playwright.sync_api import sync_playwright


def main():
    print("="*60)
    print("测试混合自动化 - 带截图")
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
        
        # 截图
        page.screenshot(path="test_step1_open.png", full_page=True)
        print("已截图: test_step1_open.png")
        
        # 检查是否有验证码
        content = page.content().lower()
        if "verify" in content or "captcha" in content:
            print("\n检测到验证码，请手动完成...")
            print("完成后按回车键继续...")
            input()
            
            # 再次截图
            page.screenshot(path="test_step2_captcha_done.png", full_page=True)
            print("已截图: test_step2_captcha_done.png")
        
        # 访问作者后台
        print("\n访问作者后台...")
        page.goto("https://www.qimao.com/author")
        time.sleep(5)
        
        # 截图
        page.screenshot(path="test_step3_author.png", full_page=True)
        print("已截图: test_step3_author.png")
        
        print(f"\n当前URL: {page.url}")
        
        # 检查是否登录
        if "login" not in page.url.lower():
            print("✅ 已登录")
            
            # 查找作品
            try:
                page.click("text=天机秘录", timeout=5000)
                print("✅ 找到作品《天机秘录》")
                time.sleep(3)
                
                page.screenshot(path="test_step4_work.png", full_page=True)
                print("已截图: test_step4_work.png")
                
                # 点击新建章节
                page.click("button:has-text('新建章节')", timeout=10000)
                time.sleep(3)
                
                page.screenshot(path="test_step5_new_chapter.png", full_page=True)
                print("已截图: test_step5_new_chapter.png")
                
                print("\n✅ 测试成功！可以填写标题和内容了")
                
            except Exception as e:
                print(f"⚠️ 操作失败: {e}")
        else:
            print("❌ 未登录")
        
        browser.close()
    
    print("\n" + "="*60)
    print("测试完成")
    print("="*60)


if __name__ == "__main__":
    main()
