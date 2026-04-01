#!/usr/bin/env python3
"""
七猫小说发布Agent v2
使用已保存的cookies，通过浏览器访问作者平台
"""

import os
import sys
import json
import time
import pickle
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional

# 技能根目录
SKILL_DIR = Path(__file__).parent.resolve()
COOKIES_FILE = SKILL_DIR / ".qimao_cookies.pkl"
CONFIG_FILE = SKILL_DIR / ".qimao_config.json"
LOGS_DIR = SKILL_DIR / "logs"
LOG_FILE = LOGS_DIR / "publisher_v2.log"

# 确保日志目录存在
LOGS_DIR.mkdir(exist_ok=True)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger('QimaoPublisherV2')


class QimaoPublisherV2:
    """七猫小说发布Agent v2"""
    
    def __init__(self):
        self.skill_dir = SKILL_DIR
        self.cookies_file = COOKIES_FILE
        self.config_file = CONFIG_FILE
        
        logger.info("七猫小说发布Agent v2初始化完成")
    
    def load_cookies(self) -> List[Dict]:
        """加载已保存的cookies"""
        if not self.cookies_file.exists():
            logger.error(f"Cookies文件不存在: {self.cookies_file}")
            return []
        
        try:
            with open(self.cookies_file, 'rb') as f:
                cookies = pickle.load(f)
            logger.info(f"已加载 {len(cookies)} 个cookies")
            return cookies
        except Exception as e:
            logger.error(f"加载cookies失败: {e}")
            return []
    
    def open_author_platform(self):
        """打开七猫小说作者平台"""
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            logger.error("未安装playwright")
            return False
        
        cookies = self.load_cookies()
        if not cookies:
            print("未找到登录信息，请先登录")
            return False
        
        logger.info("打开七猫小说作者平台...")
        
        try:
            with sync_playwright() as p:
                # 启动浏览器
                browser = p.chromium.launch(
                    headless=False,
                    slow_mo=100,
                    args=['--disable-blink-features=AutomationControlled']
                )
                
                # 创建上下文并添加cookies
                context = browser.new_context(
                    viewport={'width': 1280, 'height': 800}
                )
                
                # 转换cookies格式
                playwright_cookies = []
                for cookie in cookies:
                    pc = {
                        'name': cookie['name'],
                        'value': cookie['value'],
                        'domain': cookie.get('domain', '.qimao.com'),
                        'path': cookie.get('path', '/'),
                    }
                    if 'expires' in cookie:
                        pc['expires'] = cookie['expires']
                    if 'httpOnly' in cookie:
                        pc['httpOnly'] = cookie['httpOnly']
                    if 'secure' in cookie:
                        pc['secure'] = cookie['secure']
                    if 'sameSite' in cookie:
                        pc['sameSite'] = cookie['sameSite']
                    playwright_cookies.append(pc)
                
                context.add_cookies(playwright_cookies)
                
                page = context.new_page()
                
                # 访问作者平台
                print("\n" + "="*70)
                print(" "*20 + "七猫小说作者平台")
                print("="*70)
                print("\n正在打开作者平台...")
                
                # 尝试多个可能的作者平台URL
                urls_to_try = [
                    "https://www.qimao.com/author/",
                    "https://www.qimao.com/author/workspace",
                    "https://www.qimao.com/user/author",
                    "https://www.qimao.com/#/author",
                ]
                
                for url in urls_to_try:
                    try:
                        logger.info(f"尝试访问: {url}")
                        page.goto(url, wait_until='networkidle', timeout=30000)
                        time.sleep(3)
                        
                        # 截图
                        screenshot_path = self.skill_dir / f"author_platform_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                        page.screenshot(path=str(screenshot_path), full_page=True)
                        logger.info(f"页面截图已保存: {screenshot_path}")
                        
                        # 获取页面信息
                        title = page.title()
                        current_url = page.url
                        
                        print(f"\n当前页面: {current_url}")
                        print(f"页面标题: {title}")
                        
                        # 检查是否需要验证
                        if 'verify' in current_url.lower() or 'captcha' in page.content().lower():
                            print("\n⚠️ 检测到验证码，请手动完成验证")
                            print("\n请在浏览器中：")
                            print("1. 完成滑动验证码")
                            print("2. 等待页面加载")
                            input("\n完成后按回车键继续...")
                        
                        # 查找小说列表
                        print("\n正在查找小说列表...")
                        
                        # 尝试多种选择器查找小说
                        novel_selectors = [
                            '.book-item',
                            '.novel-item',
                            '[class*="book"]',
                            '[class*="novel"]',
                            '.work-item',
                            '.my-book',
                            '.book-card',
                        ]
                        
                        novels_found = []
                        for selector in novel_selectors:
                            try:
                                elements = page.locator(selector).all()
                                if elements:
                                    logger.info(f"使用选择器 '{selector}' 找到 {len(elements)} 个元素")
                                    for elem in elements:
                                        try:
                                            # 尝试获取标题
                                            title_elem = elem.locator('.title, h3, h4, .book-title, [class*="title"]').first
                                            title_text = title_elem.inner_text(timeout=1000) if title_elem.is_visible(timeout=1000) else '未知'
                                            
                                            novels_found.append({
                                                'title': title_text,
                                                'element': elem
                                            })
                                        except:
                                            pass
                                    if novels_found:
                                        break
                            except:
                                continue
                        
                        if novels_found:
                            print(f"\n✓ 找到 {len(novels_found)} 本小说:")
                            print("-"*70)
                            for i, novel in enumerate(novels_found, 1):
                                print(f"{i}. {novel['title']}")
                            print("-"*70)
                            
                            # 让用户选择小说
                            try:
                                choice = input("\n请选择要操作的小说编号 (或按回车退出): ").strip()
                                if choice:
                                    idx = int(choice) - 1
                                    if 0 <= idx < len(novels_found):
                                        selected = novels_found[idx]
                                        print(f"\n已选择: {selected['title']}")
                                        
                                        # 点击该小说
                                        selected['element'].click()
                                        time.sleep(3)
                                        
                                        # 显示操作菜单
                                        self._show_operation_menu(page)
                            except ValueError:
                                print("无效输入")
                        else:
                            print("\n未找到小说列表")
                            print("\n可能的情况：")
                            print("1. 该账号下没有创建小说")
                            print("2. 需要完成验证才能查看")
                            print("3. 页面结构不同")
                        
                        # 等待用户操作
                        print("\n" + "="*70)
                        print("浏览器保持打开，您可以：")
                        print("1. 手动操作页面")
                        print("2. 查看小说列表")
                        print("3. 发布新章节")
                        print("="*70)
                        input("\n按回车键关闭浏览器...")
                        
                        break
                        
                    except Exception as e:
                        logger.error(f"访问 {url} 失败: {e}")
                        continue
                
                # 保存更新后的cookies
                new_cookies = context.cookies()
                with open(self.cookies_file, 'wb') as f:
                    pickle.dump(new_cookies, f)
                logger.info(f"已更新cookies，共 {len(new_cookies)} 个")
                
                browser.close()
                return True
                
        except Exception as e:
            logger.error(f"打开作者平台失败: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def _show_operation_menu(self, page):
        """显示操作菜单"""
        while True:
            print("\n" + "="*70)
            print("操作选项:")
            print("="*70)
            print("1. 查看章节列表")
            print("2. 发布新章节")
            print("3. 返回")
            print("4. 退出")
            print("="*70)
            
            choice = input("\n请选择操作: ").strip()
            
            if choice == '1':
                self._view_chapters(page)
            elif choice == '2':
                self._publish_chapter(page)
            elif choice == '3':
                break
            elif choice == '4':
                return
            else:
                print("无效选择")
    
    def _view_chapters(self, page):
        """查看章节列表"""
        print("\n正在查找章节列表...")
        
        try:
            # 尝试查找章节列表
            chapter_selectors = [
                '.chapter-item',
                '.chapter-list li',
                '[class*="chapter"]',
                '.volume-item',
            ]
            
            for selector in chapter_selectors:
                try:
                    chapters = page.locator(selector).all()
                    if chapters:
                        print(f"\n找到 {len(chapters)} 章:")
                        print("-"*70)
                        for i, chapter in enumerate(chapters[:20], 1):  # 最多显示20章
                            try:
                                title = chapter.inner_text(timeout=1000)
                                print(f"{i}. {title[:50]}")
                            except:
                                pass
                        print("-"*70)
                        return
                except:
                    continue
            
            print("\n未找到章节列表")
            
        except Exception as e:
            logger.error(f"查看章节列表失败: {e}")
    
    def _publish_chapter(self, page):
        """发布新章节"""
        print("\n" + "="*70)
        print("发布新章节")
        print("="*70)
        
        # 查找发布按钮
        publish_selectors = [
            'text=发布章节',
            'text=新建章节',
            'text=写新章',
            '.publish-btn',
            '[class*="publish"]',
        ]
        
        publish_clicked = False
        for selector in publish_selectors:
            try:
                if page.locator(selector).first.is_visible(timeout=3000):
                    page.locator(selector).first.click()
                    print("已点击发布按钮")
                    publish_clicked = True
                    time.sleep(3)
                    break
            except:
                continue
        
        if not publish_clicked:
            print("未找到发布按钮，请手动点击")
        
        # 等待用户输入
        print("\n请在浏览器中完成章节发布")
        print("完成后按回车键继续...")
        input()
    
    def publish_chapter_direct(self, novel_title: str, chapter_title: str, content: str):
        """直接发布章节（自动化）"""
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            logger.error("未安装playwright")
            return False
        
        cookies = self.load_cookies()
        if not cookies:
            print("未找到登录信息")
            return False
        
        logger.info(f"发布章节: {chapter_title} -> {novel_title}")
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=False, slow_mo=100)
                context = browser.new_context(viewport={'width': 1280, 'height': 800})
                
                # 添加cookies
                playwright_cookies = []
                for cookie in cookies:
                    pc = {
                        'name': cookie['name'],
                        'value': cookie['value'],
                        'domain': cookie.get('domain', '.qimao.com'),
                        'path': cookie.get('path', '/'),
                    }
                    playwright_cookies.append(pc)
                
                context.add_cookies(playwright_cookies)
                page = context.new_page()
                
                # 访问作者平台
                page.goto("https://www.qimao.com/author/", wait_until='networkidle', timeout=60000)
                time.sleep(3)
                
                # 查找并点击小说
                print(f"\n查找小说: {novel_title}")
                
                # 尝试通过文本查找
                try:
                    novel_link = page.locator(f'text={novel_title}').first
                    if novel_link.is_visible(timeout=5000):
                        novel_link.click()
                        print(f"已点击小说: {novel_title}")
                        time.sleep(3)
                except:
                    print(f"未找到小说: {novel_title}")
                    browser.close()
                    return False
                
                # 点击发布章节
                try:
                    page.locator('text=发布章节, text=新建章节, text=写新章').first.click()
                    print("已点击发布章节")
                    time.sleep(3)
                except:
                    print("未找到发布章节按钮")
                
                # 填写章节信息
                try:
                    # 标题
                    page.locator('input[name="title"], input[placeholder*="标题"], .chapter-title').fill(chapter_title)
                    print(f"已填写标题: {chapter_title}")
                    
                    # 内容
                    page.locator('textarea[name="content"], .editor-content, [contenteditable="true"]').fill(content)
                    print(f"已填写内容，共 {len(content)} 字")
                    
                    # 截图
                    screenshot_path = self.skill_dir / f"publish_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                    page.screenshot(path=str(screenshot_path), full_page=True)
                    print(f"\n截图已保存: {screenshot_path}")
                    
                    print("\n" + "="*70)
                    print("请检查填写的内容，然后点击发布按钮")
                    print("="*70)
                    input("\n完成后按回车键...")
                    
                except Exception as e:
                    print(f"填写章节信息失败: {e}")
                
                # 保存cookies
                new_cookies = context.cookies()
                with open(self.cookies_file, 'wb') as f:
                    pickle.dump(new_cookies, f)
                
                browser.close()
                return True
                
        except Exception as e:
            logger.error(f"发布章节失败: {e}")
            return False


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='七猫小说发布Agent v2')
    parser.add_argument('--open', action='store_true', help='打开作者平台')
    parser.add_argument('--publish', type=str, help='发布章节到指定小说')
    parser.add_argument('--chapter-title', type=str, help='章节标题')
    parser.add_argument('--content-file', type=str, help='内容文件')
    
    args = parser.parse_args()
    
    publisher = QimaoPublisherV2()
    
    if args.publish:
        # 直接发布章节
        if not args.chapter_title or not args.content_file:
            print("请提供--chapter-title和--content-file参数")
            return
        
        with open(args.content_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        publisher.publish_chapter_direct(args.publish, args.chapter_title, content)
    else:
        # 默认打开作者平台
        publisher.open_author_platform()


if __name__ == '__main__':
    main()
