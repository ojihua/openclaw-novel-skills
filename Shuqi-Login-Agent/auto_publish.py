#!/usr/bin/env python3
"""
书旗小说自动发布 - 全自动版本
"""
import os
import sys
import time
from pathlib import Path
from datetime import datetime

os.environ['DISPLAY'] = ':1'

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("❌ Playwright未安装")
    sys.exit(1)

USERNAME = "15867209881"
PASSWORD = "Lj164599"
BOOK_ID = "651812"
CHAPTER_FILE = Path("/app/working/workspaces/default/skills/shuqi-cli/chapter_001.txt")

def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}", flush=True)

def main():
    log("="*60)
    log("书旗小说自动发布")
    log("="*60)
    
    # 读取章节
    if not CHAPTER_FILE.exists():
        log("❌ 章节文件不存在")
        return False
    
    content = CHAPTER_FILE.read_text(encoding='utf-8')
    lines = content.split('\n')
    title = "天机阁传人"
    for line in lines[:5]:
        if '第' in line and '章' in line:
            title = line.strip().replace('第1章', '').replace('第一章', '').strip()
            break
    body = '\n'.join(lines[5:] if len(lines) > 5 else lines).strip()
    
    log(f"标题: 第1章 {title}")
    log(f"内容: {len(body)} 字符")
    
    with sync_playwright() as p:
        log("启动浏览器...")
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(viewport={'width': 1280, 'height': 800})
        page = context.new_page()
        
        # 1. 访问作者后台
        log("访问作者后台...")
        page.goto("https://write.shuqi.com/author", wait_until='networkidle')
        time.sleep(3)
        
        # 2. 检查是否需要登录
        if 'login' in page.url.lower():
            log("需要登录，开始自动登录...")
            
            # 访问登录页
            page.goto("https://write.shuqi.com/login", wait_until='networkidle')
            time.sleep(3)
            
            # 填写表单
            log("填写手机号...")
            page.fill("input[type='tel']", USERNAME)
            time.sleep(0.5)
            
            log("填写密码...")
            page.fill("input[type='password']", PASSWORD)
            time.sleep(0.5)
            
            log("勾选协议...")
            try:
                page.check("input[type='checkbox']")
            except:
                pass
            time.sleep(0.5)
            
            log("点击登录...")
            page.click("button:has-text('登录')")
            time.sleep(8)
            
            log(f"登录后URL: {page.url}")
            
            if 'login' in page.url.lower():
                log("❌ 登录失败")
                page.screenshot(path='/app/data/screenshots/login_fail.png')
                browser.close()
                return False
            
            log("✅ 登录成功")
        
        # 3. 访问章节创建页面
        log("访问章节创建页面...")
        page.goto(f"https://write.shuqi.com/bookEdit/{BOOK_ID}?type=chapterCreate", 
                 wait_until='networkidle')
        time.sleep(3)
        
        if 'login' in page.url.lower():
            log("❌ 会话过期")
            browser.close()
            return False
        
        log(f"当前URL: {page.url}")
        page.screenshot(path='/app/data/screenshots/create_page.png')
        
        # 4. 填写标题
        log("填写标题...")
        try:
            page.fill("input[name='title']", f"第1章 {title}")
            log("✅ 标题已填写")
        except Exception as e:
            log(f"⚠️ 标题填写失败: {e}")
        
        time.sleep(1)
        
        # 5. 填写内容
        log("填写内容...")
        try:
            page.fill("textarea[name='content']", body)
            log("✅ 内容已填写")
        except Exception as e:
            log(f"⚠️ 内容填写失败: {e}")
        
        time.sleep(2)
        
        page.screenshot(path='/app/data/screenshots/filled.png')
        
        # 6. 点击发布
        log("点击发布...")
        try:
            page.click("button:has-text('发布')")
            log("✅ 已点击发布")
        except Exception as e:
            log(f"⚠️ 发布按钮点击失败: {e}")
        
        time.sleep(5)
        
        page.screenshot(path='/app/data/screenshots/result.png')
        
        # 7. 检查是否成功
        current_url = page.url
        page_content = page.content()
        
        log(f"最终URL: {current_url}")
        
        if 'success' in current_url.lower() or '成功' in page_content:
            log("🎉 发布成功！")
            browser.close()
            return True
        else:
            log("⚠️ 请检查截图确认结果")
            browser.close()
            return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
