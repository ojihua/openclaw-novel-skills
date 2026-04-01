#!/usr/bin/env python3
"""
七猫小说XVFB有头浏览器登录
使用xvfb在后台运行有头浏览器
"""

import os
import sys
import json
import time
import pickle
import logging
import subprocess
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


class QimaoXvfbLogin:
    """七猫小说XVFB登录"""
    
    def __init__(self):
        self.skill_dir = SKILL_DIR
        self.cookies_file = COOKIES_FILE
        self.config_file = CONFIG_FILE
        
        logger.info("七猫小说XVFB登录初始化完成")
    
    def create_login_script(self, phone: str, password: str) -> Path:
        """创建登录脚本"""
        script_content = f'''#!/usr/bin/env python3
import os
import sys
import json
import time
import pickle
from pathlib import Path
from datetime import datetime
from playwright.sync_api import sync_playwright

SKILL_DIR = Path("{self.skill_dir}")
COOKIES_FILE = SKILL_DIR / ".qimao_cookies.pkl"
CONFIG_FILE = SKILL_DIR / ".qimao_config.json"

phone = "{phone}"
password = "{password}"

print("启动浏览器登录...")
print(f"手机号: {{phone}}")

try:
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False,
            slow_mo=100
        )
        
        context = browser.new_context(
            viewport={{'width': 1280, 'height': 800}}
        )
        
        page = context.new_page()
        
        # 访问七猫
        page.goto("https://www.qimao.com/", wait_until='networkidle', timeout=60000)
        time.sleep(3)
        
        print("\\n浏览器已打开，请完成登录操作...")
        print("1. 点击登录按钮")
        print("2. 选择密码登录")
        print(f"3. 输入手机号: {{phone}}")
        print(f"4. 输入密码: {{password}}")
        print("5. 点击登录")
        print("\\n登录完成后等待5秒...")
        
        # 等待用户登录（60秒超时）
        for i in range(60):
            time.sleep(1)
            current_url = page.url
            if 'user' in current_url or 'author' in current_url:
                print(f"\\n检测到登录成功！URL: {{current_url}}")
                break
        
        time.sleep(3)
        
        # 获取cookies
        cookies = context.cookies()
        print(f"获取到 {{len(cookies)}} 个cookies")
        
        # 保存cookies
        with open(COOKIES_FILE, 'wb') as f:
            pickle.dump(cookies, f)
        print(f"Cookies已保存: {{COOKIES_FILE}}")
        
        # 保存配置
        config = {{
            'phone': phone,
            'login_time': datetime.now().isoformat(),
            'login_type': 'xvfb_headed',
            'url': page.url,
            'cookies_count': len(cookies)
        }}
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        print(f"配置已保存: {{CONFIG_FILE}}")
        
        # 截图
        screenshot = SKILL_DIR / "login_success.png"
        page.screenshot(path=str(screenshot), full_page=True)
        print(f"截图已保存: {{screenshot}}")
        
        browser.close()
        
        print("\\n✓ 登录完成！")
        
except Exception as e:
    print(f"错误: {{e}}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
'''
        
        script_path = self.skill_dir / "login_worker.py"
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(script_content)
        
        # 添加执行权限
        os.chmod(script_path, 0o755)
        
        return script_path
    
    def login(self, phone: str, password: str) -> dict:
        """使用XVFB运行有头浏览器登录"""
        logger.info(f"启动XVFB有头浏览器登录...")
        logger.info(f"手机号: {phone}")
        
        # 创建登录脚本
        script_path = self.create_login_script(phone, password)
        logger.info(f"登录脚本已创建: {script_path}")
        
        print("\n" + "="*70)
        print(" "*20 + "七猫小说登录")
        print("="*70)
        print(f"\n  📱 手机号: {phone}")
        print(f"  🔑 密码: {'*' * len(password)}")
        print("\n  正在启动浏览器...")
        print("="*70 + "\n")
        
        try:
            # 使用xvfb-run运行脚本
            # 设置DISPLAY环境变量
            env = os.environ.copy()
            env['DISPLAY'] = ':99'
            
            # 启动Xvfb
            xvfb_proc = subprocess.Popen(
                ['Xvfb', ':99', '-screen', '0', '1280x800x24', '-ac'],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            
            time.sleep(2)
            
            # 运行登录脚本
            result = subprocess.run(
                [sys.executable, str(script_path)],
                capture_output=True,
                text=True,
                timeout=120,
                env=env
            )
            
            # 终止Xvfb
            xvfb_proc.terminate()
            xvfb_proc.wait()
            
            print(result.stdout)
            if result.stderr:
                print("错误输出:", result.stderr)
            
            # 检查是否成功
            if self.cookies_file.exists():
                with open(self.cookies_file, 'rb') as f:
                    cookies = pickle.load(f)
                
                return {
                    'success': True,
                    'platform': 'qimao',
                    'phone': phone,
                    'message': '登录成功',
                    'cookies_count': len(cookies),
                    'cookies_file': str(self.cookies_file),
                    'config_file': str(self.config_file)
                }
            else:
                return {
                    'success': False,
                    'platform': 'qimao',
                    'phone': phone,
                    'message': '登录失败，未生成cookies文件'
                }
                
        except subprocess.TimeoutExpired:
            logger.error("登录超时")
            return {
                'success': False,
                'platform': 'qimao',
                'phone': phone,
                'message': '登录超时'
            }
        except Exception as e:
            logger.error(f"登录异常: {e}")
            return {
                'success': False,
                'platform': 'qimao',
                'phone': phone,
                'message': f'登录异常: {str(e)}'
            }


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='七猫小说XVFB登录')
    parser.add_argument('--phone', required=True, help='手机号')
    parser.add_argument('--password', required=True, help='密码')
    
    args = parser.parse_args()
    
    login = QimaoXvfbLogin()
    result = login.login(args.phone, args.password)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
