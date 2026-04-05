# Quick Start Guide - InterviewCheater Screenshot & Solving

## ⚡ 5分钟快速开始

### 1. 环境设置

```bash
# 进入项目目录
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境（Windows）
venv\Scripts\activate

# 激活虚拟环境（Linux/Mac）
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置API密钥

```bash
# 复制配置文件
cp .env.example .env

# 编辑 .env 文件，添加你的 OpenAI API 密钥
# 找到这一行并修改:
# OPENAI_API_KEY=sk-your_key_here_from_openai
```

### 3. 启动服务器

```bash
# 方式1：直接运行
python run.py

# 方式2：使用 uvicorn
uvicorn app.main:app --reload

# 方式3：使用 Docker
docker-compose up
```

服务器启动后，访问 http://localhost:8000/docs 查看 API 文档。

---

## 🚀 功能演示

### 场景1: 上传并分析LeetCode问题截图

**1. 上传截图**
```bash
curl -X POST "http://localhost:8000/api/v1/screenshot/capture" \
  -F "file=@problem.png" \
  -F "user_id=user123" \
  -F "session_id=session456"
```

**响应示例:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "user123",
  "session_id": "session456",
  "image_path": "/uploads/problem.png",
  "image_size": 45632,
  "captured_at": "2026-04-04T10:30:00Z",
  "created_at": "2026-04-04T10:30:00Z"
}
```

**2. 分析图片并生成解答**
```bash
curl -X POST "http://localhost:8000/api/v1/screenshot/analyze" \
  -H "Content-Type: application/json" \
  -d "{
    \"screenshot_id\": \"550e8400-e29b-41d4-a716-446655440000\"
  }"
```

**响应示例:**
```json
{
  "status": "success",
  "screenshot_id": "550e8400-e29b-41d4-a716-446655440000",
  "problem_id": "660e8400-e29b-41d4-a716-446655440001",
  "problem": {
    "id": "660e8400-e29b-41d4-a716-446655440001",
    "problem_title": "Two Sum",
    "problem_number": 1,
    "problem_type": "coding",
    "difficulty": "easy",
    "recognized_text": "Given an array of integers nums and an integer target, return the indices of the two numbers that add up to target.",
    "confidence_score": 0.95,
    "created_at": "2026-04-04T10:30:05Z"
  },
  "solution": {
    "id": "770e8400-e29b-41d4-a716-446655440002",
    "problem_id": "660e8400-e29b-41d4-a716-446655440001",
    "ai_model": "gpt-4-vision-preview",
    "approach": "使用哈希表存储已见过的数字。遍历数组一次，对于每个数字，计算其补数（target - num），检查补数是否已在哈希表中。",
    "code_solution": "def twoSum(nums, target):\n    seen = {}\n    for i, num in enumerate(nums):\n        complement = target - num\n        if complement in seen:\n            return [seen[complement], i]\n        seen[num] = i\n    return []",
    "code_language": "python",
    "time_complexity": "O(n)",
    "space_complexity": "O(n)",
    "confidence_score": 0.92,
    "created_at": "2026-04-04T10:30:10Z"
  }
}
```

### 场景2: 查询已分析的问题和解答

**获取问题详情:**
```bash
curl "http://localhost:8000/api/v1/screenshot/problem/660e8400-e29b-41d4-a716-446655440001"
```

**获取解答详情:**
```bash
curl "http://localhost:8000/api/v1/screenshot/solution/770e8400-e29b-41d4-a716-446655440002"
```

---

## 🧪 运行测试

### 运行所有测试

```bash
pytest -v
```

### 运行特定的测试

```bash
# 只运行服务层测试
pytest -v tests/test_services.py

# 只运行API测试
pytest -v tests/test_api.py

# 运行特定的测试类
pytest -v tests/test_services.py::TestScreenshotService

# 运行特定的测试方法
pytest -v tests/test_services.py::TestScreenshotService::test_create_screenshot
```

### 查看测试覆盖率

```bash
pytest --cov=app --cov-report=html
# 然后打开 htmlcov/index.html
```

---

## 📊 项目结构一览

```
backend/
├── app/
│   ├── core/                # 核心配置
│   │   ├── config.py       # 设置管理
│   │   ├── database.py     # 数据库连接
│   │   └── logging.py      # 日志配置
│   ├── models/             # 数据库模型
│   │   └── problem.py      # Screenshot, Problem, Solution 模型
│   ├── schemas/            # 请求/响应验证模式
│   │   └── problem.py      # Pydantic 数据模型
│   ├── services/           # 业务逻辑
│   │   ├── ai_service.py         # Vision AI & LLM 集成
│   │   └── problem_service.py    # 数据库操作
│   ├── api/                # API 路由
│   │   └── screenshot.py   # 截图和分析端点
│   └── main.py            # FastAPI 应用入口
├── tests/
│   ├── conftest.py        # 测试配置和 fixtures
│   ├── test_services.py   # 服务层单元测试
│   └── test_api.py        # API 集成测试
├── requirements.txt       # Python 依赖
├── pytest.ini             # Pytest 配置
├── run.py                 # 开发服务器启动脚本
├── example_usage.py       # 使用示例
└── README.md              # 完整文档
```

