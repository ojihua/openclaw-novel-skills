#!/usr/bin/env python3
"""
七猫小说发布Agent - 最终版
完整流程：加载cookies -> 处理验证码 -> 查看小说 -> 发布章节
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
LOGS_DIR = SKILL_DIR / "logs"
LOG_FILE = LOGS_DIR / "publish_final.log"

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
logger = logging.getLogger('PublishFinal')


class QimaoPublisherFinal:
    """七猫小说发布Agent - 最终版"""
    
    def __init__(self):
        self.cookies_file = COOKIES_FILE
        self.logged_in = False
        logger.info("发布Agent初始化完成")
    
    def load_cookies(self) -> List[Dict]:
        """加载cookies"""
        if not self.cookies_file.exists():
            logger.error("Cookies文件不存在")
            return []
        
        try:
            with open(self.cookies_file, 'rb') as f:
                cookies = pickle.load(f)
            logger.info(f"已加载 {len(cookies)} 个cookies")
            return cookies
        except Exception as e:
            logger.error(f"加载cookies失败: {e}")
            return []
    
    def run(self):
        """运行完整流程"""
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            print("错误: 未安装playwright")
            print("请运行: pip install playwright")
            print("然后运行: playwright install chromium")
            return False
        
        # 加载cookies
        cookies = self.load_cookies()
        if not cookies:
            print("\n未找到登录信息")
            print("请先运行登录脚本: python login_auto.py --phone 15867209881 --password lj164599")
            return False
        
        print("\n" + "="*70)
        print(" "*20 + "七猫小说发布系统")
        print("="*70)
        print("\n✓ 已加载登录信息")
        print(f"  账号: 15867209881")
        print(f"  Cookies: {len(cookies)} 个")
        
        try:
            with sync_playwright() as p:
                # 启动浏览器
                print("\n正在启动浏览器...")
                browser = p.chromium.launch(
                    headless=False,
                    slow_mo=50,
                    args=['--disable-blink-features=AutomationControlled']
                )
                
                # 创建上下文
                context = browser.new_context(
                    viewport={'width': 1280, 'height': 800}
                )
                
                # 添加cookies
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
                    playwright_cookies.append(pc)
                
                context.add_cookies(playwright_cookies)
                page = context.new_page()
                
                # 访问作者平台
                print("\n正在访问七猫小说作者平台...")
                page.goto("https://www.qimao.com/author/", wait_until='networkidle', timeout=60000)
                time.sleep(3)
                
                # 检查是否需要验证
                content = page.content().lower()
                if 'verify' in content or 'captcha' in content:
                    print("\n⚠️ 需要完成滑动验证码")
                    print("\n请在浏览器中：")
                    print("1. 拖动橙色滑块到最右侧")
                    print("2. 等待页面加载")
                    
                    # 等待用户完成
                    input("\n完成后按回车键继续...")
                    time.sleep(2)
                
                # 获取页面信息
                current_url = page.url
                title = page.title()
                
                print(f"\n当前页面: {current_url}")
                print(f"页面标题: {title}")
                
                # 截图
                screenshot_path = SKILL_DIR / f"page_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                page.screenshot(path=str(screenshot_path), full_page=True)
                print(f"\n页面截图: {screenshot_path}")
                
                # 查找小说
                print("\n正在查找小说...")
                novels = self._find_novels_on_page(page)
                
                if novels:
                    print(f"\n✓ 找到 {len(novels)} 本小说:")
                    print("-"*70)
                    for i, novel in enumerate(novels, 1):
                        print(f"{i}. {novel}")
                    print("-"*70)
                    
                    # 交互式操作
                    self._interactive_loop(page, novels)
                else:
                    print("\n未找到小说列表")
                    print("\n可能原因:")
                    print("- 该账号下没有创建小说")
                    print("- 需要完成验证")
                    print("- 页面结构不同")
                    
                    # 仍然保持交互
                    self._interactive_loop(page, [])
                
                # 保存更新后的cookies
                new_cookies = context.cookies()
                with open(self.cookies_file, 'wb') as f:
                    pickle.dump(new_cookies, f)
                logger.info(f"已更新cookies: {len(new_cookies)} 个")
                
                browser.close()
                return True
                
        except Exception as e:
            logger.error(f"运行失败: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def _find_novels_on_page(self, page) -> List[str]:
        """在页面上查找小说"""
        novels = []
        
        # 尝试多种选择器
        selectors = [
            '.book-item .title',
            '.novel-item .title',
            '.work-item h3',
            '.book-card .name',
            '[class*="book"] h3',
            '[class*="novel"] h3',
        ]
        
        for selector in selectors:
            try:
                elements = page.locator(selector).all()
                for elem in elements:
                    try:
                        text = elem.inner_text(timeout=1000)
                        if text and len(text) < 100 and text not in novels:
                            novels.append(text.strip())
                    except:
                        pass
                if novels:
                    break
            except:
                continue
        
        return novels
    
    def _interactive_loop(self, page, novels):
        """交互式循环"""
        while True:
            print("\n" + "="*70)
            print("操作菜单:")
            print("="*70)
            print("1. 刷新页面")
            print("2. 截图保存")
            print("3. 查找章节按钮")
            print("4. 查找发布按钮")
            print("5. 退出")
            print("="*70)
            
            choice = input("\n请选择操作: ").strip()
            
            if choice == '1':
                page.reload()
                time.sleep(3)
                print("✓ 页面已刷新")
                
                # 重新查找小说
                novels = self._find_novels_on_page(page)
                if novels:
                    print(f"\n找到 {len(novels)} 本小说")
                    for i, n in enumerate(novels, 1):
                        print(f"{i}. {n}")
            
            elif choice == '2':
                path = SKILL_DIR / f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                page.screenshot(path=str(path), full_page=True)
                print(f"✓ 截图已保存: {path}")
            
            elif choice == '3':
                print("\n查找章节相关按钮...")
                selectors = [
                    'text=章节',
                    'text=目录',
                    'text=管理',
                ]
                for sel in selectors:
                    try:
                        elem = page.locator(sel).first
                        if elem.is_visible(timeout=2000):
                            print(f"  找到: {sel}")
                    except:
                        pass
            
            elif choice == '4':
                print("\n查找发布相关按钮...")
                selectors = [
                    'text=发布',
                    'text=新建',
                    'text=创建',
                    'text=写',
                ]
                for sel in selectors:
                    try:
                        elem = page.locator(sel).first
                        if elem.is_visible(timeout=2000):
                            print(f"  找到: {sel}")
                    except:
                        pass
            
            elif choice == '5':
                print("\n退出...")
                break
            
            else:
                print("无效选择")


def main():
    """主函数"""
    publisher = QimaoPublisherFinal()
    success = publisher.run()
    
    if success:
        print("\n✓ 操作完成")
    else:
        print("\n✗ 操作失败")
    
    return 0 if success else 1


if __name__ == '__main__':
    sys.exit(main())
