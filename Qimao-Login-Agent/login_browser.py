#!/usr/bin/env python3
"""
七猫小说浏览器登录助手
打开浏览器让用户手动登录，然后自动保存cookies
"""

import os
import sys
import json
import time
import pickle
import logging
from pathlib import Path
from datetime import datetime

# 技能根目录
SKILL_DIR = Path(__file__).parent.resolve()
COOKIES_FILE = SKILL_DIR / ".qimao_cookies.pkl"
CONFIG_FILE = SKILL_DIR / ".qimao_config.json"
LOGS_DIR = SKILL_DIR / "logs"
LOG_FILE = LOGS_DIR / "login.log"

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
logger = logging.getLogger('QimaoLogin')

try:
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False


class QimaoBrowserLogin:
    """七猫小说浏览器登录助手"""
    
    def __init__(self):
        self.skill_dir = SKILL_DIR
        self.cookies_file = COOKIES_FILE
        self.config_file = CONFIG_FILE
        
        logger.info("七猫小说浏览器登录助手初始化完成")
    
    def open_browser_for_login(self, phone: str = None, password: str = None) -> dict:
        """
        打开浏览器让用户手动登录
        
        Args:
            phone: 手机号（可选，用于预填充）
            password: 密码（可选，用于预填充）
        """
        if not PLAYWRIGHT_AVAILABLE:
            return {
                'success': False,
                'message': '未安装playwright，请运行: pip install playwright && playwright install chromium'
            }
        
        logger.info("启动浏览器进行手动登录...")
        
        try:
            with sync_playwright() as p:
                # 启动有头浏览器
                browser = p.chromium.launch(
                    headless=False,  # 有头模式
                    slow_mo=50
                )
                
                context = browser.new_context(
                    viewport={'width': 1280, 'height': 800}
                )
                
                page = context.new_page()
                
                # 访问七猫小说
                login_url = "https://www.qimao.com/"
                logger.info(f"打开登录页面: {login_url}")
                page.goto(login_url, wait_until='networkidle', timeout=60000)
                
                print("\n" + "="*60)
                print("七猫小说登录助手")
                print("="*60)
                print("\n浏览器已打开，请按以下步骤操作：")
                print("1. 在页面中找到并点击'登录'按钮")
                print("2. 输入手机号和密码")
                if phone:
                    print(f"   手机号: {phone}")
                if password:
                    print(f"   密码: {'*' * len(password)}")
                print("3. 完成登录")
                print("4. 登录成功后，回到这里按回车键")
                print("\n" + "="*60)
                
                # 等待用户完成登录
                input("\n登录完成后请按回车键继续...")
                
                # 等待页面稳定
                time.sleep(3)
                
                # 获取当前URL
                current_url = page.url
                logger.info(f"当前URL: {current_url}")
                
                # 获取cookies
                cookies = context.cookies()
                logger.info(f"获取到 {len(cookies)} 个cookies")
                
                # 保存cookies
                self.save_cookies(cookies)
                
                # 保存配置
                config = {
                    'login_time': datetime.now().isoformat(),
                    'login_type': 'manual',
                    'url': current_url,
                    'cookies_count': len(cookies)
                }
                if phone:
                    config['phone'] = phone
                
                self.save_config(config)
                
                # 截图保存
                screenshot_path = self.skill_dir / "login_success.png"
                page.screenshot(path=str(screenshot_path), full_page=True)
                logger.info(f"截图已保存: {screenshot_path}")
                
                # 关闭浏览器
                browser.close()
                
                print("\n✓ 登录信息已保存！")
                print(f"  Cookies文件: {self.cookies_file}")
                print(f"  配置文件: {self.config_file}")
                print(f"  截图: {screenshot_path}")
                
                return {
                    'success': True,
                    'platform': 'qimao',
                    'message': '登录成功，信息已保存',
                    'cookies_count': len(cookies),
                    'cookies_file': str(self.cookies_file),
                    'screenshot': str(screenshot_path)
                }
                
        except Exception as e:
            logger.error(f"登录过程异常: {e}")
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'platform': 'qimao',
                'message': f'登录异常: {str(e)}'
            }
    
    def save_cookies(self, cookies: list):
        """保存cookies"""
        try:
            with open(self.cookies_file, 'wb') as f:
                pickle.dump(cookies, f)
            logger.info(f"已保存cookies，共 {len(cookies)} 个")
        except Exception as e:
            logger.error(f"保存cookies失败: {e}")
    
    def save_config(self, config: dict):
        """保存配置"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            logger.info("配置已保存")
        except Exception as e:
            logger.error(f"保存配置失败: {e}")
    
    def check_login_status(self) -> dict:
        """检查登录状态"""
        if not self.cookies_file.exists():
            return {
                'logged_in': False,
                'platform': 'qimao',
                'message': '未登录'
            }
        
        try:
            with open(self.cookies_file, 'rb') as f:
                cookies = pickle.load(f)
            
            if not cookies:
                return {
                    'logged_in': False,
                    'platform': 'qimao',
                    'message': '未登录，cookies为空'
                }
            
            # 检查配置文件
            config = {}
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
            
            return {
                'logged_in': True,
                'platform': 'qimao',
                'message': '已登录',
                'cookies_count': len(cookies),
                'login_time': config.get('login_time', '未知'),
                'login_type': config.get('login_type', '未知'),
                'cookies_file': str(self.cookies_file)
            }
        except Exception as e:
            return {
                'logged_in': False,
                'platform': 'qimao',
                'message': f'检查失败: {str(e)}'
            }


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='七猫小说浏览器登录')
    parser.add_argument('--phone', help='手机号')
    parser.add_argument('--password', help='密码')
    parser.add_argument('--status', action='store_true', help='检查登录状态')
    
    args = parser.parse_args()
    
    login = QimaoBrowserLogin()
    
    if args.status:
        # 检查状态
        result = login.check_login_status()
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        # 打开浏览器登录
        result = login.open_browser_for_login(
            phone=args.phone,
            password=args.password
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
