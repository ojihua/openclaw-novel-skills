#!/usr/bin/env python3
"""
七猫小说混合自动化发布Agent
自动登录 + 自动处理内容 + 验证码人工辅助

流程:
1. 自动打开浏览器
2. 自动登录
3. 遇到验证码 -> 暂停等待人工完成
4. 人工完成后按回车继续
5. 自动填写标题和内容
6. 自动发布

使用方法:
    python hybrid_publisher.py -c 1      # 发布第1章
    python hybrid_publisher.py -r 1-10   # 批量发布
"""

import os
import sys
import time
import random
from pathlib import Path
from datetime import datetime
from threading import Thread
import threading

sys.path.insert(0, str(Path(__file__).parent))

from login import load_cookies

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


class HybridPublisher:
    """混合自动化发布Agent"""
    
    def __init__(self):
        self.browser = None
        self.page = None
        self.captcha_solved = threading.Event()
        
    def __enter__(self):
        from playwright.sync_api import sync_playwright
        self.playwright = sync_playwright().start()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.browser:
            self.browser.close()
        self.playwright.stop()
    
    def launch(self, headless=False):
        """启动浏览器"""
        log("启动浏览器...")
        self.browser = self.playwright.chromium.launch(
            headless=headless,
            args=['--disable-blink-features=AutomationControlled']
        )
        context = self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        cookies = load_cookies()
        if cookies:
            context.add_cookies(cookies)
            log(f"已加载Cookies ({len(cookies)}个)")
        self.page = context.new_page()
    
    def wait_for_captcha(self, timeout=300):
        """等待验证码完成"""
        log("\n" + "="*60)
        log("【需要人工干预】")
        log("请在浏览器中完成滑动验证码")
        log("完成后在此窗口按回车键继续...")
        log("="*60 + "\n")
        
        try:
            input()
            log("✅ 验证码已完成")
            return True
        except KeyboardInterrupt:
            log("⚠️ 用户中断")
            return False
    
    def check_and_handle_captcha(self):
        """检查并处理验证码"""
        content = self.page.content().lower()
        if "verify" in content or "captcha" in content or "slide" in content:
            log("检测到验证码")
            return self.wait_for_captcha()
        return True
    
    def input_content_strategies(self, content):
        """多种策略输入内容"""
        
        # 策略1: 使用execCommand
        log("尝试策略1: execCommand...")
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
            
            editor_text = self.page.locator("div.ql-editor").first.text_content()
            if editor_text and len(editor_text) > 100:
                log("✅ 策略1成功")
                return True
        except Exception as e:
            log(f"策略1失败: {e}")
        
        # 策略2: 直接设置innerHTML
        log("尝试策略2: innerHTML...")
        try:
            html = '<p>' + content.replace('\n', '</p><p>') + '</p>'
            self.page.evaluate("""
                (html) => {
                    var editor = document.querySelector('div.ql-editor');
                    if (!editor) return false;
                    editor.innerHTML = html;
                    editor.dispatchEvent(new Event('input', { bubbles: true }));
                    return true;
                }
            """, html)
            time.sleep(2)
            
            editor_text = self.page.locator("div.ql-editor").first.text_content()
            if editor_text and len(editor_text) > 100:
                log("✅ 策略2成功")
                return True
        except Exception as e:
            log(f"策略2失败: {e}")
        
        # 策略3: 使用Quill API
        log("尝试策略3: Quill API...")
        try:
            self.page.evaluate("""
                (content) => {
                    var editor = document.querySelector('div.ql-editor');
                    if (!editor) return false;
                    var quill = editor.__quill || editor.quill;
                    if (quill && quill.setText) {
                        quill.setText(content);
                        return true;
                    }
                    return false;
                }
            """, content)
            time.sleep(2)
            
            editor_text = self.page.locator("div.ql-editor").first.text_content()
            if editor_text and len(editor_text) > 100:
                log("✅ 策略3成功")
                return True
        except Exception as e:
            log(f"策略3失败: {e}")
        
        # 策略4: 逐段输入
        log("尝试策略4: 逐段输入...")
        try:
            self.page.click("div.ql-editor")
            time.sleep(0.5)
            
            # 清空
            self.page.keyboard.press("Control+a")
            time.sleep(0.2)
            self.page.keyboard.press("Delete")
            time.sleep(0.3)
            
            # 分段输入
            paragraphs = content.split('\n')
            for i, para in enumerate(paragraphs):
                if not para.strip():
                    continue
                
                self.page.type("div.ql-editor", para, delay=1)
                
                if i < len(paragraphs) - 1:
                    self.page.keyboard.press("Enter")
                    self.page.keyboard.press("Enter")
                
                if (i + 1) % 10 == 0:
                    log(f"已输入 {i+1}/{len(paragraphs)} 段...")
            
            log("✅ 策略4完成")
            return True
        except Exception as e:
            log(f"策略4失败: {e}")
        
        return False
    
    def publish_chapter(self, chapter_num):
        """发布章节"""
        chapter = load_chapter(chapter_num)
        if not chapter:
            log(f"❌ 章节 {chapter_num} 不存在")
            return False
        
        log(f"\n{'='*60}")
        log(f"发布第{chapter_num}章《{chapter['title']}》")
        log(f"{'='*60}")
        
        try:
            # 启动浏览器
            self.launch(headless=False)
            
            # 访问七猫
            log("访问七猫...")
            self.page.goto("https://www.qimao.com")
            time.sleep(3)
            
            # 检查验证码
            if not self.check_and_handle_captcha():
                return False
            
            # 访问作者后台
            log("访问作者后台...")
            self.page.goto("https://www.qimao.com/author")
            time.sleep(5)
            
            # 检查验证码
            if not self.check_and_handle_captcha():
                return False
            
            # 检查登录
            if "login" in self.page.url.lower():
                log("❌ 需要重新登录")
                return False
            
            log("✅ 已登录")
            
            # 查找作品
            try:
                self.page.click("text=天机秘录", timeout=5000)
                log("✅ 找到作品")
            except:
                log("⚠️ 未找到作品《天机秘录》")
                return False
            
            time.sleep(3)
            
            # 新建章节
            log("新建章节...")
            self.page.click("button:has-text('新建章节')", timeout=10000)
            time.sleep(3)
            
            # 填写标题
            log(f"填写标题: {chapter['title']}")
            self.page.locator("input[placeholder*='章节名称']").first.fill(chapter['title'])
            time.sleep(1)
            
            # 输入内容
            if not self.input_content_strategies(chapter['content']):
                log("❌ 内容输入失败")
                return False
            
            time.sleep(2)
            
            # 截图
            self.page.screenshot(path=f"before_save_{chapter_num}.png")
            
            # 保存
            log("保存草稿...")
            self.page.click("button:has-text('存为草稿')", timeout=10000)
            time.sleep(5)
            
            # 截图
            self.page.screenshot(path=f"after_save_{chapter_num}.png")
            
            log(f"✅ 第{chapter_num}章发布完成")
            return True
            
        except Exception as e:
            log(f"❌ 发布失败: {e}")
            import traceback
            traceback.print_exc()
            return False
        finally:
            if self.browser:
                self.browser.close()
                self.browser = None


def main():
    import argparse
    parser = argparse.ArgumentParser(description='七猫小说混合自动化发布Agent')
    parser.add_argument('-c', '--chapter', type=int, help='章节号')
    parser.add_argument('-r', '--range', help='章节范围，如 1-10')
    
    args = parser.parse_args()
    
    print("="*60)
    print("七猫小说混合自动化发布Agent")
    print("="*60)
    print("\n说明:")
    print("- 自动完成登录和内容填写")
    print("- 遇到验证码时需要人工辅助")
    print("- 完成后按回车键继续")
    print()
    
    with HybridPublisher() as publisher:
        if args.chapter:
            publisher.publish_chapter(args.chapter)
        elif args.range:
            start, end = map(int, args.range.split('-'))
            for i in range(start, end + 1):
                publisher.publish_chapter(i)
                if i < end:
                    log(f"等待 5 秒后继续...")
                    time.sleep(5)
        else:
            publisher.publish_chapter(1)


if __name__ == "__main__":
    main()
