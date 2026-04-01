
#!/usr/bin/env python3
"""
七猫小说章节浏览器发布脚本
使用Playwright自动发布章节
"""

import json
import pickle
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

# 配置
COOKIES_FILE = Path(".qimao_cookies.pkl")
CHAPTERS_DIR = Path("/app/working/workspaces/default/active_skills/Novel-Writer-System/output/generated_chapters")

def load_cookies():
    """加载cookies"""
    if COOKIES_FILE.exists():
        with open(COOKIES_FILE, 'rb') as f:
            return pickle.load(f)
    return None

def publish_chapters():
    """发布章节"""
    cookies = load_cookies()
    if not cookies:
        print("❌ Cookies不存在，请先登录")
        return
    
    with sync_playwright() as p:
        # 启动浏览器
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        
        # 添加cookies
        for cookie in cookies:
            context.add_cookies([cookie])
        
        page = context.new_page()
        
        # 访问七猫作者平台
        print("正在访问七猫作者平台...")
        page.goto("https://zuozhe.qimao.com/")
        time.sleep(3)
        
        # 检查是否已登录
        if "登录" in page.content() or "login" in page.url:
            print("❌ 登录已过期，需要重新登录")
            browser.close()
            return
        
        print("✅ 登录状态有效")
        
        # 找到《天机秘录》作品
        print("正在查找作品《天机秘录》...")
        page.wait_for_selector("text=天机秘录", timeout=10000)
        page.click("text=天机秘录")
        time.sleep(2)
        
        # 发布第5-10章
        chapters_to_publish = [
            (5, "奇门遁甲"),
            (6, "六爻占卜"),
            (7, "梅花易数"),
            (8, "风水堪舆"),
            (9, "称骨算命"),
            (10, "逆天阁现")
        ]
        
        for ch_num, ch_title in chapters_to_publish:
            print(f"\n正在发布第{ch_num}章《{ch_title}》...")
            
            # 读取章节内容
            ch_file = CHAPTERS_DIR / f"chapter_{ch_num:03d}.txt"
            with open(ch_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 点击新建章节
            page.click("text=新建章节")
            time.sleep(2)
            
            # 填写章节标题
            page.fill("input[placeholder*='章节标题']", f"第{ch_num}章 {ch_title}")
            
            # 填写章节内容
            page.fill("textarea[placeholder*='章节内容']", content)
            
            # 点击发布
            page.click("text=发布")
            time.sleep(3)
            
            print(f"✅ 第{ch_num}章发布成功！")
        
        print("\n" + "="*60)
        print("🎉 第5-10章发布完成！")
        print("="*60)
        
        # 保持浏览器打开
        input("按回车键关闭浏览器...")
        browser.close()

if __name__ == "__main__":
    publish_chapters()
