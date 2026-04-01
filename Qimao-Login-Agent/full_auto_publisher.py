#!/usr/bin/env python3
"""
七猫小说完全自动化发布Agent
包含自动验证码处理 + 内容发布
无需任何人工干预
"""

import os
import sys
import time
import random
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

from login import load_cookies
from slider_solver import solve_captcha

CHAPTERS_DIR = Path("/app/working/workspaces/default/active_skills/Novel-Writer-System/output/generated_chapters")


def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")


def load_chapter(chapter_num):
    chapter_file = CHAPTERS_DIR / f"chapter_{chapter_num:03d}.txt"
    if not chapter_file.exists():
        chapter_file = CHAPTERS_DIR / f"chapter_{chapter_num}.txt"
    
    if chapter_file.exists():
        with open(chapter_file, 'r', encoding='utf-8') as f:
            content = f.read()
        lines = content.split('\n')
        title = None
        for line in lines:
            if line.startswith('#') or line.startswith('第'):
                title = line.strip('# ').strip()
                break
        if not title:
            title = f"第{chapter_num}章"
        body = '\n'.join(lines[1:]) if title else content
        return {'title': title, 'content': body}
    return None


class FullAutoPublisher:
    def __init__(self):
        self.browser = None
        self.page = None
        
    def __enter__(self):
        from playwright.sync_api import sync_playwright
        self.playwright = sync_playwright().start()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.browser:
            self.browser.close()
        self.playwright.stop()
    
    def launch(self):
        log("启动浏览器...")
        self.browser = self.playwright.chromium.launch(
            headless=False,
            args=['--disable-blink-features=AutomationControlled']
        )
        context = self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        cookies = load_cookies()
        if cookies:
            context.add_cookies(cookies)
        self.page = context.new_page()
    
    def handle_captcha(self):
        """处理验证码"""
        log("检查验证码...")
        try:
            if "verify" in self.page.content().lower() or self.page.locator(".slider-btn").count() > 0:
                log("检测到验证码，自动处理...")
                solve_captcha(self.page)
                time.sleep(3)
                return True
        except Exception as e:
            log(f"验证码处理异常: {e}")
        return False
    
    def input_content(self, content):
        """输入内容"""
        log(f"输入内容: {len(content)} 字符")
        
        # 策略1: execCommand
        try:
            self.page.evaluate("""
                (content) => {
                    var editor = document.querySelector('div.ql-editor');
                    if (!editor) return false;
                    editor.focus();
                    document.execCommand('selectAll', false, null);
                    document.execCommand('delete', false, null);
                    document.execCommand('insertText', false, content);
                    return true;
                }
            """, content)
            time.sleep(2)
            
            text = self.page.locator("div.ql-editor").first.text_content()
            if text and len(text) > 100:
                log("✅ 内容输入成功")
                return True
        except Exception as e:
            log(f"输入失败: {e}")
        
        return False
    
    def publish(self, chapter_num):
        chapter = load_chapter(chapter_num)
        if not chapter:
            log(f"❌ 章节 {chapter_num} 不存在")
            return False
        
        log(f"\n{'='*60}")
        log(f"发布第{chapter_num}章《{chapter['title']}》")
        log(f"{'='*60}")
        
        try:
            self.launch()
            
            # 访问七猫
            log("访问七猫...")
            self.page.goto("https://www.qimao.com")
            time.sleep(3)
            
            # 处理验证码
            self.handle_captcha()
            
            # 访问作者后台
            log("访问作者后台...")
            self.page.goto("https://www.qimao.com/author")
            time.sleep(5)
            
            # 处理验证码
            self.handle_captcha()
            
            # 检查登录
            if "login" in self.page.url.lower():
                log("❌ 需要登录")
                return False
            
            log("✅ 已登录")
            
            # 查找作品
            try:
                self.page.click("text=天机秘录", timeout=5000)
                log("✅ 找到作品")
            except:
                log("⚠️ 未找到作品")
                return False
            
            time.sleep(3)
            
            # 新建章节
            log("新建章节...")
            self.page.click("button:has-text('新建章节')", timeout=10000)
            time.sleep(3)
            
            # 填写标题
            log(f"标题: {chapter['title']}")
            self.page.locator("input[placeholder*='章节名称']").first.fill(chapter['title'])
            time.sleep(1)
            
            # 输入内容
            if not self.input_content(chapter['content']):
                log("❌ 内容输入失败")
                return False
            
            time.sleep(2)
            self.page.screenshot(path=f"before_save_{chapter_num}.png")
            
            # 保存
            log("保存...")
            self.page.click("button:has-text('存为草稿')", timeout=10000)
            time.sleep(5)
            
            self.page.screenshot(path=f"after_save_{chapter_num}.png")
            log(f"✅ 第{chapter_num}章完成")
            return True
            
        except Exception as e:
            log(f"❌ 失败: {e}")
            return False
        finally:
            if self.browser:
                self.browser.close()


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('-c', '--chapter', type=int, help='章节号')
    parser.add_argument('-r', '--range', help='范围，如 1-10')
    args = parser.parse_args()
    
    with FullAutoPublisher() as pub:
        if args.chapter:
            pub.publish(args.chapter)
        elif args.range:
            start, end = map(int, args.range.split('-'))
            for i in range(start, end + 1):
                pub.publish(i)
                if i < end:
                    time.sleep(10)
        else:
            pub.publish(1)


if __name__ == "__main__":
    main()
