# InterviewCheater API 调用指南

本文档描述了如何使用 `curl` 命令行工具与 InterviewCheater 后端服务进行交互。

## 🔍 基础信息
- **Base URL**: `http://localhost:8000/api/v1`
- **Content-Type**: `application/json` (除非特别说明)

---

## 🖼️ 1. 截图管理与分析 (REST API)

### 1.1 上传并保存截图
将本地图片文件上传到服务器。支持 PNG, JPG, BMP 等格式。

```bash
curl -X POST "http://localhost:8000/api/v1/screenshot/capture" \
  -F "file=@/path/to/your/leetcode_problem.png" \
  -F "user_id=dev_user" \
  -F "session_id=interview_001"
```

### 1.2 端到端分析题目并生成解答
直接发送一个已上传截图的 `id`，AI 将自动识别题目内容并给出代码实现和复杂度分析。

```bash
curl -X POST "http://localhost:8000/api/v1/screenshot/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "screenshot_id": "你的截图UUID",
    "code_language": "python"
  }'
```

### 1.3 获取截图详情
```bash
curl -X GET "http://localhost:8000/api/v1/screenshot/你的截图UUID"
```

### 1.4 删除截图
```bash
curl -X DELETE "http://localhost:8000/api/v1/screenshot/你的截图UUID"
```

---

## 🎙️ 2. 实时语音转录与面试答题 (WebSocket)

`curl` 本身对实时流式 WebSocket 的支持有限（通常用于简单握手测试）。对于实时 ASR 和 QA，建议使用提供的测试前端或专业的脚本工具。

### 2.1 测试 WebSocket 握手
可以用 `curl` 检查接口是否可达（正常应返回 101 Switching Protocols）。

```bash
curl --include \
     --no-buffer \
     --header "Connection: Upgrade" \
     --header "Upgrade: websocket" \
     --header "Host: localhost:8000" \
     --header "Origin: http://localhost:8000" \
     --header "Sec-WebSocket-Key: SGVsbG8sIHdvcmxkIQ==" \
     --header "Sec-WebSocket-Version: 13" \
     "http://localhost:8000/api/v1/audio/stream"
```

> **注意**: 实时音频推流需要持续发送 16kHz PCM 二进制数据，建议参考项目根目录下的 `test_qa_frontend.html` 网页源代码中的 JS 实现逻辑。

---

## 💓 3. 系统健康检查

```bash
curl -X GET "http://localhost:8000/health"
```

**成功响应示例:**
```json
{
  "status": "healthy",
  "service": "InterviewCheater",
  "environment": "development"
}
```

---

## 🛠️ 常见问题
1. **413 Request Entity Too Large**: 图片超过了 10MB。
2. **401 Unauthorized**: 检查 `.env` 文件中的 `API_KEY` 或 `DASHSCOPE_API_KEY` 是否配置正确。
3. **Connection Refused**: 确认 Docker 容器是否通过 `docker-compose up` 正常启动并在 8000 端口监听。