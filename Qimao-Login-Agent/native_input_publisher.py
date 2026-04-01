#!/usr/bin/env python3
"""
七猫小说原生输入发布Agent
使用Playwright底层协议直接发送输入事件
完全绕过JavaScript层面的检测
"""

import os
import sys
import json
import time
import pickle
import random
from pathlib import Path
from datetime import datetime

# 技能根目录
SKILL_DIR = Path(__file__).parent.resolve()
sys.path.insert(0, str(SKILL_DIR))

from login import load_cookies

# 章节文件目录
CHAPTERS_DIR = Path("/app/working/workspaces/default/active_skills/Novel-Writer-System/output/generated_chapters")


def log(msg):
    """打印日志"""
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")


def load_chapter(chapter_num):
    """加载章节内容"""
    chapter_file = CHAPTERS_DIR / f"chapter_{chapter_num:03d}.txt"
    if not chapter_file.exists():
        chapter_file = CHAPTERS_DIR / f"chapter_{chapter_num}.txt"
    
    if chapter_file.exists():
        with open(chapter_file, 'r', encoding='utf-8') as f:
            content = f.read()
        # 提取标题
        lines = content.split('\n')
        title = None
        for line in lines:
            if line.startswith('#') or line.startswith('第'):
                title = line.strip('# ').strip()
                break
        if not title:
            title = f"第{chapter_num}章"
        
        # 提取正文
        body = '\n'.join(lines[1:]) if title else content
        return {'title': title, 'content': body}
    return None


