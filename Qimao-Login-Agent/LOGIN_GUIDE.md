# 七猫小说登录指南

## 有头浏览器登录方案

由于当前服务器环境限制，提供以下几种登录方案：

### 方案一：本地浏览器登录（推荐）

在本地电脑上使用浏览器登录，然后导出cookies。

#### 步骤：

1. **在本地电脑上打开浏览器**，访问：
   ```
   https://www.qimao.com/
   ```

2. **点击登录按钮**，选择密码登录

3. **输入账号信息**：
   - 手机号: `15867209881`
   - 密码: `lj164599`

4. **完成登录**，进入个人中心

5. **导出cookies**：
   - 安装浏览器扩展 "EditThisCookie"
   - 导出cookies为JSON格式

6. **上传cookies文件**：
   将导出的cookies文件上传到服务器：
   ```
   /app/working/workspaces/default/active_skills/Qimao-Login-Agent/.qimao_cookies.pkl
   ```

### 方案二：使用Stealth Browser Skill

使用已安装的 Stealth Browser skill 进行自动化登录。

#### 步骤：

1. **检查 Stealth Browser skill**：
   ```bash
   copaw skills list | grep -i stealth
   ```

2. **使用 Stealth Browser 登录**：
   ```python
   from stealth_browser import StealthBrowser
   
   browser = StealthBrowser()
   browser.open("https://www.qimao.com/")
   # 手动完成登录
   cookies = browser.get_cookies()
   browser.save_cookies("/app/working/workspaces/default/active_skills/Qimao-Login-Agent/.qimao_cookies.pkl")
   ```

### 方案三：使用 PageAgent Browser Enhancement

使用已安装的 PageAgent skill 进行浏览器操作。

#### 步骤：

1. **检查 PageAgent skill**：
   ```bash
   copaw skills list | grep -i pageagent
   ```

2. **使用 PageAgent 登录**：
   ```python
   from page_agent import PageAgent
   
   agent = PageAgent()
   agent.open("https://www.qimao.com/")
   # 手动完成登录
   agent.save_cookies("/app/working/workspaces/default/active_skills/Qimao-Login-Agent/.qimao_cookies.pkl")
   ```

## 验证登录

登录完成后，运行以下命令验证：

```bash
cd "/app/working/workspaces/default/active_skills/Qimao-Login-Agent"
python login_browser.py --status
```

## 使用已保存的Cookies

登录成功后，可以使用cookies进行后续操作：

```python
import pickle

# 加载cookies
with open(".qimao_cookies.pkl", "rb") as f:
    cookies = pickle.load(f)

# 使用cookies进行请求
import requests
session = requests.Session()
for cookie in cookies:
    session.cookies.set(cookie['name'], cookie['value'])

# 访问需要登录的页面
response = session.get("https://www.qimao.com/user/")
```

## 注意事项

1. **安全性**：cookies包含敏感信息，请勿分享给他人
2. **有效期**：cookies通常有几天的有效期，过期后需要重新登录
3. **多设备**：同一账号在多个设备登录可能会导致cookies失效
4. **备份**：建议备份cookies文件，避免重复登录

## 文件说明

| 文件 | 说明 |
|------|------|
| `.qimao_cookies.pkl` | 登录cookies（二进制格式） |
| `.qimao_config.json` | 登录配置信息 |
| `login.py` | 原始登录脚本（需要完整Playwright） |
| `login_browser.py` | 浏览器登录助手 |
| `login_headed.py` | 有头浏览器登录 |
| `login_simple.py` | 简化版登录（requests） |
| `login_manual.py` | 手动登录指南 |

## 问题排查

### 问题1：无法解析域名
**解决**：检查网络连接，或尝试使用IP访问

### 问题2：cookies失效
**解决**：重新登录，获取新的cookies

### 问题3：登录被拦截
**解决**：使用Stealth Browser skill，或手动在浏览器中完成登录

## 联系支持

如有问题，请查看日志文件：
```
logs/login.log
```
