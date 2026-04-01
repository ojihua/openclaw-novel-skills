#!/usr/bin/env python3
"""
书旗小说登录Agent - 集成Cognee记忆系统
基于七猫登录Agent成功经验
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
COOKIES_FILE = SKILL_DIR / '.shuqi_cookies.pkl'
CONFIG_FILE = SKILL_DIR / '.shuqi_config.json'
LOGS_DIR = SKILL_DIR / 'logs'
LOG_FILE = LOGS_DIR / 'login_cognee.log'

# Cognee集成
COGNEE_DIR = Path('/app/working/workspaces/default/skills/cognee-memory')
sys.path.insert(0, str(COGGNEE_DIR))

try:
    from core.cognee_memory import CogneeMemory
    COGNEE_AVAILABLE = True
except ImportError:
    COGNEE_AVAILABLE = False
    print("⚠️ Cognee未安装")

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
logger = logging.getLogger('ShuqiLoginCognee')

# 平台配置
PLATFORM_LOGIN_URL = 'https://write.shuqi.com/login'
PLATFORM_AUTHOR_URL = 'https://write.shuqi.com/author'

# 尝试导入playwright
try:
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    logger.error("Playwright未安装")


def save_cookies(cookies):
    """保存cookies"""
    with open(COOKIES_FILE, 'wb') as f:
        pickle.dump(cookies, f)
    logger.info(f'Cookies已保存 ({len(cookies)}个)')


def load_cookies():
    """加载cookies"""
    if COOKIES_FILE.exists():
        with open(COOKIES_FILE, 'rb') as f:
            return pickle.load(f)
    return []


def save_config(config):
    """保存配置"""
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)


def load_config():
    """加载配置"""
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


class ShuqiLoginAgentWithCognee:
    """书旗登录Agent - Cognee增强版"""
    
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        self.cookies = load_cookies()
        self.config = load_config()
        self.cognee = None
        
        # 初始化Cognee
        if COGNEE_AVAILABLE:
            try:
                self.cognee = CogneeMemory(agent_id="shuqi-login-agent")
                logger.info("Cognee记忆系统已初始化")
            except Exception as e:
                logger.warning(f"Cognee初始化失败: {e}")
    
    def __enter__(self):
        if PLAYWRIGHT_AVAILABLE:
            self.playwright = sync_playwright().start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
    
    def record_to_cognee(self, event_type, data):
        """记录事件到Cognee"""
        if self.cognee:
            try:
                memory_text = f"[{event_type}] {json.dumps(data, ensure_ascii=False)}"
                self.cognee.add_memory(memory_text, {
                    "type": event_type,
                    "timestamp": datetime.now().isoformat(),
                    "platform": "shuqi"
                })
            except Exception as e:
                logger.warning(f"Cognee记录失败: {e}")
    
    def launch_browser(self, headless=False):
        """启动浏览器"""
        logger.info('启动浏览器...')
        self.browser = self.playwright.chromium.launch(headless=headless)
        self.context = self.browser.new_context(viewport={'width': 1400, 'height': 900})
        if self.cookies:
            self.context.add_cookies(self.cookies)
            logger.info(f'已加载Cookies ({len(self.cookies)}个)')
        self.page = self.context.new_page()
    
    def check_login_status(self):
        """检查登录状态"""
        if not self.cookies:
            return False
        try:
            self.launch_browser(headless=True)
            self.page.goto(PLATFORM_AUTHOR_URL)
            time.sleep(3)
            current_url = self.page.url
            if 'login' not in current_url.lower():
                logger.info('登录状态有效')
                self.record_to_cognee("login_check", {"status": "valid", "url": current_url})
                return True
            else:
                logger.info('登录已过期')
                self.record_to_cognee("login_check", {"status": "expired"})
                return False
        except Exception as e:
            logger.error(f'检查登录状态失败: {e}')
            self.record_to_cognee("login_check", {"status": "error", "error": str(e)})
            return False
        finally:
            if self.browser:
                self.browser.close()
                self.browser = None
    
    def login(self, phone, password):
        """执行登录 - 基于七猫成功经验"""
        logger.info('开始登录')
        self.record_to_cognee("login_start", {"phone": phone})
        
        try:
            self.launch_browser(headless=False)  # 使用有头模式
            
            logger.info('访问登录页面...')
            self.page.goto(PLATFORM_LOGIN_URL)
            time.sleep(3)
            
            logger.info('填写手机号...')
            self.page.fill("input[placeholder*='手机号'], input[type='tel']", phone, timeout=5000)
            time.sleep(1)
            
            logger.info('填写密码...')
            self.page.fill("input[type='password']", password, timeout=5000)
            time.sleep(0.5)
            
            logger.info('点击登录...')
            self.page.click("button:has-text('登录')", timeout=5000)
            
            logger.info('等待登录完成...')
            time.sleep(5)
            
            current_url = self.page.url
            if 'login' not in current_url.lower():
                logger.info('登录成功！')
                
                # 保存cookies
                cookies = self.context.cookies()
                save_cookies(cookies)
                
                # 保存配置
                self.config['phone'] = phone
                self.config['login_time'] = datetime.now().isoformat()
                save_config(self.config)
                
                # 记录到Cognee
                self.record_to_cognee("login_success", {
                    "phone": phone,
                    "url": current_url,
                    "cookies_count": len(cookies)
                })
                
                return True
            else:
                logger.error('登录失败')
                self.record_to_cognee("login_failed", {"url": current_url})
                return False
                
        except Exception as e:
            logger.error(f'登录失败: {e}')
            self.record_to_cognee("login_error", {"error": str(e)})
            return False
    
    def get_login_insights(self):
        """从Cognee获取登录洞察"""
        if not self.cognee:
            return None
        
        try:
            # 搜索相关记忆
            results = self.cognee.search_memories("登录", top_k=10)
            return results
        except Exception as e:
            logger.warning(f"获取洞察失败: {e}")
            return None


def main():
    parser = argparse.ArgumentParser(description='书旗登录Agent - Cognee版')
    parser.add_argument('--phone', default='15867209881', help='手机号')
    parser.add_argument('--password', default='Lj164599', help='密码')
    parser.add_argument('--status', action='store_true', help='检查登录状态')
    parser.add_argument('--insights', action='store_true', help='获取登录洞察')
    args = parser.parse_args()
    
    agent = ShuqiLoginAgentWithCognee()
    
    if args.insights:
        insights = agent.get_login_insights()
        print("\n登录洞察:")
        print(json.dumps(insights, ensure_ascii=False, indent=2))
        return
    
    if args.status:
        with agent:
            if agent.check_login_status():
                print('✅ 已登录')
                sys.exit(0)
            else:
                print('❌ 未登录')
                sys.exit(1)
    else:
        with agent:
            if agent.login(args.phone, args.password):
                print('✅ 登录成功')
                sys.exit(0)
            else:
                print('❌ 登录失败')
                sys.exit(1)


if __name__ == '__main__':
    main()
