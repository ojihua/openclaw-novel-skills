#!/usr/bin/env python3
"""
小说平台登录管理器
统一管理起点中文网、番茄小说、七猫小说等平台的登录
"""

import os
import sys
import json
import subprocess
from pathlib import Path
from typing import Optional, Dict, Any

# 配置
CONFIG_DIR = Path.home() / ".novel_platforms"
CONFIG_FILE = CONFIG_DIR / "config.json"

# 平台配置
PLATFORMS = {
    'qidian': {
        'name': '起点中文网',
        'skill_dir': 'Qidian Login Agent',
        'login_script': 'login.py',
        'env_username': 'QIDIAN_USERNAME',
        'env_password': 'QIDIAN_PASSWORD',
    },
    'fanqie': {
        'name': '番茄小说',
        'skill_dir': 'Fanqie Login Agent',
        'login_script': 'login.py',
        'env_username': 'FANQIE_USERNAME',
        'env_password': 'FANQIE_PASSWORD',
    },
    'qimao': {
        'name': '七猫小说',
        'skill_dir': 'Qimao Login Agent',
        'login_script': 'login.py',
        'env_username': 'QIMAO_PHONE',
        'env_password': 'QIMAO_PASSWORD',
    },
}


def get_skill_path(platform: str) -> Optional[Path]:
    """获取平台技能的登录脚本路径"""
    if platform not in PLATFORMS:
        return None
    
    platform_config = PLATFORMS[platform]
    skill_dir = platform_config['skill_dir']
    login_script = platform_config['login_script']
    
    # 尝试多个可能的路径
    possible_paths = [
        Path(__file__).parent.parent / skill_dir / login_script,
        Path("/app/working/workspaces/default/active_skills") / skill_dir / login_script,
        Path.home() / ".openclaw" / "skills" / skill_dir / login_script,
    ]
    
    for path in possible_paths:
        if path.exists():
            return path
    
    return None


def load_config() -> Dict[str, Any]:
    """加载配置文件"""
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def save_config(config: Dict[str, Any]):
    """保存配置文件"""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)


def login_platform(platform: str, username: str = None, password: str = None, 
                   phone: str = None, sms_code: str = None, qrcode: bool = False,
                   headless: bool = True) -> Dict[str, Any]:
    """
    登录指定平台
    
    Args:
        platform: 平台标识 (qidian, fanqie, qimao)
        username: 用户名/账号
        password: 密码
        phone: 手机号（七猫专用）
        sms_code: 短信验证码（七猫专用）
        qrcode: 是否使用扫码登录（番茄专用）
        headless: 是否使用无头模式
    
    Returns:
        dict: 登录结果
    """
    if platform not in PLATFORMS:
        return {'success': False, 'error': f'不支持的平台: {platform}'}
    
    script_path = get_skill_path(platform)
    if not script_path:
        return {'success': False, 'error': f'未找到{PLATFORMS[platform]["name"]}的登录脚本'}
    
    platform_config = PLATFORMS[platform]
    
    # 构建命令
    cmd = [sys.executable, str(script_path)]
    
    # 添加参数
    if platform == 'qidian':
        if username:
            cmd.extend(['--username', username])
        if password:
            cmd.extend(['--password', password])
    
    elif platform == 'fanqie':
        if qrcode:
            cmd.append('--qrcode')
        else:
            if username:
                cmd.extend(['--username', username])
            if password:
                cmd.extend(['--password', password])
    
    elif platform == 'qimao':
        if phone:
            cmd.extend(['--phone', phone])
        if sms_code:
            cmd.extend(['--sms-code', sms_code])
        elif password:
            cmd.extend(['--password', password])
    
    if not headless:
        cmd.append('--headed')
    
    # 执行登录
    try:
        print(f"正在登录 {platform_config['name']}...")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        
        if result.returncode == 0:
            print(f"  ✓ {platform_config['name']} 登录成功")
            return {'success': True, 'platform': platform, 'output': result.stdout}
        else:
            print(f"  ✗ {platform_config['name']} 登录失败")
            return {'success': False, 'platform': platform, 'error': result.stderr}
    
    except subprocess.TimeoutExpired:
        print(f"  ✗ {platform_config['name']} 登录超时")
        return {'success': False, 'platform': platform, 'error': '登录超时'}
    except Exception as e:
        print(f"  ✗ {platform_config['name']} 登录异常: {e}")
        return {'success': False, 'platform': platform, 'error': str(e)}


