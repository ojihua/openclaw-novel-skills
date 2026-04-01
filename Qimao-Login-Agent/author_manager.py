#!/usr/bin/env python3
"""
七猫作者后台管理Agent
功能：登录、查看作品、发布章节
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
COOKIES_FILE = SKILL_DIR / ".qimao_author_cookies.pkl"
CONFIG_FILE = SKILL_DIR / ".qimao_author_config.json"
LOGS_DIR = SKILL_DIR / "logs"
LOG_FILE = LOGS_DIR / "author_manager.log"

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
logger = logging.getLogger('AuthorManager')


class QimaoAuthorManager:
    """七猫作者后台管理"""
    
    LOGIN_URL = "https://zuozhe.qimao.com/front/register-login/login?redirect=%2Ffront%2Findex"
    HOME_URL = "https://zuozhe.qimao.com/front/index"
    
    def __init__(self):
        self.cookies_file = COOKIES_FILE
        self.config_file = CONFIG_FILE
        self.browser = None
        self.context = None
        self.page = None
        logger.info("作者管理Agent初始化")
    
    def start_browser(self):
        """启动浏览器"""
        try:
            from playwright.sync_api import sync_playwright
            self.p = sync_playwright().start()
            
            self.browser = self.p.chromium.launch(
                headless=False,
                slow_mo=50,
                args=['--disable-blink-features=AutomationControlled']
            )
            
            self.context = self.browser.new_context(
                viewport={'width': 1280, 'height': 800}
            )
            
            self.page = self.context.new_page()
            logger.info("浏览器已启动")
            return True
        except Exception as e:
            logger.error(f"启动浏览器失败: {e}")
            return False
    
    def load_cookies(self) -> List[Dict]:
        """加载cookies"""
        if not self.cookies_file.exists():
            return []
        try:
            with open(self.cookies_file, 'rb') as f:
                return pickle.load(f)
        except:
            return []
    
    def save_cookies(self):
        """保存cookies"""
        if self.context:
            cookies = self.context.cookies()
            with open(self.cookies_file, 'wb') as f:
                pickle.dump(cookies, f)
            logger.info(f"已保存 {len(cookies)} 个cookies")
    
    def login(self, phone: str = '15867209881', password: str = 'lj164599') -> bool:
        """登录"""
        if not self.page:
            if not self.start_browser():
                return False
        
        print("\n" + "="*70)
        print(" "*25 + "七猫作者后台登录")
        print("="*70)
        
        # 访问登录页
        print(f"\n访问登录页面...")
        self.page.goto(self.LOGIN_URL, wait_until='networkidle', timeout=60000)
        time.sleep(2)
        
        # 切换到账号密码登录
        print("切换到账号密码登录...")
        try:
            tab = self.page.locator('text=账号密码登录').first
            tab.click()
            time.sleep(1)
        except:
            pass
        
        # 填写信息
        print(f"填写账号: {phone}")
        self.page.locator('input[placeholder="手机号"]').fill(phone)
        
        print("填写密码...")
        self.page.locator('input[placeholder="密码"]').fill(password)
        
        # 勾选协议
        try:
            self.page.locator('.el-checkbox').first.click()
        except:
            pass
        
        # 截图
        screenshot = SKILL_DIR / f"login_ready_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        self.page.screenshot(path=str(screenshot), full_page=True)
        
        # 点击登录
        print("\n点击登录按钮...")
        try:
            self.page.evaluate('() => document.querySelector(".qm-btn.important.huge").click()')
        except:
            pass
        
        # 等待结果
        print("等待登录结果...")
        time.sleep(5)
        
        # 检查是否成功
        current_url = self.page.url
        print(f"当前URL: {current_url}")
        
        if 'login' not in current_url.lower():
            print("\n✓ 登录成功！")
            self.save_cookies()
            
            # 保存配置
            config = {
                'phone': phone,
                'login_time': datetime.now().isoformat(),
                'url': current_url
            }
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            
            return True
        else:
            print("\n✗ 登录失败")
            return False
    
    def check_login(self) -> bool:
        """检查是否已登录"""
        cookies = self.load_cookies()
        if not cookies:
            return False
        
        if not self.page:
            if not self.start_browser():
                return False
        
        # 添加cookies
        try:
            self.context.add_cookies(cookies)
            
            # 访问首页
            self.page.goto(self.HOME_URL, wait_until='networkidle', timeout=30000)
            time.sleep(2)
            
            current_url = self.page.url
            if 'login' not in current_url.lower():
                logger.info("已登录状态有效")
                return True
        except Exception as e:
            logger.error(f"检查登录失败: {e}")
        
        return False
    
    def get_works(self) -> List[Dict]:
        """获取作品列表"""
        if not self.page:
            print("未登录")
            return []
        
        print("\n正在获取作品列表...")
        
        # 访问作品管理页面
        try:
            self.page.goto("https://zuozhe.qimao.com/front/book/list", 
                          wait_until='networkidle', timeout=30000)
            time.sleep(3)
        except Exception as e:
            logger.error(f"访问作品列表失败: {e}")
            return []
        
        # 截图
        screenshot = SKILL_DIR / f"works_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        self.page.screenshot(path=str(screenshot), full_page=True)
        print(f"截图已保存: {screenshot}")
        
        # 查找作品
        works = []
        selectors = [
            '.book-item',
            '.work-item',
            '[class*="book"]',
        ]
        
        for selector in selectors:
            try:
                elements = self.page.locator(selector).all()
                for elem in elements:
                    try:
                        title = elem.locator('.title, h3, h4').first.inner_text(timeout=1000)
                        works.append({'title': title})
                    except:
                        pass
                if works:
                    break
            except:
                continue
        
        return works
    
    def publish_chapter(self, book_title: str, chapter_title: str, content: str):
        """发布章节"""
        if not self.page:
            print("未登录")
            return False
        
        print(f"\n发布章节: {chapter_title}")
        
        # 这里需要实现具体的发布逻辑
        # 由于页面结构复杂，建议手动操作
        
        print("\n请在浏览器中手动操作：")
        print(f"1. 找到小说: {book_title}")
        print("2. 点击'章节管理'或'发布章节'")
        print(f"3. 填写标题: {chapter_title}")
        print(f"4. 填写内容（{len(content)}字）")
        print("5. 点击发布")
        
        input("\n按回车键继续...")
        return True
    
    def interactive_menu(self):
        """交互式菜单"""
        while True:
            print("\n" + "="*70)
            print(" "*25 + "七猫作者后台")
            print("="*70)
            print("\n1. 查看作品列表")
            print("2. 发布章节")
            print("3. 截图保存")
            print("4. 刷新页面")
            print("5. 退出")
            print("="*70)
            
            choice = input("\n请选择: ").strip()
            
            if choice == '1':
                works = self.get_works()
                if works:
                    print(f"\n找到 {len(works)} 部作品:")
                    for i, w in enumerate(works, 1):
                        print(f"{i}. {w['title']}")
                else:
                    print("\n未找到作品")
            
            elif choice == '2':
                book = input("请输入小说名称: ")
                chapter = input("请输入章节标题: ")
                print("请输入章节内容（多行，输入END结束）:")
                lines = []
                while True:
                    line = input()
                    if line == 'END':
                        break
                    lines.append(line)
                content = '\n'.join(lines)
                self.publish_chapter(book, chapter, content)
            
            elif choice == '3':
                screenshot = SKILL_DIR / f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                self.page.screenshot(path=str(screenshot), full_page=True)
                print(f"截图已保存: {screenshot}")
            
            elif choice == '4':
                self.page.reload()
                time.sleep(3)
                print("页面已刷新")
            
            elif choice == '5':
                print("\n保存cookies并退出...")
                self.save_cookies()
                break
            
            else:
                print("无效选择")
    
    def run(self):
        """运行主流程"""
        # 检查是否已登录
        if self.check_login():
            print("\n✓ 已登录")
        else:
            print("\n需要登录")
            if not self.login():
                print("登录失败")
                return False
        
        # 显示交互菜单
        self.interactive_menu()
        
        # 关闭浏览器
        if self.browser:
            self.browser.close()
        
        return True


def main():
    manager = QimaoAuthorManager()
    success = manager.run()
    
    if success:
        print("\n✓ 操作完成")
    else:
        print("\n✗ 操作失败")
    
    return 0 if success else 1


if __name__ == '__main__':
    sys.exit(main())