class NativeInputPublisher:
    """原生输入发布Agent"""
    
    def __init__(self):
        self.browser = None
        self.context = None
        self.page = None
        
    def __enter__(self):
        from playwright.sync_api import sync_playwright
        self.playwright = sync_playwright().start()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.browser:
            self.browser.close()
        self.playwright.stop()
    
    def launch_browser(self, headless=False):
        """启动浏览器"""
        log("启动浏览器...")
        
        self.browser = self.playwright.chromium.launch(
            headless=headless,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-web-security',
            ]
        )
        
        self.context = self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        )
        
        cookies = load_cookies()
        if cookies:
            self.context.add_cookies(cookies)
            log(f"已加载Cookies ({len(cookies)}个)")
        
        self.page = self.context.new_page()
        
        # 注入反检测脚本
        self.page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
            Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3, 4, 5] });
            window.chrome = { runtime: {} };
        """)
    
    def human_like_input(self, selector, text):
        """
        模拟人类输入
        使用page.keyboard直接发送按键事件
        """
        log(f"模拟人类输入: {len(text)} 字符")
        
        # 点击元素获取焦点
        self.page.click(selector)
        time.sleep(0.5)
        
        # 清空现有内容
        self.page.keyboard.press("Control+a")
        time.sleep(0.2)
        self.page.keyboard.press("Delete")
        time.sleep(0.3)
        
        # 分段输入，模拟人类打字节奏
        chunk_size = 50  # 每50字符一段
        for i in range(0, len(text), chunk_size):
            chunk = text[i:i+chunk_size]
            
            # 使用type输入（有随机延迟）
            for char in chunk:
                self.page.keyboard.type(char, delay=random.randint(5, 15))
            
            # 每段暂停（模拟思考）
            time.sleep(random.uniform(0.2, 0.5))
            
            if (i // chunk_size + 1) % 10 == 0:
                log(f"已输入 {min(i + chunk_size, len(text))}/{len(text)} 字符...")
    
    def input_via_insert_text(self, selector, text):
        """
        使用insertText命令
        这个命令在某些编辑器中会被识别为真实输入
        """
        log("使用insertText命令...")
        
        # 点击元素
        self.page.click(selector)
        time.sleep(0.5)
        
        # 清空
        self.page.keyboard.press("Control+a")
        time.sleep(0.2)
        self.page.keyboard.press("Delete")
        time.sleep(0.3)
        
        # 使用JavaScript的insertText
        # 但分段执行，模拟人类行为
        paragraphs = text.split('\n')
        for i, para in enumerate(paragraphs):
            if not para.strip():
                continue
            
            # 使用evaluate执行insertText
            self.page.evaluate("""
                (text) => {
                    document.execCommand('insertText', false, text);
                }
            """, para)
            
            # 段落间换行
            if i < len(paragraphs) - 1:
                self.page.keyboard.press("Enter")
                self.page.keyboard.press("Enter")
            
            time.sleep(0.1)
    
    def input_via_clipboard_with_focus(self, selector, text):
        """
        使用剪贴板+真实焦点
        先让元素获得真实焦点，再粘贴
        """
        log("使用剪贴板+真实焦点...")
        
        try:
            import pyperclip
        except ImportError:
            log("❌ 需要pyperclip: pip install pyperclip")
            return False
        
        # 点击获取焦点
        self.page.click(selector)
        time.sleep(0.5)
        
        # 清空
        self.page.keyboard.press("Control+a")
        time.sleep(0.2)
        self.page.keyboard.press("Delete")
        time.sleep(0.3)
        
        # 分段复制粘贴
        chunk_size = 500
        for i in range(0, len(text), chunk_size):
            chunk = text[i:i+chunk_size]
            pyperclip.copy(chunk)
            
            # 使用键盘快捷键粘贴
            self.page.keyboard.press("Control+v")
            time.sleep(0.5)
            
            if (i // chunk_size + 1) % 5 == 0:
                log(f"已粘贴 {min(i + chunk_size, len(text))}/{len(text)} 字符...")
        
        return True
    
    def input_via_file_upload(self, selector, text):
        """
        使用文件上传方式
        某些编辑器支持拖拽或上传文件
        """
        log("尝试文件上传方式...")
        
        # 创建临时文件
        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write(text)
            temp_file = f.name
        
        try:
            # 尝试文件上传
            file_input = self.page.locator("input[type='file']").first
            if file_input.count() > 0:
                file_input.set_input_files(temp_file)
                log("✅ 文件上传成功")
                return True
            else:
                log("⚠️ 未找到文件上传输入")
                return False
        finally:
            os.unlink(temp_file)
    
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
            self.launch_browser(headless=False)
            
            # 访问作者后台
            log("访问七猫作者后台...")
            self.page.goto("https://author.qimao.com")
            time.sleep(5)
            
            # 检查是否需要登录
            if "login" in self.page.url.lower():
                log("❌ 需要重新登录")
                return False
            
            log("✅ 已自动登录")
            
            # 进入作品管理
            log("进入作品《天机秘录》...")
            self.page.click("text=天机秘录", timeout=10000)
            time.sleep(3)
            
            # 点击新建章节
            log("点击新建章节...")
            self.page.click("button:has-text('新建章节'), text=新建章节", timeout=10000)
            time.sleep(3)
            
            # 填写标题
            log(f"填写标题: {chapter['title']}")
            title_input = self.page.locator("input[placeholder*='章节名称']").first
            title_input.fill(chapter['title'])
            time.sleep(1)
            
            # 尝试多种输入方法
            methods = [
                ("人类模拟输入", self.human_like_input),
                ("剪贴板+焦点", self.input_via_clipboard_with_focus),
                ("insertText", self.input_via_insert_text),
            ]
            
            success = False
            for method_name, method_func in methods:
                log(f"\n尝试方法: {method_name}")
                try:
                    result = method_func("div.ql-editor", chapter['content'])
                    if result is not False:
                        # 等待一下检查是否成功
                        time.sleep(2)
                        # 检查编辑器是否有内容
                        editor_text = self.page.locator("div.ql-editor").first.text_content()
                        if editor_text and len(editor_text) > 100:
                            log(f"✅ {method_name} 成功")
                            success = True
                            break
                        else:
                            log(f"⚠️ {method_name} 可能失败，编辑器内容为空")
                    else:
                        log(f"⚠️ {method_name} 失败")
                except Exception as e:
                    log(f"⚠️ {method_name} 出错: {e}")
            
            if not success:
                log("❌ 所有输入方法都失败")
                return False
            
            # 等待一下
            time.sleep(3)
            
            # 截图
            self.page.screenshot(path=f"before_publish_{chapter_num}.png", full_page=True)
            
            # 点击存为草稿
            log("点击存为草稿...")
            self.page.click("button:has-text('存为草稿'), text=存为草稿", timeout=10000)
            time.sleep(5)
            
            # 截图
            self.page.screenshot(path=f"after_save_{chapter_num}.png", full_page=True)
            
            log(f"✅ 第{chapter_num}章发布流程完成")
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
    parser = argparse.ArgumentParser(description='七猫小说原生输入发布Agent')
    parser.add_argument('--chapter', '-c', type=int, help='章节号')
    parser.add_argument('--range', '-r', help='章节范围，如 1-10')
    
    args = parser.parse_args()
    
    if args.chapter:
        with NativeInputPublisher() as publisher:
            publisher.publish_chapter(args.chapter)
    elif args.range:
        start, end = map(int, args.range.split('-'))
        with NativeInputPublisher() as publisher:
            for i in range(start, end + 1):
                publisher.publish_chapter(i)
                if i < end:
                    log(f"等待 10 秒后继续...")
                    time.sleep(10)
    else:
        with NativeInputPublisher() as publisher:
            publisher.publish_chapter(1)


if __name__ == "__main__":
    main()
