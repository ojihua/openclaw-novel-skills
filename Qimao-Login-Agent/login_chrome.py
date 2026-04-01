#!/usr/bin/env python3
"""
七猫小说Chrome/Chromium有头浏览器登录
使用系统已安装的Chromium浏览器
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

# Chromium路径
CHROMIUM_PATH = "/usr/bin/chromium"


class QimaoChromeLogin:
    """七猫小说Chrome/Chromium登录"""
    
    def __init__(self):
        self.skill_dir = SKILL_DIR
        self.cookies_file = COOKIES_FILE
        self.config_file = CONFIG_FILE
        
        # 检查Chromium是否存在
        if not Path(CHROMIUM_PATH).exists():
            raise FileNotFoundError(f"未找到Chromium浏览器: {CHROMIUM_PATH}")
        
        logger.info(f"七猫小说Chromium登录初始化完成")
        logger.info(f"Chromium路径: {CHROMIUM_PATH}")
    
    def login(self, phone: str, password: str) -> dict:
        """
        使用Chromium有头浏览器登录
        
        Args:
            phone: 手机号
            password: 密码
        """
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            return {
                'success': False,
                'message': '未安装playwright，请运行: pip install playwright'
            }
        
        logger.info(f"启动Chromium有头浏览器登录...")
        logger.info(f"手机号: {phone}")
        
        try:
            with sync_playwright() as p:
                # 启动Chromium浏览器（有头模式）
                logger.info("正在启动Chromium浏览器...")
                browser = p.chromium.launch(
                    executable_path=CHROMIUM_PATH,
                    headless=False,  # 有头模式，显示浏览器窗口
                    slow_mo=100,     # 减慢操作速度
                    args=[
                        '--disable-blink-features=AutomationControlled',
                        '--disable-web-security',
                        '--disable-features=IsolateOrigins,site-per-process',
                    ]
                )
                
                # 创建浏览器上下文
                context = browser.new_context(
                    viewport={'width': 1280, 'height': 800},
                    user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                )
                
                # 创建新页面
                page = context.new_page()
                
                # 访问七猫小说
                login_url = "https://www.qimao.com/"
                logger.info(f"访问: {login_url}")
                
                page.goto(login_url, wait_until='networkidle', timeout=60000)
                
                # 等待页面加载
                time.sleep(3)
                
                print("\n" + "="*70)
                print(" "*20 + "七猫小说登录")
                print("="*70)
                print()
                print(f"  📱 手机号: {phone}")
                print(f"  🔑 密码: {'*' * len(password)}")
                print()
                print("  请在浏览器中完成以下操作：")
                print("  1. 点击页面上的'登录'按钮")
                print("  2. 选择'密码登录'")
                print("  3. 输入手机号和密码")
                print("  4. 点击'登录'按钮")
                print("  5. 完成验证码（如有）")
                print()
                print("  登录成功后，请回到这里按回车键继续...")
                print()
                print("="*70)
                
                # 等待用户完成登录
                input("\n按回车键确认登录完成...")
                
                # 等待页面稳定
                time.sleep(3)
                
                # 获取当前URL
                current_url = page.url
                logger.info(f"当前URL: {current_url}")
                
                # 获取页面标题
                title = page.title()
                logger.info(f"页面标题: {title}")
                
                # 获取cookies
                cookies = context.cookies()
                logger.info(f"获取到 {len(cookies)} 个cookies")
                
                # 保存cookies
                self._save_cookies(cookies)
                
                # 保存配置
                self._save_config({
                    'phone': phone,
                    'login_time': datetime.now().isoformat(),
                    'login_type': 'chromium_headed',
                    'url': current_url,
                    'title': title,
                    'cookies_count': len(cookies)
                })
                
                # 截图保存
                screenshot_path = self.skill_dir / f"login_success_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                page.screenshot(path=str(screenshot_path), full_page=True)
                logger.info(f"截图已保存: {screenshot_path}")
                
                # 关闭浏览器
                browser.close()
                
                print("\n" + "="*70)
                print("✓ 登录信息已保存！")
                print("="*70)
                print(f"  Cookies文件: {self.cookies_file}")
                print(f"  配置文件: {self.config_file}")
                print(f"  截图: {screenshot_path}")
                print("="*70)
                
                return {
                    'success': True,
                    'platform': 'qimao',
                    'phone': phone,
                    'message': '登录成功',
                    'url': current_url,
                    'title': title,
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
                'phone': phone,
                'message': f'登录异常: {str(e)}'
            }
    
    def _save_cookies(self, cookies: list):
        """保存cookies"""
        try:
            with open(self.cookies_file, 'wb') as f:
                pickle.dump(cookies, f)
            logger.info(f"已保存cookies，共 {len(cookies)} 个")
        except Exception as e:
            logger.error(f"保存cookies失败: {e}")
    
    def _save_config(self, config: dict):
        """保存配置"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            logger.info("配置已保存")
        except Exception as e:
            logger.error(f"保存配置失败: {e}")
    
    def check_status(self) -> dict:
        """检查登录状态"""
        if not self.cookies_file.exists():
            return {
                'logged_in': False,
                'message': '未登录，未找到cookies文件'
            }
        
        try:
            with open(self.cookies_file, 'rb') as f:
                cookies = pickle.load(f)
            
            if not cookies:
                return {
                    'logged_in': False,
                    'message': '未登录，cookies为空'
                }
            
            # 读取配置
            config = {}
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
            
            return {
                'logged_in': True,
                'message': '已登录',
                'phone': config.get('phone'),
                'login_time': config.get('login_time'),
                'login_type': config.get('login_type'),
                'cookies_count': len(cookies),
                'cookies_file': str(self.cookies_file)
            }
        except Exception as e:
            return {
                'logged_in': False,
                'message': f'检查失败: {str(e)}'
            }


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='七猫小说Chromium有头浏览器登录')
    parser.add_argument('--phone', required=True, help='手机号')
    parser.add_argument('--password', required=True, help='密码')
    parser.add_argument('--status', action='store_true', help='检查登录状态')
    
    args = parser.parse_args()
    
    try:
        login = QimaoChromeLogin()
    except FileNotFoundError as e:
        print(f"错误: {e}")
        print("\n请安装Chromium浏览器:")
        print("  sudo apt-get install chromium-browser")
        sys.exit(1)
    
    if args.status:
        # 检查状态
        result = login.check_status()
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        # 登录
        result = login.login(args.phone, args.password)
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
