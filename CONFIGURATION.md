# 配置和密钥说明

本文档说明除了 `项目` 目录之外，其他目录运行所需的配置和密钥。

## 📋 目录结构

- `cli/` - 命令行界面
- `tradingagents/` - 核心交易代理系统
- `assets/` - 资源文件（无需配置）

---

## 🔑 必需配置

### 1. LLM API 密钥（至少配置一个）

系统支持以下 LLM 提供商，**至少需要配置一个**：

#### DeepSeek（推荐，性价比高）
```bash
DEEPSEEK_API_KEY=sk-your-deepseek-api-key-here
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1  # 可选，默认值
```

**获取方式：**
1. 访问 https://platform.deepseek.com/
2. 注册/登录账号
3. 在 API Keys 页面创建密钥

#### OpenAI
```bash
OPENAI_API_KEY=sk-your-openai-api-key-here
OPENAI_BASE_URL=https://api.openai.com/v1  # 可选，默认值
```

**获取方式：**
1. 访问 https://platform.openai.com/
2. 注册/登录账号
3. 在 API Keys 页面创建密钥

#### Anthropic (Claude)
```bash
ANTHROPIC_API_KEY=sk-ant-your-anthropic-api-key-here
```

**获取方式：**
1. 访问 https://console.anthropic.com/
2. 注册/登录账号
3. 在 API Keys 页面创建密钥

---

## 📊 数据源配置（可选但推荐）

### A股数据源

#### Tushare（推荐，数据质量高）
```bash
TUSHARE_TOKEN=your-tushare-token-here
TUSHARE_ENABLED=true  # 可选，默认 false
```

**获取方式：**
1. 访问 https://tushare.pro/
2. 注册账号并实名认证
3. 在个人中心获取 Token

**注意：** 如果不配置 Tushare，系统会使用 AKShare（免费，无需配置）

#### AKShare（免费，无需配置）
- 无需 API 密钥
- 系统默认使用 AKShare 作为 A股数据源
- 数据质量略低于 Tushare，但完全免费

#### BaoStock（可选）
```bash
BAOSTOCK_ENABLED=true  # 可选，默认 false
```
- 无需 API 密钥
- 免费数据源，作为 Tushare 和 AKShare 的补充

### 美股数据源（可选）

#### FinnHub（推荐）
```bash
FINNHUB_API_KEY=your-finnhub-api-key-here
```

**获取方式：**
1. 访问 https://finnhub.io/
2. 注册免费账号
3. 在 Dashboard 获取 API Key

**注意：** 免费账号有 API 调用限制

---

## 🗄️ 数据库配置（可选，提升性能）

### MongoDB（可选）

用于存储配置、缓存数据、使用记录等。

```bash
# 启用 MongoDB
MONGODB_ENABLED=true

# 方式1：使用连接字符串（推荐）
MONGODB_CONNECTION_STRING=mongodb://username:password@localhost:27017/

# 方式2：使用分离参数
MONGODB_HOST=localhost
MONGODB_PORT=27017
MONGODB_USERNAME=admin
MONGODB_PASSWORD=your-password
MONGODB_DATABASE=tradingagents
MONGODB_AUTH_SOURCE=admin

# 超时配置（可选）
MONGO_CONNECT_TIMEOUT_MS=30000
MONGO_SOCKET_TIMEOUT_MS=60000
MONGO_SERVER_SELECTION_TIMEOUT_MS=5000
```

**安装 MongoDB：**
- Windows: https://www.mongodb.com/try/download/community
- 或使用 Docker: `docker run -d -p 27017:27017 mongo`

**注意：** 如果不配置 MongoDB，系统会使用文件系统存储配置

### Redis（可选）

用于缓存和会话管理。

```bash
# 启用 Redis
REDIS_ENABLED=true

# 方式1：使用连接字符串（推荐）
REDIS_CONNECTION_STRING=redis://:password@localhost:6379/0

# 方式2：使用分离参数
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=your-password  # 可选
REDIS_DB=0
```

**安装 Redis：**
- Windows: https://github.com/microsoftarchive/redis/releases
- 或使用 Docker: `docker run -d -p 6379:6379 redis`

**注意：** 如果不配置 Redis，系统会使用内存缓存

---

## ⚙️ 应用配置（可选）

