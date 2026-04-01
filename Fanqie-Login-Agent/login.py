#!/usr/bin/env python3
"""番茄小说独立登录Agent - 完全独立的登录系统"""

import os
import sys
import json
import time
import pickle
import logging
import argparse
from pathlib import Path
from datetime import datetime

# 技能根目录（确保独立）
SKILL_DIR = Path(__file__).parent.resolve()
COOKIES_FILE = SKILL_DIR / '.fanqie_cookies.pkl'
CONFIG_FILE = SKILL_DIR / '.fanqie_config.json'
LOGS_DIR = SKILL_DIR / 'logs'
LOG_FILE = LOGS_DIR / 'login.log'

# 确保日志目录存在
LOGS_DIR.mkdir(exist_ok=True)

# 配置日志（独立日志）
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger('FanqieLogin')

# 平台配置
PLATFORM_LOGIN_URL = 'https://fanqienovel.com/'
PLATFORM_AUTHOR_URL = 'https://fanqienovel.com/author/'

# 尝试导入playwright
try:
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    logger.error('Playwright未安装')


def load_config():
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def save_config(config):
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)


def load_cookies():
    if COOKIES_FILE.exists():
        with open(COOKIES_FILE, 'rb') as f:
            return pickle.load(f)
    return None


def save_cookies(cookies):
    with open(COOKIES_FILE, 'wb') as f:
        pickle.dump(cookies, f)


def encrypt_password(password):
    import base64
    return base64.b64encode(password.encode()).decode()


def decrypt_password(encrypted):
    import base64
    return base64.b64decode(encrypted.encode()).decode()


class FanqieLoginAgent:
    """番茄小说登录Agent"""
    def __init__(self):
        self.config = load_config()
        self.cookies = load_cookies()
        self.browser = None
        self.context = None
        self.page = None
    
    def __enter__(self):
        if not PLAYWRIGHT_AVAILABLE:
            raise RuntimeError('Playwright未安装')
        self.playwright = sync_playwright().start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.browser:
            self.browser.close()
        if hasattr(self, 'playwright'):
            self.playwright.stop()
    
    def launch_browser(self, headless=False):
        logger.info('启动浏览器...')
        self.browser = self.playwright.chromium.launch(headless=headless)
        self.context = self.browser.new_context(viewport={'width': 1400, 'height': 900})
        if self.cookies:
            self.context.add_cookies(self.cookies)
            logger.info(f'已加载Cookies ({len(self.cookies)}个)')
        self.page = self.context.new_page()
    
    def check_login_status(self):
        if not self.cookies:
            return False
        try:
            self.launch_browser(headless=True)
            self.page.goto(PLATFORM_AUTHOR_URL)
            time.sleep(3)
            current_url = self.page.url
            if 'login' not in current_url.lower() and 'passport' not in current_url.lower():
                logger.info('登录状态有效')
                return True
            else:
                logger.info('登录已过期')
                return False
        except Exception as e:
            logger.error(f'检查登录状态失败: {e}')
            return False
        finally:
            if self.browser:
                self.browser.close()
                self.browser = None
    
    def login(self, phone, password=None):
                logger.info('开始登录')        try:
            self.launch_browser(headless=False)
            self.page.goto(PLATFORM_LOGIN_URL)
            logger.info('访问登录页面...')
            time.sleep(3)
            logger.info('填写手机号...')
            self.page.fill("input[placeholder*='手机号'], input[type='tel']", phone, timeout=5000)
            time.sleep(1)
            if password:
                logger.info('填写密码...')
                self.page.fill("input[type='password']", password, timeout=5000)
                time.sleep(0.5)
                logger.info('点击登录...')
                self.page.click("button:has-text('登录'), button:has-text('登入')", timeout=5000)
            else:
                logger.info('发送验证码...')
                self.page.click("text=发送验证码, text=获取验证码", timeout=5000)
                logger.info('请查看手机短信，输入验证码后按回车...')
                input('输入验证码后按回车继续...')
            logger.info('等待登录完成...')
            time.sleep(5)
            current_url = self.page.url
            if 'login' not in current_url.lower() and 'passport' not in current_url.lower():
                logger.info('登录成功！')
                cookies = self.context.cookies()
                save_cookies(cookies)
                logger.info(f'Cookies已保存 ({len(cookies)}个)')
                self.config['phone'] = phone
                if password:
                    self.config['password'] = encrypt_password(password)
                self.config['login_time'] = datetime.now().isoformat()
                save_config(self.config)
                return True
            else:
                logger.error('登录失败')
                return False
        except Exception as e:
            logger.error(f'登录失败: {e}')
            return False
    
    def logout(self):
        logger.info('执行登出...')
        if COOKIES_FILE.exists():
            COOKIES_FILE.unlink()
            logger.info('Cookies已删除')
        if 'password' in self.config:
            del self.config['password']
        self.config['logout_time'] = datetime.now().isoformat()
        save_config(self.config)
        logger.info('已登出')


def main():
    parser = argparse.ArgumentParser(description='登录Agent')
    parser.add_argument('--phone', help='手机号')
    parser.add_argument('--password', '-p', help='密码（可选）')
    parser.add_argument('--status', action='store_true', help='检查登录状态')
    parser.add_argument('--logout', action='store_true', help='登出')
    args = parser.parse_args()
    agent = FanqieLoginAgent()
    if args.status:
        with agent:
            if agent.check_login_status():
                print('已登录')
                sys.exit(0)
            else:
                print('未登录')
                sys.exit(1)
    elif args.logout:
        agent.logout()
        sys.exit(0)
    elif args.phone:
        with agent:
            if agent.login(args.phone, args.password):
                sys.exit(0)
            else:
                sys.exit(1)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == '__main__':
    main()