def check_platform_status(platform: str) -> Dict[str, Any]:
    """检查平台登录状态"""
    if platform not in PLATFORMS:
        return {'success': False, 'error': f'不支持的平台: {platform}'}
    
    script_path = get_skill_path(platform)
    if not script_path:
        return {'success': False, 'error': f'未找到{PLATFORMS[platform]["name"]}的登录脚本'}
    
    platform_config = PLATFORMS[platform]
    
    cmd = [sys.executable, str(script_path), '--check']
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            try:
                status = json.loads(result.stdout)
                return {'success': True, 'platform': platform, 'status': status}
            except:
                return {'success': True, 'platform': platform, 'output': result.stdout}
        else:
            return {'success': False, 'platform': platform, 'error': result.stderr}
    
    except Exception as e:
        return {'success': False, 'platform': platform, 'error': str(e)}


def login_all_from_config():
    """从配置文件批量登录所有平台"""
    config = load_config()
    
    if not config:
        print("错误: 未找到配置文件")
        print(f"请创建配置文件: {CONFIG_FILE}")
        print("\n配置文件示例:")
        print(json.dumps({
            "qidian": {"username": "your_username", "password": "your_password"},
            "fanqie": {"username": "your_phone", "password": "your_password"},
            "qimao": {"phone": "your_phone", "password": "your_password"}
        }, ensure_ascii=False, indent=2))
        return
    
    results = []
    
    for platform, platform_config in config.items():
        if platform not in PLATFORMS:
            print(f"跳过未知平台: {platform}")
            continue
        
        # 获取登录信息
        username = platform_config.get('username')
        password = platform_config.get('password')
        phone = platform_config.get('phone')
        login_type = platform_config.get('login_type', 'password')
        
        # 执行登录
        if platform == 'qidian':
            result = login_platform(platform, username=username, password=password)
        elif platform == 'fanqie':
            if login_type == 'qrcode':
                result = login_platform(platform, qrcode=True, headless=False)
            else:
                result = login_platform(platform, username=username, password=password)
        elif platform == 'qimao':
            result = login_platform(platform, phone=phone or username, password=password)
        
        results.append(result)
    
    # 输出结果
    print("\n" + "="*50)
    print("批量登录结果:")
    print("="*50)
    
    success_count = sum(1 for r in results if r.get('success'))
    total_count = len(results)
    
    for result in results:
        platform = result.get('platform', 'unknown')
        platform_name = PLATFORMS.get(platform, {}).get('name', platform)
        
        if result.get('success'):
            print(f"  ✓ {platform_name}: 登录成功")
        else:
            error = result.get('error', '未知错误')
            print(f"  ✗ {platform_name}: {error}")
    
    print(f"\n总计: {success_count}/{total_count} 个平台登录成功")


def check_all_status():
    """检查所有平台登录状态"""
    print("正在检查所有平台登录状态...\n")
    
    for platform in PLATFORMS:
        result = check_platform_status(platform)
        platform_name = PLATFORMS[platform]['name']
        
        if result.get('success'):
            status = result.get('status', {})
            if status.get('logged_in'):
                print(f"  ✓ {platform_name}: 已登录")
            else:
                print(f"  ✗ {platform_name}: 未登录 ({status.get('error', '未知')})")
        else:
            error = result.get('error', '检查失败')
            print(f"  ? {platform_name}: {error}")


def logout_all():
    """登出所有平台（删除保存的cookies）"""
    print("正在登出所有平台...")
    
    for platform in PLATFORMS:
        platform_config = PLATFORMS[platform]
        skill_dir = platform_config['skill_dir']
        
        # 删除cookie文件
        possible_paths = [
            Path(__file__).parent.parent / skill_dir / f".{platform}_cookies.pkl",
            Path("/app/working/workspaces/default/active_skills") / skill_dir / f".{platform}_cookies.pkl",
        ]
        
        for path in possible_paths:
            if path.exists():
                path.unlink()
                print(f"  ✓ {platform_config['name']}: 已清除登录状态")
                break
    
    print("\n所有平台已登出")


