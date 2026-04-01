#!/usr/bin/env python3
"""
七猫小说半自动发布Agent
Agent完成：登录、创建章节、填写标题
用户完成：粘贴内容、点击发布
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
sys.path.insert(0, str(SKILL_DIR))

from login import QimaoLoginAgent, load_cookies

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
        return {'title': title, 'content': body, 'file': str(chapter_file)}
    return None


def copy_to_clipboard(text):
    """复制文本到剪贴板"""
    try:
        import pyperclip
        pyperclip.copy(text)
        return True
    except:
        # 使用xclip或xsel
        import subprocess
        try:
            subprocess.run(['xclip', '-selection', 'clipboard'], input=text.encode(), check=True)
            return True
        except:
            try:
                subprocess.run(['xsel', '-ib'], input=text.encode(), check=True)
                return True
            except:
                return False


class SemiAutoPublisher:
    """半自动发布Agent"""
    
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
        self.browser = self.playwright.chromium.launch(headless=headless)
        self.context = self.browser.new_context(viewport={'width': 1400, 'height': 900})
        
        cookies = load_cookies()
        if cookies:
            self.context.add_cookies(cookies)
            log(f"已加载Cookies ({len(cookies)}个)")
        
        self.page = self.context.new_page()
        
    def prepare_chapter(self, chapter_num):
        """准备章节（登录+创建+标题）"""
        chapter = load_chapter(chapter_num)
        if not chapter:
            log(f"❌ 章节 {chapter_num} 不存在")
            return None
        
        log(f"\n{'='*60}")
        log(f"准备发布第{chapter_num}章《{chapter['title']}》")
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
                return None
            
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
            
            log("✅ 标题已填写")
            
            # 复制内容到剪贴板
            log("正在复制内容到剪贴板...")
            if copy_to_clipboard(chapter['content']):
                log("✅ 内容已复制到剪贴板")
                log("⚠️ 请手动粘贴到编辑器中，然后点击发布")
            else:
                log("⚠️ 无法复制到剪贴板，请手动复制")
                log(f"文件位置: {chapter['file']}")
            
            # 保持浏览器打开
            log("\n" + "="*60)
            log("准备完成！请手动操作：")
            log("1. 在浏览器中点击编辑器区域")
            log("2. 粘贴内容 (Ctrl+V)")
            log("3. 点击'立即发布'或'存为草稿'")
            log("="*60)
            
            input("\n按回车键继续下一个章节（或Ctrl+C退出）...")
            
            return chapter
                
        except Exception as e:
            log(f"❌ 准备失败: {e}")
            import traceback
            traceback.print_exc()
            return None


def main():
    import argparse
    parser = argparse.ArgumentParser(description='七猫小说半自动发布Agent')
    parser.add_argument('--chapter', '-c', type=int, help='章节号')
    parser.add_argument('--range', '-r', help='章节范围，如 1-10')
    parser.add_argument('--file', '-f', help='章节文件路径')
    
    args = parser.parse_args()
    
    if args.chapter:
        with SemiAutoPublisher() as publisher:
            publisher.prepare_chapter(args.chapter)
    elif args.range:
        start, end = map(int, args.range.split('-'))
        for i in range(start, end + 1):
            with SemiAutoPublisher() as publisher:
                publisher.prepare_chapter(i)
    elif args.file:
        # 从指定文件发布
        import shutil
        chapter_num = 1
        target = CHAPTERS_DIR / f"chapter_{chapter_num:03d}.txt"
        shutil.copy(args.file, target)
        with SemiAutoPublisher() as publisher:
            publisher.prepare_chapter(chapter_num)
    else:
        # 交互式模式
        print("="*60)
        print("七猫小说半自动发布Agent")
        print("="*60)
        print("\n可用章节:")
        
        chapters = []
        for f in sorted(CHAPTERS_DIR.glob("chapter_*.txt")):
            try:
                num = int(f.stem.split('_')[1])
                chapters.append(num)
            except:
                pass
        
        if chapters:
            print(f"找到章节: {min(chapters)}-{max(chapters)}")
            
            while True:
                try:
                    num = input("\n请输入要发布的章节号（或q退出）: ").strip()
                    if num.lower() == 'q':
                        break
                    chapter_num = int(num)
                    with SemiAutoPublisher() as publisher:
                        publisher.prepare_chapter(chapter_num)
                except ValueError:
                    print("请输入有效的数字")
                except KeyboardInterrupt:
                    print("\n退出")
                    break
        else:
            print("未找到章节文件")


if __name__ == "__main__":
    main()
