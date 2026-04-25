# API Key 配置指南

## 📍 配置位置

您有**三种方式**配置 API Key：

### 方式 1：.env 文件（最简单 ✅）

已在项目中创建 `.env` 文件，只需编辑它：

```bash
# 编辑 .env 文件，将 your_api_key_here 替换为您的真实 API Key
DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx
```

**优点**：简单、安全（.env 已被 .gitignore 忽略）

### 方式 2：环境变量（临 时）

启动服务前设置：

**Windows PowerShell:**
```powershell
$env:DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxx"
python server.py
```

**Windows CMD:**
```cmd
set DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx
python server.py
```

### 方式 3：系统环境变量（永久）

**Windows:**
```powershell
setx DASHSCOPE_API_KEY "sk-xxxxxxxxxxxxxxxxxxxxxxxx"
```

然后**重启终端**，再运行 `python server.py`

---

## 🔑 获取 API Key

1. 访问：https://dashscope.console.aliyun.com/
2. 登录/注册阿里云账号
3. 开通 DashScope 服务
4. 进入 API Key 管理
5. 创建/复制 API Key

---

## ⚙️ 安装依赖

```bash
pip install -r requirements.txt
```

这会安装：
- flask (Web 框架)
- flask-cors (跨域支持)
- dashscope (通义千问 SDK)
- python-dotenv (读取.env 文件)

---

## 🚀 启动服务

```bash
python server.py
```

看到以下信息表示成功：

```
🔮 易经金钱卦后端服务启动中...
📚 已加载 X 个卦象
🤖 DashScope 可用：True
🌐 服务地址：http://localhost:5000
```

---

## 🔍 验证配置

访问：http://localhost:5000/api/health

返回：
```json
{
  "status": "ok",
  "dashscope_available": true,
  "hexagrams_loaded": 3
}
```

如果 `dashscope_available` 为 `false`，请检查：
1. API Key 是否正确配置
2. 是否安装了 `dashscope` 包
3. 网络连接是否正常

---

## 💰 费用说明

- 新用户有**免费额度**
- 具体价格查看官网：https://help.aliyun.com/zh/dashscope/developer-reference/tongyi-qianwen-plus-api
- 建议在控制台设置**消费限额**防止超支

---

## 🔒 安全提示

1. **不要**将 `.env` 文件提交到 Git（已加入 .gitignore）
2. **不要**在公开场合分享您的 API Key
3. 定期**轮换** API Key
4. 设置**消费提醒**

---

## ❓ 常见问题

### Q: 没有 API Key 能用吗？
A: 可以！系统会自动使用本地 fallback 模式，但解释会比较简单。

### Q: 免费额度有多少？
A: 新用户通常有几百万 token 的免费额度，具体查看官网。

### Q: 超出额度怎么办？
A: 在控制台设置消费限额，或等待下个月重置。

### Q: API Key 失效了？
A: 在阿里云控制台重新生成，然后更新 .env 文件。