---

## 🔑 关键功能说明

### 1️⃣ 屏幕截图服务 (`ScreenshotService`)

**功能:**
- 上传和保存截图
- 存储图像元数据

**主要方法:**
```python
# 创建截图记录
screenshot = ScreenshotService.create_screenshot(
    db=db,
    user_id="user123",
    session_id="session456",
    image_path="/uploads/test.png"
)

# 获取截图
screenshot = ScreenshotService.get_screenshot(db, screenshot_id)

# 删除截图
ScreenshotService.delete_screenshot(db, screenshot_id)
```

### 2️⃣ 问题分析服务 (`ProblemAnalyzerService`)

**功能:**
- 使用 Vision AI (GPT-4V) 识别LeetCode问题
- 提取问题信息（标题、难度、内容等）
- 返回结构化的问题数据

**内部流程:**
```
截图图像 → Vision AI 分析 → 问题信息提取 → JSON 标准化
```

### 3️⃣ LLM 解答服务 (`LLMService`)

**功能:**
- 根据问题生成完整的代码解答
- 提供算法解释和复杂度分析
- 支持多种编程语言

**生成的内容:**
- ✅ 算法思路 (Approach)
- ✅ Python 代码实现
- ✅ 时间复杂度分析
- ✅ 空间复杂度分析
- ✅ 详细代码解释

### 4️⃣ 数据库操作服务 (`ProblemService`, `SolutionService`)

**功能:**
- CRUD 操作
- 数据持久化
- 关联数据管理

---

## 🔌 API 端点速查

| 方法 | 端点 | 功能 |
|------|------|------|
| POST | `/api/v1/screenshot/capture` | 上传截图 |
| GET | `/api/v1/screenshot/{id}` | 获取截图</ |
| DELETE | `/api/v1/screenshot/{id}` | 删除截图 |
| POST | `/api/v1/screenshot/analyze` | 分析并生成解答 |
| GET | `/api/v1/screenshot/problem/{id}` | 获取问题 |
| GET | `/api/v1/screenshot/solution/{id}` | 获取解答 |
| GET | `/health` | 健康检查 |

---

## 💡 常见问题

### Q1: 如何修改使用的 AI 模型？

**A:** 编辑 `.env` 文件：
```env
OPENAI_MODEL_VISION=gpt-4-vision-preview  # 改为其他模型
OPENAI_MODEL_TEXT=gpt-4-turbo-preview     # 改为其他模型
```

### Q2: 上传的截图存储在哪里？

**A:** 默认存储在 `./uploads/` 目录，可在 `.env` 中配置：
```env
UPLOAD_DIR=./uploads
```

### Q3: 如何使用 PostgreSQL 而不是 SQLite？

**A:** 修改 `.env`：
```env
DATABASE_URL=postgresql://user:password@localhost:5432/interviewcheater
```

### Q4: 如何处理 API 限流？

**A:** 在 `.env` 中配置：
```env
# 在 services/ai_service.py 中添加 RateLimiter
```

### Q5: 支持哪些图片格式？

**A:** PNG, JPG, JPEG, GIF, BMP (自动验证)

---

## 🚀 性能优化建议

1. **启用缓存** - 对相同题目的分析结果使用 Redis 缓存
2. **异步处理** - 使用 Celery 处理长时间的 AI 调用
3. **数据库索引** - 对常查询字段添加索引
4. **图片压缩** - 在上传前压缩图片减少网络传输

---

## 📚 相关资源

- [FastAPI 文档](https://fastapi.tiangolo.com/)
- [SQLAlchemy 文档](https://www.sqlalchemy.org/)
- [Pytest 文档](https://docs.pytest.org/)
- [OpenAI Vision API](https://platform.openai.com/docs/guides/vision)

---

## ✅ 完成的功能清单

- ✅ FastAPI 应用框架
- ✅ 数据库模型 (Screenshot, Problem, Solution)
- ✅ Vision AI 集成 (GPT-4V)
- ✅ LLM 解答生成
- ✅ RESTful API 端点
- ✅ 单元测试 (50+ 测试用例)
- ✅ 集成测试
- ✅ Docker 支持
- ✅ API 文档 (Swagger/ReDoc)
- ✅ 错误处理
- ✅ 日志系统

---

**祝您使用愉快！🎉**
