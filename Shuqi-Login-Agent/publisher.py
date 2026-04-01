#!/usr/bin/env python3
"""
书旗小说自动发布Agent
基于Playwright浏览器自动化

前置条件:
1. 已登录书旗小说(使用login.py登录)
2. 作品《天机秘录》已创建

使用方法:
    python publisher.py -c 1      # 发布第1章
    python publisher.py -r 1-10   # 批量发布
"""

import os
import sys
import json
import time
import pickle
from pathlib import Path
from datetime import datetime

# 技能根目录
SKILL_DIR = Path(__file__).parent.resolve()
COOKIES_FILE = SKILL_DIR / '.shuqi_cookies.pkl'
CONFIG_FILE = SKILL_DIR / '.shuqi_config.json'

# 章节文件目录
CHAPTERS_DIR = Path("/app/working/workspaces/default/active_skills/Novel-Writer-System/output/generated_chapters")

# 书旗作者后台
AUTHOR_URL = 'https://author.shuqi.com/'


def log(msg):
    """打印日志"""
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")


def load_cookies():
    """加载cookies"""
    if COOKIES_FILE.exists():
        with open(COOKIES_FILE, 'rb') as f:
            return pickle.load(f)
    return []


def load_chapter(chapter_num):
    """加载章节内容"""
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


class ShuqiPublisher:
    """书旗小说自动发布Agent"""
    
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
    
    def launch(self, headless=False):
        """启动浏览器"""
        log("启动浏览器...")
        self.browser = self.playwright.chromium.launch(
            headless=headless,
            args=['--disable-blink-features=AutomationControlled']
        )
        context = self.browser.new_context(
            viewport={'width': 1920, 'height': 1080}
        )
        cookies = load_cookies()
        if cookies:
            context.add_cookies(cookies)
            log(f"已加载Cookies ({len(cookies)}个)")
        self.page = context.new_page()
    
    def check_login(self):
        """检查是否已登录"""
        log("检查登录状态...")
        self.page.goto(AUTHOR_URL)
        time.sleep(3)
        
        if "login" in self.page.url.lower():
            log("❌ 需要登录")
            return False
        
        log("✅ 已登录")
        return True
    
    def find_work(self, work_name="天机秘录"):
        """查找作品"""
        log(f"查找作品《{work_name}》...")
        
        try:
            # 查找作品链接
            work_link = self.page.locator(f"text={work_name}").first
            work_link.click()
            log(f"✅ 找到作品《{work_name}》")
            time.sleep(3)
            return True
        except:
            log(f"⚠️ 未找到作品《{work_name}》")
            return False
    
    def create_chapter(self, title, content):
        """创建章节"""
        log(f"创建章节: {title}")
        
        try:
            # 点击新建章节
            log("点击新建章节...")
            self.page.click("text=新建章节", timeout=10000)
            time.sleep(3)
            
            # 填写标题
            log(f"填写标题: {title}")
            self.page.locator("input[placeholder*='标题']").first.fill(title)
            time.sleep(1)
            
            # 填写内容
            log(f"填写内容: {len(content)} 字符...")
            
            # 尝试多种方式输入内容
            try:
                # 方式1: 直接填入
                self.page.locator("textarea").first.fill(content)
            except:
                # 方式2: 使用type
                self.page.locator("textarea").first.type(content, delay=0.01)
            
            time.sleep(2)
            
            # 保存草稿
            log("保存草稿...")
            self.page.click("text=保存草稿", timeout=10000)
            time.sleep(3)
            
            log("✅ 章节保存成功")
            return True
            
        except Exception as e:
            log(f"❌ 创建章节失败: {e}")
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
            
            # 检查登录
            if not self.check_login():
                log("请先登录: python login.py -u 用户名 -p 密码")
                return False
            
            # 查找作品
            if not self.find_work("天机秘录"):
                log("⚠️ 请确保作品《天机秘录》已创建")
                return False
            
            # 创建章节
            if not self.create_chapter(chapter['title'], chapter['content']):
                return False
            
            log(f"✅ 第{chapter_num}章发布成功")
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
    parser = argparse.ArgumentParser(description='书旗小说自动发布Agent')
    parser.add_argument('-c', '--chapter', type=int, help='章节号')
    parser.add_argument('-r', '--range', help='章节范围，如 1-10')
    
    args = parser.parse_args()
    
    print("="*60)
    print("书旗小说自动发布Agent")
    print("="*60)
    print()
    
    # 检查登录状态
    if not COOKIES_FILE.exists():
        print("⚠️ 未登录书旗小说")
        print("请先登录: python login.py -u 用户名 -p 密码")
        return
    
    with ShuqiPublisher() as publisher:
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
            log("请指定章节号: python publisher.py -c 1")


if __name__ == "__main__":
    main()
