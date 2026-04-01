#!/usr/bin/env python3
"""
七猫小说手动登录辅助工具
生成登录链接，用户可以手动在浏览器中完成登录
"""

import os
import sys
import json
import time
import pickle
import logging
from pathlib import Path
from datetime import datetime
from urllib.parse import quote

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


class QimaoManualLogin:
    """七猫小说手动登录辅助"""
    
    def __init__(self):
        self.cookies_file = COOKIES_FILE
        self.config_file = CONFIG_FILE
        
        logger.info("七猫小说手动登录辅助初始化完成")
    
    def generate_login_guide(self, phone: str, password: str = None) -> dict:
        """生成登录指南"""
        
        password_masked = '*' * len(password) if password else None
        login_type_str = "password" if password else "sms"
        password_display = f"密码: {password_masked}" if password else "登录方式: 验证码登录"
        login_method = "- 使用密码登录" if password else "- 使用短信验证码登录"
        credential_display = f"输入密码: {password_masked}" if password else "点击获取验证码，输入收到的验证码"
        
        guide = f"""
╔══════════════════════════════════════════════════════════════╗
║              七猫小说手动登录指南                             ║
╚══════════════════════════════════════════════════════════════╝

📱 账号信息：
   手机号: {phone}
   {password_display}

🌐 登录步骤：

1. 打开浏览器，访问以下网址：
   https://www.qimao.com/

2. 点击页面右上角的"登录"按钮

3. 选择登录方式：
   {login_method}

4. 输入手机号: {phone}
   {credential_display}

5. 点击"登录"按钮

6. 登录成功后，保持浏览器打开

📋 登录后操作：

登录成功后，您可以通过以下方式获取cookies：

方法1 - 浏览器开发者工具：
   1. 按 F12 打开开发者工具
   2. 切换到"Application"(应用)标签
   3. 在左侧找到"Cookies"
   4. 复制所有cookies信息

方法2 - 浏览器扩展：
   安装 "EditThisCookie" 扩展
   导出cookies为JSON格式

💾 保存cookies：

将获取的cookies保存到以下文件：
   {self.cookies_file}

📝 配置文件：

同时创建配置文件：
   {self.config_file}

内容格式：
{{
  "phone": "{phone}",
  "login_time": "{datetime.now().isoformat()}",
  "login_type": "{login_type_str}"
}}

✅ 验证登录：

保存cookies后，运行以下命令验证：
   python login_manual.py --phone {phone} --verify

🔒 安全提示：

- 请勿在公共电脑上保存登录信息
- 定期更换密码
- 不要将cookies分享给他人

═══════════════════════════════════════════════════════════════
"""
        
        print(guide)
        
        # 保存配置
        config = {
            "phone": phone,
            "login_time": datetime.now().isoformat(),
            "login_type": "password" if password else "sms",
            "guide_generated": True
        }
        
        self.save_config(config)
        
        return {
            "success": True,
            "message": "登录指南已生成",
            "phone": phone,
            "login_url": "https://www.qimao.com/",
            "cookies_file": str(self.cookies_file),
            "config_file": str(self.config_file)
        }
    
    def save_config(self, config: dict):
        """保存配置"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            logger.info("配置已保存")
        except Exception as e:
            logger.error(f"保存配置失败: {e}")
    
    def verify_login(self) -> dict:
        """验证登录状态"""
        if not self.cookies_file.exists():
            return {
                "success": False,
                "message": "未找到cookies文件，请先完成登录",
                "cookies_file": str(self.cookies_file)
            }
        
        try:
            with open(self.cookies_file, 'rb') as f:
                cookies = pickle.load(f)
            
            if not cookies:
                return {
                    "success": False,
                    "message": "cookies为空"
                }
            
            # 检查关键cookie
            key_cookies = ['session', 'token', 'auth', 'user_id']
            found_keys = [k for k in key_cookies if any(k in ck.lower() for ck in cookies.keys())]
            
            return {
                "success": True,
                "message": "cookies文件存在",
                "cookies_count": len(cookies),
                "cookies_keys": list(cookies.keys())[:10],  # 只显示前10个
                "possible_auth_keys": found_keys,
                "cookies_file": str(self.cookies_file)
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"验证失败: {str(e)}"
            }
    
    def create_cookies_template(self, phone: str) -> dict:
        """创建cookies模板文件"""
        template = {
            "domain": ".qimao.com",
            "cookies": [
                {
                    "name": "session",
                    "value": "YOUR_SESSION_HERE",
                    "domain": ".qimao.com",
                    "path": "/"
                },
                {
                    "name": "user_id",
                    "value": "YOUR_USER_ID_HERE",
                    "domain": ".qimao.com",
                    "path": "/"
                }
            ],
            "phone": phone,
            "created_at": datetime.now().isoformat()
        }
        
        template_file = SKILL_DIR / "cookies_template.json"
        with open(template_file, 'w', encoding='utf-8') as f:
            json.dump(template, f, ensure_ascii=False, indent=2)
        
        return {
            "success": True,
            "message": "cookies模板已创建",
            "template_file": str(template_file),
            "instruction": "请手动登录后，将实际cookies替换模板中的占位符"
        }


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='七猫小说手动登录辅助')
    parser.add_argument('--phone', required=True, help='手机号')
    parser.add_argument('--password', help='密码')
    parser.add_argument('--verify', action='store_true', help='验证登录状态')
    parser.add_argument('--template', action='store_true', help='创建cookies模板')
    
    args = parser.parse_args()
    
    login = QimaoManualLogin()
    
    if args.verify:
        # 验证登录
        result = login.verify_login()
        print(json.dumps(result, ensure_ascii=False, indent=2))
    
    elif args.template:
        # 创建模板
        result = login.create_cookies_template(args.phone)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    
    else:
        # 生成登录指南
        result = login.generate_login_guide(args.phone, args.password)
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
