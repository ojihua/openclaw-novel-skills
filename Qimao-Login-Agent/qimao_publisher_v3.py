#!/usr/bin/env python3
"""
七猫小说发布Agent v3
使用已保存的cookies，自动处理滑动验证码，访问作者平台发布章节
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
LOG_FILE = LOGS_DIR / "publisher_v3.log"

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
logger = logging.getLogger('QimaoPublisherV3')


class QimaoPublisherV3:
    """七猫小说发布Agent v3 - 支持自动处理验证码"""
    
    def __init__(self):
        self.skill_dir = SKILL_DIR
        self.cookies_file = COOKIES_FILE
        self.config_file = CONFIG_FILE
        
        logger.info("七猫小说发布Agent v3初始化完成")
    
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
    
    def solve_slide_captcha(self, page) -> bool:
        """
        自动解决滑动验证码
        使用模拟人类滑动的方式
        """
        logger.info("尝试解决滑动验证码...")
        
        try:
            # 查找滑块元素
            slider_selectors = [
                '.slider',
                '.slide-btn',
                '[class*="slide"]',
                '[class*="slider"]',
                'div[draggable="true"]',
            ]
            
            slider = None
            for selector in slider_selectors:
                try:
                    elem = page.locator(selector).first
                    if elem.is_visible(timeout=3000):
                        slider = elem
                        logger.info(f"找到滑块: {selector}")
                        break
                except:
                    continue
            
            if not slider:
                logger.warning("未找到滑块元素")
                return False
            
            # 获取滑块位置
            box = slider.bounding_box()
            if not box:
                logger.warning("无法获取滑块位置")
                return False
            
            # 计算滑动距离（通常需要滑动到最右侧）
            # 这里假设滑动条宽度约300px
            slide_distance = 300
            
            # 模拟人类滑动
            logger.info(f"开始滑动，距离: {slide_distance}px")
            
            # 鼠标按下
            page.mouse.move(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2)
            page.mouse.down()
            
            # 分段滑动（模拟人类）
            steps = 20
            for i in range(steps):
                # 添加一些随机性
                offset = (slide_distance / steps) * (i + 1)
                # 添加随机偏移
                random_offset = (i % 3 - 1) * 2  # -2, 0, 2
                page.mouse.move(
                    box['x'] + box['width'] / 2 + offset + random_offset,
                    box['y'] + box['height'] / 2 + random_offset
                )
                time.sleep(0.05 + (i % 3) * 0.01)  # 随机延迟
            
            # 鼠标释放
            page.mouse.up()
            
            logger.info("滑动完成")
            time.sleep(2)
            
            return True
            
        except Exception as e:
            logger.error(f"解决验证码失败: {e}")
            return False
    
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
                    slow_mo=50,
                    args=[
                        '--disable-blink-features=AutomationControlled',
                        '--disable-web-security',
                    ]
                )
                
                # 创建上下文
                context = browser.new_context(
                    viewport={'width': 1280, 'height': 800},
                    user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                )
                
                # 转换并添加cookies
                playwright_cookies = []
                for cookie in cookies:
                    pc = {
                        'name': cookie['name'],
                        'value': cookie['value'],
                        'domain': cookie.get('domain', '.qimao.com'),
                        'path': cookie.get('path', '/'),
                    }
                    if 'expires' in cookie and cookie['expires']:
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
                
                print("\n" + "="*70)
                print(" "*20 + "七猫小说作者平台")
                print("="*70)
                
                # 访问作者平台
                url = "https://www.qimao.com/author/"
                print(f"\n正在访问: {url}")
                
                page.goto(url, wait_until='networkidle', timeout=60000)
                time.sleep(3)
                
                # 检查是否需要验证
                page_content = page.content().lower()
                if 'verify' in page_content or 'captcha' in page_content or 'slide' in page_content:
                    print("\n⚠️ 检测到验证码，尝试自动解决...")
                    
                    # 截图查看验证码
                    screenshot_path = self.skill_dir / f"captcha_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                    page.screenshot(path=str(screenshot_path), full_page=True)
                    logger.info(f"验证码截图: {screenshot_path}")
                    
                    # 尝试自动解决
                    if self.solve_slide_captcha(page):
                        print("✓ 验证码已解决")
                        time.sleep(3)
                    else:
                        print("⚠️ 自动解决失败，请手动完成验证")
                        print("\n请在浏览器中：")
                        print("1. 拖动滑块完成验证")
                        print("2. 等待页面加载")
                        input("\n完成后按回车键继续...")
                
                # 获取当前页面信息
                current_url = page.url
                title = page.title()
                
                print(f"\n当前URL: {current_url}")
                print(f"页面标题: {title}")
                
                # 截图
                screenshot_path = self.skill_dir / f"author_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                page.screenshot(path=str(screenshot_path), full_page=True)
                logger.info(f"页面截图: {screenshot_path}")
                
                # 查找小说列表
                print("\n正在查找小说列表...")
                novels = self._find_novels(page)
                
                if novels:
                    print(f"\n✓ 找到 {len(novels)} 本小说:")
                    print("-"*70)
                    for i, novel in enumerate(novels, 1):
                        print(f"{i}. {novel['title']}")
                        if novel.get('word_count'):
                            print(f"   字数: {novel['word_count']} | 章节: {novel.get('chapter_count', 'N/A')}")
                    print("-"*70)
                    
                    # 交互式操作
                    self._interactive_menu(page, novels)
                else:
                    print("\n未找到小说列表")
                    print("\n可能原因：")
                    print("1. 该账号下没有创建小说")
                    print("2. 需要完成更多验证")
                    print("3. 页面结构不同")
                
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
    
    def _find_novels(self, page) -> List[Dict]:
        """查找小说列表"""
        novels = []
        
        # 尝试多种选择器
        selectors = [
            '.book-item',
            '.novel-item',
            '.work-item',
            '.my-book',
            '.book-card',
            '[class*="book-list"] [class*="item"]',
            '[class*="novel-list"] [class*="item"]',
        ]
        
        for selector in selectors:
            try:
                elements = page.locator(selector).all()
                if elements:
                    logger.info(f"使用选择器 '{selector}' 找到 {len(elements)} 个元素")
                    
                    for elem in elements:
                        try:
                            # 尝试获取标题
                            title = None
                            for title_selector in ['.title', 'h3', 'h4', '.book-title', '.name', '[class*="title"]']:
                                try:
                                    title_elem = elem.locator(title_selector).first
                                    if title_elem.is_visible(timeout=1000):
                                        title = title_elem.inner_text(timeout=1000)
                                        break
                                except:
                                    continue
                            
                            if title:
                                novel = {'title': title.strip()}
                                
                                # 尝试获取其他信息
                                try:
                                    word_count_elem = elem.locator('.word-count, [class*="word"]').first
                                    if word_count_elem.is_visible(timeout=500):
                                        novel['word_count'] = word_count_elem.inner_text(timeout=500)
                                except:
                                    pass
                                
                                try:
                                    chapter_elem = elem.locator('.chapter-count, [class*="chapter"]').first
                                    if chapter_elem.is_visible(timeout=500):
                                        novel['chapter_count'] = chapter_elem.inner_text(timeout=500)
                                except:
                                    pass
                                
                                novels.append(novel)
                        except:
                            pass
                    
                    if novels:
                        break
            except:
                continue
        
        return novels
    
    def _interactive_menu(self, page, novels):
        """交互式菜单"""
        while True:
            print("\n" + "="*70)
            print("操作选项:")
            print("="*70)
            print("1. 选择小说查看详情")
            print("2. 刷新页面")
            print("3. 截图保存")
            print("4. 退出")
            print("="*70)
            
            choice = input("\n请选择操作: ").strip()
            
            if choice == '1':
                try:
                    idx = int(input(f"请输入小说编号 (1-{len(novels)}): ")) - 1
                    if 0 <= idx < len(novels):
                        selected = novels[idx]
                        print(f"\n已选择: {selected['title']}")
                        print("\n请在浏览器中手动操作该小说...")
                        input("完成后按回车键继续...")
                    else:
                        print("无效选择")
                except ValueError:
                    print("无效输入")
            
            elif choice == '2':
                print("\n刷新页面...")
                page.reload()
                time.sleep(3)
                novels = self._find_novels(page)
                if novels:
                    print(f"\n刷新后找到 {len(novels)} 本小说")
            
            elif choice == '3':
                screenshot_path = self.skill_dir / f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                page.screenshot(path=str(screenshot_path), full_page=True)
                print(f"\n截图已保存: {screenshot_path}")
            
            elif choice == '4':
                break
            
            else:
                print("无效选择")
    
    def quick_publish(self, novel_title: str, chapter_title: str, content: str):
        """快速发布章节"""
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            logger.error("未安装playwright")
            return False
        
        cookies = self.load_cookies()
        if not cookies:
            print("未找到登录信息")
            return False
        
        logger.info(f"快速发布: {chapter_title} -> {novel_title}")
        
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
                
                # 处理验证码
                if 'verify' in page.content().lower():
                    print("\n⚠️ 需要完成验证码")
                    self.solve_slide_captcha(page)
                    time.sleep(3)
                
                print(f"\n查找小说: {novel_title}")
                
                # 查找小说并点击
                try:
                    novel_elem = page.locator(f'text={novel_title}').first
                    if novel_elem.is_visible(timeout=5000):
                        novel_elem.click()
                        print(f"已点击小说: {novel_title}")
                        time.sleep(3)
                    else:
                        print(f"未找到小说: {novel_title}")
                        browser.close()
                        return False
                except Exception as e:
                    print(f"查找小说失败: {e}")
                    browser.close()
                    return False
                
                # 查找发布按钮
                print("\n查找发布章节按钮...")
                publish_selectors = [
                    'text=发布章节',
                    'text=新建章节',
                    'text=写新章',
                    'text=创建章节',
                ]
                
                for selector in publish_selectors:
                    try:
                        btn = page.locator(selector).first
                        if btn.is_visible(timeout=3000):
                            btn.click()
                            print(f"已点击: {selector}")
                            time.sleep(3)
                            break
                    except:
                        continue
                
                # 填写章节信息
                print("\n填写章节信息...")
                
                # 标题
                try:
                    page.locator('input[name="title"], input[placeholder*="标题"], .chapter-title').fill(chapter_title)
                    print(f"✓ 标题: {chapter_title}")
                except Exception as e:
                    print(f"填写标题失败: {e}")
                
                # 内容
                try:
                    content_elem = page.locator('textarea[name="content"], .editor-content, [contenteditable="true"]')
                    content_elem.fill(content)
                    print(f"✓ 内容: {len(content)} 字")
                except Exception as e:
                    print(f"填写内容失败: {e}")
                
                # 截图
                screenshot_path = self.skill_dir / f"publish_ready_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                page.screenshot(path=str(screenshot_path), full_page=True)
                print(f"\n截图已保存: {screenshot_path}")
                
                print("\n" + "="*70)
                print("章节信息已填写完成")
                print("请在浏览器中检查并点击发布按钮")
                print("="*70)
                input("\n完成后按回车键...")
                
                # 保存cookies
                new_cookies = context.cookies()
                with open(self.cookies_file, 'wb') as f:
                    pickle.dump(new_cookies, f)
                
                browser.close()
                return True
                
        except Exception as e:
            logger.error(f"快速发布失败: {e}")
            return False


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='七猫小说发布Agent v3')
    parser.add_argument('--open', action='store_true', help='打开作者平台')
    parser.add_argument('--publish', type=str, help='快速发布到指定小说')
    parser.add_argument('--chapter-title', type=str, help='章节标题')
    parser.add_argument('--content', type=str, help='章节内容')
    
    args = parser.parse_args()
    
    publisher = QimaoPublisherV3()
    
    if args.publish and args.chapter_title and args.content:
        publisher.quick_publish(args.publish, args.chapter_title, args.content)
    else:
        publisher.open_author_platform()


if __name__ == '__main__':
    main()
