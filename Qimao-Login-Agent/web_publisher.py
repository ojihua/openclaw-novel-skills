#!/usr/bin/env python3
"""
七猫小说Web发布Agent
通过浏览器自动化完成章节发布
"""

import sys
import json
import pickle
import time
from pathlib import Path
from datetime import datetime

# 检查playwright
from playwright.sync_api import sync_playwright

# 配置
COOKIES_FILE = Path(__file__).parent / ".qimao_cookies.pkl"
CONFIG_FILE = Path(__file__).parent / ".qimao_config.json"
NOVEL_DIR = Path("/app/working/workspaces/default/active_skills/Novel-Writer-System/output/tianji_milu")

# 七猫小说作者平台URL
AUTHOR_URL = "https://zuozhe.qimao.com/"


class QimaoWebPublisher:
    """七猫小说Web发布Agent"""
    
    def __init__(self):
        self.browser = None
        self.context = None
        self.page = None
        self.cookies = None
        self.config = None
        
    def load_session(self):
        """加载登录会话"""
        if COOKIES_FILE.exists():
            with open(COOKIES_FILE, 'rb') as f:
                self.cookies = pickle.load(f)
            print(f"✓ 已加载 {len(self.cookies)} 个cookies")
        
        if CONFIG_FILE.exists():
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
            print(f"✓ 已加载配置: {self.config.get('phone', '未知')}")
    
    def start_browser(self, headed=True):
        """启动浏览器"""
        print("\n启动浏览器...")
        
        playwright = sync_playwright().start()
        
        if headed:
            self.browser = playwright.chromium.launch(headless=False)
        else:
            self.browser = playwright.chromium.launch(headless=True)
        
        self.context = self.browser.new_context(
            viewport={'width': 1280, 'height': 800}
        )
        
        # 加载cookies
        if self.cookies:
            self.context.add_cookies(self.cookies)
        
        self.page = self.context.new_page()
        print("✓ 浏览器已启动")
        
    def navigate_to_author(self):
        """导航到作者平台"""
        print(f"\n访问七猫小说作者平台...")
        self.page.goto(AUTHOR_URL, wait_until='networkidle')
        time.sleep(2)
        
        # 检查是否需要登录
        if 'login' in self.page.url or 'passport' in self.page.url:
            print("⚠ 需要登录，当前URL:", self.page.url)
            return False
        
        print("✓ 已进入作者平台")
        return True
    
    def find_novel(self, novel_name="天机秘录"):
        """查找小说"""
        print(f"\n查找小说: {novel_name}")
        
        # 等待页面加载
        self.page.wait_for_load_state('networkidle')
        time.sleep(2)
        
        # 查找小说链接
        try:
            # 尝试查找小说标题
            novel_links = self.page.query_selector_all('a')
            for link in novel_links:
                text = link.inner_text()
                if novel_name in text:
                    print(f"✓ 找到小说: {text[:50]}")
                    return link
            
            # 如果没找到，尝试其他选择器
            novel_elements = self.page.query_selector_all('.book-item, .novel-item, .work-item')
            for elem in novel_elements:
                text = elem.inner_text()
                if novel_name in text:
                    print(f"✓ 找到小说: {text[:50]}")
                    return elem
                    
        except Exception as e:
            print(f"查找小说时出错: {e}")
        
        print("⚠ 未找到小说，可能需要手动查找")
        return None
    
    def get_chapters_to_publish(self, start=1, end=146):
        """获取要发布的章节"""
        chapters = []
        for i in range(start, end + 1):
            file_path = NOVEL_DIR / f"chapter_{i:03d}.txt"
            if file_path.exists():
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 提取标题
                title = f"第{i}章"
                lines = content.split('\n')
                for line in lines[:5]:
                    if '第' in line and '章' in line:
                        title = line.strip()
                        break
                
                chapters.append({
                    'number': i,
                    'title': title,
                    'content': content
                })
        
        return chapters
    
    def publish_chapter(self, chapter):
        """发布单个章节"""
        print(f"\n发布第{chapter['number']}章: {chapter['title'][:30]}")
        
        try:
            # 这里需要根据实际页面结构调整
            # 查找"新建章节"或"发布章节"按钮
            
            # 示例代码（需要根据实际页面修改）
            # new_chapter_btn = self.page.query_selector('text=新建章节')
            # if new_chapter_btn:
            #     new_chapter_btn.click()
            #     time.sleep(1)
            # 
            # # 填写章节标题
            # title_input = self.page.query_selector('input[name="title"], input[placeholder*="标题"]')
            # if title_input:
            #     title_input.fill(chapter['title'])
            # 
            # # 填写章节内容
            # content_input = self.page.query_selector('textarea[name="content"], div[contenteditable="true"]')
            # if content_input:
            #     content_input.fill(chapter['content'])
            # 
            # # 点击发布按钮
            # publish_btn = self.page.query_selector('button:has-text("发布"), button:has-text("提交")')
            # if publish_btn:
            #     publish_btn.click()
            #     time.sleep(2)
            
            print(f"✓ 第{chapter['number']}章准备完成 (需手动发布)")
            return True
            
        except Exception as e:
            print(f"✗ 发布失败: {e}")
            return False
    
    def run(self):
        """运行发布流程"""
        print("="*70)
        print(" "*20 + "七猫小说Web发布Agent")
        print("="*70)
        
        # 加载会话
        self.load_session()
        
        # 启动浏览器
        self.start_browser(headed=True)
        
        # 导航到作者平台
        if not self.navigate_to_author():
            print("\n⚠ 请先完成登录")
            input("按回车键继续...")
        
        # 查找小说
        novel = self.find_novel()
        if novel:
            print("\n✓ 已找到小说，请手动点击进入")
        
        # 获取章节
        chapters = self.get_chapters_to_publish()
        print(f"\n准备发布 {len(chapters)} 章")
        
        # 显示章节列表
        print("\n章节列表:")
        for ch in chapters[:5]:
            print(f"  第{ch['number']:03d}章: {ch['title'][:30]}")
        if len(chapters) > 10:
            print(f"  ... 还有 {len(chapters)-10} 章 ...")
        for ch in chapters[-5:]:
            print(f"  第{ch['number']:03d}章: {ch['title'][:30]}")
        
        print("\n" + "="*70)
        print("请手动操作浏览器完成发布")
        print("="*70)
        print("\n操作步骤:")
        print("1. 点击小说进入作品管理页面")
        print("2. 点击'新建章节'或'发布章节'")
        print("3. 复制章节标题和内容")
        print("4. 点击发布")
        print("5. 重复以上步骤发布所有章节")
        print("\n章节文件位置:")
        print(f"  {NOVEL_DIR}")
        print("="*70)
        
        # 保持浏览器打开
        input("\n按回车键关闭浏览器...")
        
        # 关闭浏览器
        self.browser.close()
        print("\n✓ 浏览器已关闭")


def main():
    publisher = QimaoWebPublisher()
    publisher.run()


if __name__ == '__main__':
    main()
