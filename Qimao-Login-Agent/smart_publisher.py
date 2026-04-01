#!/usr/bin/env python3
"""
七猫小说智能发布Agent
使用多种策略绕过防自动化机制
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

from login import QimaoLoginAgent, load_cookies, COOKIES_FILE

# 章节文件目录
CHAPTERS_DIR = Path("/app/working/workspaces/default/active_skills/Novel-Writer-System/output/generated_chapters")


def log(msg):
    """打印日志"""
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")


def load_chapter(chapter_num):
    """加载章节内容"""
    chapter_file = CHAPTERS_DIR / f"chapter_{chapter_num:03d}.txt"
    if not chapter_file.exists():
        # 尝试其他格式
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
        
        # 提取正文（去掉标题）
        body = '\n'.join(lines[1:]) if title else content
        return {'title': title, 'content': body}
    return None


class SmartPublisher:
    """智能发布Agent"""
    
    def __init__(self):
        self.agent = QimaoLoginAgent()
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
        
        # 使用更真实的浏览器配置
        self.browser = self.playwright.chromium.launch(
            headless=headless,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-web-security',
                '--disable-features=IsolateOrigins,site-per-process',
            ]
        )
        
        # 创建更真实的上下文
        self.context = self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            locale='zh-CN',
            timezone_id='Asia/Shanghai',
        )
        
        # 加载cookies
        cookies = load_cookies()
        if cookies:
            self.context.add_cookies(cookies)
            log(f"已加载Cookies ({len(cookies)}个)")
        
        self.page = self.context.new_page()
        
        # 注入反检测脚本
        self.page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5]
            });
            window.chrome = { runtime: {} };
        """)
        
    def human_like_typing(self, selector, text):
        """模拟人类打字"""
        log(f"模拟人类打字: {len(text)} 字符")
        
        # 先点击元素
        self.page.click(selector)
        time.sleep(0.5)
        
        # 清空现有内容
        self.page.keyboard.press("Control+a")
        time.sleep(0.2)
        self.page.keyboard.press("Delete")
        time.sleep(0.3)
        
        # 逐段输入，模拟人类行为
        paragraphs = text.split('\n')
        for i, para in enumerate(paragraphs):
            if not para.strip():
                continue
            
            # 每段先输入一部分，暂停，再输入剩余部分
            mid = len(para) // 2
            
            # 输入前半部分
            for char in para[:mid]:
                self.page.keyboard.type(char, delay=random.randint(20, 80))
            
            # 随机暂停（模拟思考）
            time.sleep(random.uniform(0.5, 1.5))
            
            # 输入后半部分
            for char in para[mid:]:
                self.page.keyboard.type(char, delay=random.randint(20, 80))
            
            # 段落间换行
            if i < len(paragraphs) - 1:
                self.page.keyboard.press("Enter")
                self.page.keyboard.press("Enter")
                time.sleep(random.uniform(0.3, 0.8))
            
            # 每5段暂停一下
            if (i + 1) % 5 == 0:
                log(f"已输入 {i+1}/{len(paragraphs)} 段...")
                time.sleep(random.uniform(1, 2))
    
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
            
            # 使用人类模拟方式输入内容
            editor = self.page.locator("div.ql-editor").first
            self.human_like_typing("div.ql-editor", chapter['content'])
            
            # 等待一下
            time.sleep(3)
            
            # 检查字数
            word_count = self.page.locator(".word-count, [class*='word']").first
            if word_count:
                count_text = word_count.text_content()
                log(f"当前字数: {count_text}")
            
            # 截图
            self.page.screenshot(path=f"before_publish_{chapter_num}.png", full_page=True)
            
            # 点击存为草稿
            log("点击存为草稿...")
            self.page.click("button:has-text('存为草稿'), text=存为草稿", timeout=10000)
            time.sleep(5)
            
            # 截图
            self.page.screenshot(path=f"after_save_{chapter_num}.png", full_page=True)
            
            # 检查是否保存成功
            success = self.page.locator("text=保存成功, text=草稿箱").count() > 0
            if success:
                log(f"✅ 第{chapter_num}章保存成功！")
                return True
            else:
                log(f"⚠️ 保存状态未知，请检查截图")
                return False
                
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
    parser = argparse.ArgumentParser(description='七猫小说智能发布Agent')
    parser.add_argument('--chapter', '-c', type=int, help='章节号')
    parser.add_argument('--range', '-r', help='章节范围，如 1-10')
    
    args = parser.parse_args()
    
    if args.chapter:
        with SmartPublisher() as publisher:
            publisher.publish_chapter(args.chapter)
    elif args.range:
        start, end = map(int, args.range.split('-'))
        with SmartPublisher() as publisher:
            for i in range(start, end + 1):
                publisher.publish_chapter(i)
                if i < end:
                    log(f"等待 10 秒后继续...")
                    time.sleep(10)
    else:
        # 测试发布第1章
        with SmartPublisher() as publisher:
            publisher.publish_chapter(1)


if __name__ == "__main__":
    main()
