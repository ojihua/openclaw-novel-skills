#!/usr/bin/env python3
"""
七猫小说发布Agent
使用已保存的cookies登录作者平台，查看小说列表，发布章节
"""

import os
import sys
import json
import time
import pickle
import logging
import requests
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass

# 技能根目录
SKILL_DIR = Path(__file__).parent.resolve()
COOKIES_FILE = SKILL_DIR / ".qimao_cookies.pkl"
CONFIG_FILE = SKILL_DIR / ".qimao_config.json"
LOGS_DIR = SKILL_DIR / "logs"
LOG_FILE = LOGS_DIR / "publisher.log"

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
logger = logging.getLogger('QimaoPublisher')


@dataclass
class NovelInfo:
    """小说信息"""
    id: str
    title: str
    author: str
    status: str
    word_count: int
    chapter_count: int
    last_update: str
    cover_url: Optional[str] = None


@dataclass
class ChapterInfo:
    """章节信息"""
    id: str
    title: str
    word_count: int
    status: str
    create_time: str
    update_time: str


class QimaoPublisher:
    """七猫小说发布Agent"""
    
    # 七猫小说相关URL
    BASE_URL = "https://www.qimao.com"
    AUTHOR_URL = "https://author.qimao.com"
    API_URL = "https://api.qimao.com"
    
    def __init__(self):
        self.skill_dir = SKILL_DIR
        self.cookies_file = COOKIES_FILE
        self.config_file = CONFIG_FILE
        self.session = requests.Session()
        self.logged_in = False
        
        # 设置请求头
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Referer': 'https://www.qimao.com/',
        })
        
        logger.info("七猫小说发布Agent初始化完成")
    
    def load_cookies(self) -> bool:
        """加载已保存的cookies"""
        if not self.cookies_file.exists():
            logger.error(f"Cookies文件不存在: {self.cookies_file}")
            return False
        
        try:
            with open(self.cookies_file, 'rb') as f:
                cookies = pickle.load(f)
            
            # 将cookies添加到session
            for cookie in cookies:
                self.session.cookies.set(
                    cookie['name'],
                    cookie['value'],
                    domain=cookie.get('domain', '.qimao.com'),
                    path=cookie.get('path', '/')
                )
            
            logger.info(f"已加载 {len(cookies)} 个cookies")
            return True
        except Exception as e:
            logger.error(f"加载cookies失败: {e}")
            return False
    
    def check_login_status(self) -> bool:
        """检查登录状态"""
        try:
            # 尝试访问用户中心
            response = self.session.get(
                f"{self.BASE_URL}/api/user/info",
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('code') == 0 and data.get('data'):
                    user_info = data['data']
                    logger.info(f"登录状态正常，用户: {user_info.get('nickname', '未知')}")
                    self.logged_in = True
                    return True
            
            logger.warning("登录状态异常")
            return False
        except Exception as e:
            logger.error(f"检查登录状态失败: {e}")
            return False
    
    def login_with_playwright(self, phone: str = None, password: str = None) -> bool:
        """使用Playwright重新登录"""
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            logger.error("未安装playwright")
            return False
        
        logger.info("使用Playwright重新登录...")
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=False, slow_mo=100)
                context = browser.new_context(viewport={'width': 1280, 'height': 800})
                page = context.new_page()
                
                # 访问七猫
                page.goto(self.BASE_URL, wait_until='networkidle', timeout=60000)
                time.sleep(2)
                
                # 如果提供了账号密码，尝试自动登录
                if phone and password:
                    logger.info(f"尝试自动登录，手机号: {phone}")
                    # 这里可以添加自动登录逻辑
                
                print("\n" + "="*70)
                print("请在浏览器中完成登录...")
                print("="*70)
                input("\n登录完成后按回车键继续...")
                
                # 获取cookies
                cookies = context.cookies()
                
                # 保存cookies
                with open(self.cookies_file, 'wb') as f:
                    pickle.dump(cookies, f)
                
                # 更新session
                for cookie in cookies:
                    self.session.cookies.set(
                        cookie['name'],
                        cookie['value'],
                        domain=cookie.get('domain', '.qimao.com'),
                        path=cookie.get('path', '/')
                    )
                
                browser.close()
                
                logger.info(f"登录成功，保存了 {len(cookies)} 个cookies")
                self.logged_in = True
                return True
                
        except Exception as e:
            logger.error(f"Playwright登录失败: {e}")
            return False
    
    def get_novel_list(self) -> List[NovelInfo]:
        """获取小说列表"""
        logger.info("获取小说列表...")
        
        novels = []
        
        try:
            # 尝试访问作者中心API
            response = self.session.get(
                f"{self.AUTHOR_URL}/api/author/books",
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('code') == 0:
                    for book in data.get('data', {}).get('list', []):
                        novels.append(NovelInfo(
                            id=str(book.get('book_id', '')),
                            title=book.get('title', '未知'),
                            author=book.get('author_name', '未知'),
                            status=book.get('status_name', '未知'),
                            word_count=book.get('word_count', 0),
                            chapter_count=book.get('chapter_count', 0),
                            last_update=book.get('last_update_time', ''),
                            cover_url=book.get('cover_url')
                        ))
            
            # 如果API访问失败，尝试使用Playwright获取
            if not novels:
                logger.info("API访问失败，尝试使用浏览器获取...")
                novels = self._get_novel_list_with_browser()
            
            logger.info(f"获取到 {len(novels)} 本小说")
            return novels
            
        except Exception as e:
            logger.error(f"获取小说列表失败: {e}")
            return []
    
    def _get_novel_list_with_browser(self) -> List[NovelInfo]:
        """使用浏览器获取小说列表"""
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            return []
        
        novels = []
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=False, slow_mo=100)
                
                # 加载cookies
                context = browser.new_context(viewport={'width': 1280, 'height': 800})
                if self.cookies_file.exists():
                    with open(self.cookies_file, 'rb') as f:
                        cookies = pickle.load(f)
                    context.add_cookies(cookies)
                
                page = context.new_page()
                
                # 访问作者中心
                page.goto(f"{self.AUTHOR_URL}/workspace", wait_until='networkidle', timeout=60000)
                time.sleep(3)
                
                # 截图查看
                screenshot_path = self.skill_dir / f"author_workspace_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                page.screenshot(path=str(screenshot_path), full_page=True)
                logger.info(f"作者中心截图已保存: {screenshot_path}")
                
                # 尝试提取小说列表
                try:
                    # 查找小说卡片或列表项
                    novel_elements = page.locator('.book-item, .novel-item, [class*="book"], [class*="novel"]').all()
                    
                    for elem in novel_elements:
                        try:
                            title = elem.locator('.title, [class*="title"], h3, h4').first.inner_text(timeout=1000)
                            novels.append(NovelInfo(
                                id='',
                                title=title,
                                author='',
                                status='',
                                word_count=0,
                                chapter_count=0,
                                last_update=''
                            ))
                        except:
                            pass
                except:
                    pass
                
                browser.close()
                
        except Exception as e:
            logger.error(f"浏览器获取小说列表失败: {e}")
        
        return novels
    
    def get_chapter_list(self, novel_id: str) -> List[ChapterInfo]:
        """获取章节列表"""
        logger.info(f"获取小说 {novel_id} 的章节列表...")
        
        chapters = []
        
        try:
            response = self.session.get(
                f"{self.AUTHOR_URL}/api/author/chapters",
                params={'book_id': novel_id},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('code') == 0:
                    for chapter in data.get('data', {}).get('list', []):
                        chapters.append(ChapterInfo(
                            id=str(chapter.get('chapter_id', '')),
                            title=chapter.get('title', '未知'),
                            word_count=chapter.get('word_count', 0),
                            status=chapter.get('status_name', '未知'),
                            create_time=chapter.get('create_time', ''),
                            update_time=chapter.get('update_time', '')
                        ))
            
            logger.info(f"获取到 {len(chapters)} 章")
            return chapters
            
        except Exception as e:
            logger.error(f"获取章节列表失败: {e}")
            return []
    
    def publish_chapter(self, novel_id: str, title: str, content: str, 
                       is_vip: bool = False, author_note: str = '') -> Dict:
        """
        发布章节
        
        Args:
            novel_id: 小说ID
            title: 章节标题
            content: 章节内容
            is_vip: 是否VIP章节
            author_note: 作者的话
        """
        logger.info(f"发布章节: {title}")
        
        try:
            # 构建请求数据
            data = {
                'book_id': novel_id,
                'title': title,
                'content': content,
                'is_vip': 1 if is_vip else 0,
                'author_note': author_note
            }
            
            response = self.session.post(
                f"{self.AUTHOR_URL}/api/author/chapter/create",
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('code') == 0:
                    logger.info(f"章节发布成功: {title}")
                    return {
                        'success': True,
                        'message': '发布成功',
                        'chapter_id': result.get('data', {}).get('chapter_id'),
                        'word_count': len(content)
                    }
                else:
                    logger.error(f"发布失败: {result.get('message')}")
                    return {
                        'success': False,
                        'message': result.get('message', '发布失败')
                    }
            else:
                logger.error(f"请求失败: {response.status_code}")
                return {
                    'success': False,
                    'message': f'请求失败: {response.status_code}'
                }
                
        except Exception as e:
            logger.error(f"发布章节异常: {e}")
            return {
                'success': False,
                'message': f'发布异常: {str(e)}'
            }
    
    def publish_with_browser(self, novel_id: str, title: str, content: str) -> Dict:
        """使用浏览器发布章节"""
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            return {'success': False, 'message': '未安装playwright'}
        
        logger.info(f"使用浏览器发布章节: {title}")
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=False, slow_mo=100)
                
                # 加载cookies
                context = browser.new_context(viewport={'width': 1280, 'height': 800})
                if self.cookies_file.exists():
                    with open(self.cookies_file, 'rb') as f:
                        cookies = pickle.load(f)
                    context.add_cookies(cookies)
                
                page = context.new_page()
                
                # 访问章节发布页面
                publish_url = f"{self.AUTHOR_URL}/workspace/book/{novel_id}/chapter/create"
                page.goto(publish_url, wait_until='networkidle', timeout=60000)
                time.sleep(3)
                
                # 填写章节标题
                try:
                    page.locator('input[name="title"], input[placeholder*="标题"], .chapter-title-input').fill(title)
                    logger.info("已填写章节标题")
                except:
                    logger.warning("未找到章节标题输入框")
                
                # 填写章节内容
                try:
                    page.locator('textarea[name="content"], .chapter-content-editor, [contenteditable="true"]').fill(content)
                    logger.info("已填写章节内容")
                except:
                    logger.warning("未找到章节内容输入框")
                
                # 截图
                screenshot_path = self.skill_dir / f"publish_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                page.screenshot(path=str(screenshot_path), full_page=True)
                logger.info(f"发布页面截图已保存: {screenshot_path}")
                
                print("\n" + "="*70)
                print("请在浏览器中完成以下操作：")
                print("1. 检查章节标题和内容")
                print("2. 点击发布按钮")
                print("="*70)
                input("\n完成后按回车键继续...")
                
                browser.close()
                
                return {
                    'success': True,
                    'message': '章节已提交',
                    'screenshot': str(screenshot_path)
                }
                
        except Exception as e:
            logger.error(f"浏览器发布失败: {e}")
            return {'success': False, 'message': str(e)}
    
    def run_interactive(self):
        """运行交互式发布流程"""
        print("\n" + "="*70)
        print(" "*20 + "七猫小说发布Agent")
        print("="*70)
        
        # 1. 加载cookies
        if not self.load_cookies():
            print("\n未找到登录信息，需要重新登录")
            if not self.login_with_playwright():
                print("登录失败")
                return
        
        # 2. 检查登录状态
        if not self.check_login_status():
            print("\n登录状态已过期，需要重新登录")
            if not self.login_with_playwright():
                print("登录失败")
                return
        
        # 3. 获取小说列表
        print("\n正在获取小说列表...")
        novels = self.get_novel_list()
        
        if not novels:
            print("\n未找到小说，尝试使用浏览器获取...")
            novels = self._get_novel_list_with_browser()
        
        if not novels:
            print("\n未能获取到小说列表")
            return
        
        # 4. 显示小说列表
        print("\n" + "-"*70)
        print("小说列表:")
        print("-"*70)
        for i, novel in enumerate(novels, 1):
            print(f"{i}. {novel.title}")
            print(f"   状态: {novel.status} | 字数: {novel.word_count} | 章节: {novel.chapter_count}")
        print("-"*70)
        
        # 5. 选择小说
        try:
            choice = int(input("\n请选择要操作的小说编号: ")) - 1
            if choice < 0 or choice >= len(novels):
                print("无效选择")
                return
            selected_novel = novels[choice]
        except ValueError:
            print("无效输入")
            return
        
        print(f"\n已选择: {selected_novel.title}")
        
        # 6. 选择操作
        print("\n操作选项:")
        print("1. 查看章节列表")
        print("2. 发布新章节")
        print("3. 退出")
        
        action = input("\n请选择操作: ")
        
        if action == '1':
            # 查看章节列表
            chapters = self.get_chapter_list(selected_novel.id)
            if chapters:
                print("\n" + "-"*70)
                print("章节列表:")
                print("-"*70)
                for chapter in chapters:
                    print(f"{chapter.id}. {chapter.title} ({chapter.word_count}字) - {chapter.status}")
                print("-"*70)
            else:
                print("\n未获取到章节列表")
        
        elif action == '2':
            # 发布新章节
            title = input("请输入章节标题: ")
            print("请输入章节内容（输入END结束）:")
            content_lines = []
            while True:
                line = input()
                if line == 'END':
                    break
                content_lines.append(line)
            content = '\n'.join(content_lines)
            
            print(f"\n即将发布章节: {title}")
            print(f"字数: {len(content)}")
            confirm = input("确认发布? (y/n): ")
            
            if confirm.lower() == 'y':
                result = self.publish_with_browser(selected_novel.id, title, content)
                print(f"\n发布结果: {result['message']}")
        
        print("\n" + "="*70)
        print("操作完成")
        print("="*70)


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='七猫小说发布Agent')
    parser.add_argument('--list', action='store_true', help='列出小说')
    parser.add_argument('--chapters', type=str, help='查看指定小说的章节列表')
    parser.add_argument('--publish', type=str, help='发布章节到指定小说')
    parser.add_argument('--title', type=str, help='章节标题')
    parser.add_argument('--content', type=str, help='章节内容文件')
    parser.add_argument('--interactive', action='store_true', help='交互模式')
    
    args = parser.parse_args()
    
    publisher = QimaoPublisher()
    
    if args.interactive:
        publisher.run_interactive()
    elif args.list:
        # 加载cookies并列出小说
        if publisher.load_cookies():
            novels = publisher.get_novel_list()
            print(json.dumps([{
                'id': n.id,
                'title': n.title,
                'status': n.status,
                'word_count': n.word_count,
                'chapter_count': n.chapter_count
            } for n in novels], ensure_ascii=False, indent=2))
    elif args.chapters:
        # 查看章节列表
        if publisher.load_cookies():
            chapters = publisher.get_chapter_list(args.chapters)
            print(json.dumps([{
                'id': c.id,
                'title': c.title,
                'word_count': c.word_count,
                'status': c.status
            } for c in chapters], ensure_ascii=False, indent=2))
    elif args.publish:
        # 发布章节
        if not args.title or not args.content:
            print("请提供--title和--content参数")
            return
        
        if publisher.load_cookies():
            with open(args.content, 'r', encoding='utf-8') as f:
                content = f.read()
            
            result = publisher.publish_chapter(args.publish, args.title, content)
            print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        # 默认交互模式
        publisher.run_interactive()


if __name__ == '__main__':
    main()