def interactive_login():
    """交互式登录"""
    print("小说平台登录管理器")
    print("="*50)
    print("\n支持的平台:")
    
    for i, (key, config) in enumerate(PLATFORMS.items(), 1):
        print(f"  {i}. {config['name']} ({key})")
    
    print("\n请选择要登录的平台 (输入数字或平台名，输入'all'登录所有):")
    choice = input("> ").strip().lower()
    
    if choice == 'all':
        login_all_from_config()
        return
    
    # 解析选择
    platform = None
    if choice.isdigit():
        idx = int(choice) - 1
        if 0 <= idx < len(PLATFORMS):
            platform = list(PLATFORMS.keys())[idx]
    elif choice in PLATFORMS:
        platform = choice
    
    if not platform:
        print("无效的选择")
        return
    
    # 获取登录信息
    platform_config = PLATFORMS[platform]
    print(f"\n正在登录 {platform_config['name']}")
    
    if platform == 'qidian':
        username = input("请输入起点账号: ").strip()
        password = input("请输入密码: ").strip()
        result = login_platform(platform, username=username, password=password, headless=False)
    
    elif platform == 'fanqie':
        print("登录方式:")
        print("  1. 账号密码登录")
        print("  2. 扫码登录")
        login_type = input("请选择 (1/2): ").strip()
        
        if login_type == '2':
            result = login_platform(platform, qrcode=True, headless=False)
        else:
            username = input("请输入手机号: ").strip()
            password = input("请输入密码: ").strip()
            result = login_platform(platform, username=username, password=password, headless=False)
    
    elif platform == 'qimao':
        print("登录方式:")
        print("  1. 密码登录")
        print("  2. 验证码登录")
        login_type = input("请选择 (1/2): ").strip()
        
        phone = input("请输入手机号: ").strip()
        
        if login_type == '2':
            print("请确保已收到短信验证码")
            sms_code = input("请输入验证码: ").strip()
            result = login_platform(platform, phone=phone, sms_code=sms_code, headless=False)
        else:
            password = input("请输入密码: ").strip()
            result = login_platform(platform, phone=phone, password=password, headless=False)
    
    if result.get('success'):
        print(f"\n✓ {platform_config['name']} 登录成功！")
    else:
        error = result.get('error', '未知错误')
        print(f"\n✗ {platform_config['name']} 登录失败: {error}")


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='小说平台登录管理器',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s                          # 交互式登录
  %(prog)s login qidian -u 账号 -p 密码    # 登录起点
  %(prog)s login fanqie --qrcode           # 番茄扫码登录
  %(prog)s login qimao --phone 手机号 -p 密码  # 七猫密码登录
  %(prog)s login-all                       # 批量登录所有平台
  %(prog)s status                          # 检查所有平台状态
  %(prog)s logout-all                      # 登出所有平台
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # login 命令
    login_parser = subparsers.add_parser('login', help='登录指定平台')
    login_parser.add_argument('platform', choices=list(PLATFORMS.keys()), help='平台名称')
    login_parser.add_argument('-u', '--username', help='用户名/账号')
    login_parser.add_argument('-p', '--password', help='密码')
    login_parser.add_argument('--phone', help='手机号（七猫专用）')
    login_parser.add_argument('-s', '--sms-code', help='短信验证码（七猫专用）')
    login_parser.add_argument('-q', '--qrcode', action='store_true', help='扫码登录（番茄专用）')
    login_parser.add_argument('--headed', action='store_true', help='显示浏览器窗口')
    
    # login-all 命令
    subparsers.add_parser('login-all', help='从配置文件批量登录所有平台')
    
    # status 命令
    subparsers.add_parser('status', help='检查所有平台登录状态')
    
    # logout-all 命令
    subparsers.add_parser('logout-all', help='登出所有平台')
    
    args = parser.parse_args()
    
    if not args.command:
        # 交互式模式
        interactive_login()
        return
    
    if args.command == 'login':
        headless = not args.headed
        
        if args.platform == 'qidian':
            result = login_platform(
                args.platform, 
                username=args.username, 
                password=args.password,
                headless=headless
            )
        elif args.platform == 'fanqie':
            result = login_platform(
                args.platform,
                username=args.username,
                password=args.password,
                qrcode=args.qrcode,
                headless=headless
            )
        elif args.platform == 'qimao':
            result = login_platform(
                args.platform,
                phone=args.phone,
                password=args.password,
                sms_code=args.sms_code,
                headless=headless
            )
        
        if result.get('success'):
            print(f"\n✓ {PLATFORMS[args.platform]['name']} 登录成功！")
        else:
            error = result.get('error', '未知错误')
            print(f"\n✗ 登录失败: {error}")
            sys.exit(1)
    
    elif args.command == 'login-all':
        login_all_from_config()
    
    elif args.command == 'status':
        check_all_status()
    
    elif args.command == 'logout-all':
        logout_all()


if __name__ == '__main__':
    main()
