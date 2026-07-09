# free-api-relay · 免费大模型 API 中转

> 国内直连 · 无需代理 · 多 Key 自动轮转 · 永不掉线

[![Stars](https://img.shields.io/github/stars/fast1188/free-api-relay)](https://github.com/fast1188/free-api-relay)
[![Status](https://img.shields.io/badge/status-online-brightgreen)](https://api.skillai.top/health)
[![Models](https://img.shields.io/badge/models-10+-blue)]()

---

## 为什么选择我们

| 对比 | 官方直连 | 其他中转站 | **free-api-relay** |
|---|---|---|---|
| 国内访问 | ❌ 需要代理 | ✅ | ✅ |
| 多 Key 轮转 | ❌ 单 Key 用完就停 | ❌ 大部分不支持 | ✅ **3 Key 自动切换** |
| 新用户福利 | ❌ | ⚠️ 每天 5-30 次 | ✅ **注册即送 ¥10** |
| 自建 API Key | — | ❌ | ✅ **自己创建管理** |
| 协议兼容 | OpenAI | OpenAI | OpenAI + Anthropic |
| 开源 | — | 部分 | ✅ **完全开源** |

---

## 快速开始

### 1. 注册账号 (送 ¥10)

打开 [api.skillai.top](https://api.skillai.top) 注册, 新用户自动送 **¥10 余额**。

### 2. 创建 API Key

登录后在控制台 → API Keys → 新建 Key, 复制你的 Key。

### 2. 配置客户端

**ChatBox / NextChat / Lobe Chat：**

```
API 地址: https://api.skillai.top/v1
API Key:  sk-你的key
```

**Claude Code / Cursor：**

```bash
export ANTHROPIC_BASE_URL=https://api.skillai.top
export ANTHROPIC_API_KEY=sk-你的key
```

**Python：**

```python
import openai
client = openai.OpenAI(
    base_url="https://api.skillai.top/v1",
    api_key="sk-你的key"
)
```

---

## 支持的模型

| 模型 | 价格 (¥/百万token) | 说明 |
|---|---|---|
| deepseek-chat (V3) | ¥1.2 | DeepSeek 最新对话模型 |
| deepseek-v4-flash | ¥0.8 | DeepSeek V4 快速版 |
| deepseek-v4-pro | ¥8.4 | DeepSeek V4 专业版 |
| deepseek-reasoner (R1) | ¥1.2 | DeepSeek 推理模型 |
| gpt-4o-mini | ¥1.5 | OpenAI 轻量模型 |
| claude-haiku-4.5 | ¥0.8 | Anthropic 入门模型 |

> 💡 新用户注册送 **¥10** → 可调用 deepseek-chat 约 **800 万 token** → 够用一个月

---

## 核心优势

### 多 Key 自动轮转

后台维护 3 个 DeepSeek Key 实时轮转，一个耗尽自动切下一个，你的请求永远不会因为"余额不足"中断。

### 国内动态加速

服务器部署在香港+杭州双节点，智能路由选择最优线路。

### 隐私保护

不记录对话内容、不存储 API Key、不收集用户数据。仅保留 24 小时请求次数用于限流统计。

---

## 自己部署

如果你也想自建中转站，看这里：

```bash
git clone https://github.com/fast1188/free-ai-router.git
cd free-ai-router
cp .env.example .env
npm install && npm start
```

一行命令启动你自己的 AI 路由器，支持 GitHub Models / Gemini / Groq / OpenRouter 四路并发。

---

## 生态项目

- [free-ai-router](https://github.com/fast1188/free-ai-router) — 多 AI 自动 Fallback 路由器
- [ai-agent-skills](https://github.com/fast1188/ai-agent-skills) — 11 个跨 IDE 通用 AI 技能
- [cc-switch](https://github.com/fast1188/cc-switch) — Windows AI 客户端一键切换工具
- [console](https://github.com/fast1188/console) — 全部项目统一入口

---

## 常见问题

**Q: ¥10 能用多久？**
A: 以 deepseek-chat 为例, ¥10 ≈ 800 万 token, 个人轻度使用够一个月。

**Q: 余额用完怎么办？**
A: 在线充值, 最低 ¥10 起。余额永久有效。

**Q: 可以创建多个 API Key 吗？**
A: 可以, 每个账号最多 5 个 Key。可以给不同项目用不同的 Key。

**Q: 怎么确认服务是否正常？**
A: 访问 [api.skillai.top/health](https://api.skillai.top/health) 查看实时状态。

---

> MIT License · [fast1188](https://github.com/fast1188)