### 日志配置
```bash
TRADINGAGENTS_LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR
TRADINGAGENTS_LOG_DIR=./logs  # 日志目录
```

### 数据缓存配置
```bash
ENABLE_DATA_CACHE=true  # 启用数据缓存
TUSHARE_CACHE_TTL_HOURS=24  # Tushare 缓存有效期（小时）
```

### 在线工具配置
```bash
ONLINE_TOOLS_ENABLED=false  # 是否启用在线工具
ONLINE_NEWS_ENABLED=true    # 是否启用在线新闻
REALTIME_DATA_ENABLED=false # 是否启用实时数据
```

### 默认数据源
```bash
DEFAULT_CHINA_DATA_SOURCE=akshare  # akshare, tushare, baostock
```

### 结果目录
```bash
TRADINGAGENTS_RESULTS_DIR=./results  # 分析结果保存目录
```

---

## 📝 配置步骤

### 1. 创建 `.env` 文件

在项目根目录（`C:\Users\Lenovo\Desktop\Stock Analysis\`）创建 `.env` 文件：

```bash
# Windows PowerShell
New-Item -Path .env -ItemType File
```

### 2. 编辑 `.env` 文件

使用文本编辑器打开 `.env` 文件，填入必要的配置：

```bash
# =============================================================================
# LLM API 配置（至少配置一个）
# =============================================================================

# DeepSeek（推荐）
DEEPSEEK_API_KEY=sk-your-deepseek-api-key-here

# OpenAI（可选）
# OPENAI_API_KEY=sk-your-openai-api-key-here

# Anthropic（可选）
# ANTHROPIC_API_KEY=sk-ant-your-anthropic-api-key-here

# =============================================================================
# 数据源配置（可选）
# =============================================================================

# Tushare（A股数据，推荐）
TUSHARE_TOKEN=your-tushare-token-here
TUSHARE_ENABLED=true

# FinnHub（美股数据，可选）
# FINNHUB_API_KEY=your-finnhub-api-key-here

# =============================================================================
# 数据库配置（可选，提升性能）
# =============================================================================

# MongoDB（可选）
# MONGODB_ENABLED=false
# MONGODB_HOST=localhost
# MONGODB_PORT=27017
# MONGODB_DATABASE=tradingagents

# Redis（可选）
# REDIS_ENABLED=false
# REDIS_HOST=localhost
# REDIS_PORT=6379

# =============================================================================
# 应用配置（可选）
# =============================================================================

# 日志级别
TRADINGAGENTS_LOG_LEVEL=INFO

# 数据缓存
ENABLE_DATA_CACHE=true
```

### 3. 验证配置

运行以下命令验证配置：

```bash
# 检查配置
python -m cli.main config

# 或运行测试
python -m cli.main test
```

---

## 🚀 最小配置示例

**仅运行 CLI 所需的最小配置：**

```bash
# .env 文件（最小配置）
DEEPSEEK_API_KEY=sk-your-deepseek-api-key-here
```

**说明：**
- 只需要配置一个 LLM API 密钥即可运行
- 数据源会使用免费的 AKShare（无需配置）
- 数据库配置是可选的，不配置也能正常运行

---

## 🔒 安全注意事项

1. **不要将 `.env` 文件提交到 Git**
   - `.env` 文件包含敏感信息
   - 确保 `.gitignore` 中包含 `.env`

2. **不要硬编码 API 密钥**
   - 始终使用环境变量
   - 不要在代码中直接写入密钥

3. **定期轮换 API 密钥**
   - 定期更换密钥
   - 如果怀疑泄露，立即更换

---

## 📚 相关文档

- `requirements.txt` - Python 依赖包列表
- `cli/main.py` - CLI 主程序
- `tradingagents/config/` - 配置管理模块

---

## ❓ 常见问题

### Q: 不配置数据库可以运行吗？
A: 可以。数据库是可选的，不配置也能正常运行，只是性能可能略低。

### Q: 必须配置 Tushare 吗？
A: 不是必须的。如果不配置 Tushare，系统会使用免费的 AKShare。

### Q: 可以同时配置多个 LLM 吗？
A: 可以。系统会根据配置选择可用的 LLM。

### Q: 如何查看当前配置？
A: 运行 `python -m cli.main config` 查看当前配置状态。
