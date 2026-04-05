# 快速参考 - PostgreSQL 数据库使用

## 一句话总结
✅ **PostgreSQL 已完全配置和运行，所有表已创建，应用可以直接使用**

## 3个命令启动项目

```bash
cd backend && bash setup_postgres.sh  # 1. 启动PostgreSQL容器
python init_db.py                     # 2. 初始化数据库表
python run.py                         # 3. 启动应用
```

## 数据库连接信息

```
连接字符串: postgresql://interviewcheater:interviewcheater@localhost:5432/interviewcheater
主机: localhost
端口: 5432
用户: interviewcheater
密码: interviewcheater
数据库: interviewcheater
```

## 核心数据模型

### Screenshots 表
```python
id: UUID              # 主键
user_id: str         # 用户ID
session_id: str      # 会话ID
image_path: str      # 图片路径
image_size: int      # 文件大小(字节)
image_base64: str    # Base64编码的图片
captured_at: datetime
created_at: datetime
```

### Solutions 表
```python
id: UUID             # 主键
screenshot_id: UUID  # 外键关联到screenshots
approach: str        # 解题思路
explanation: str     # 详细说明
code_solution: str   # 代码实现
code_language: str   # 编程语言(default: python)
time_complexity: str # 时间复杂度
space_complexity: str # 空间复杂度
raw_response: json   # 原始LLM响应
created_at: datetime
```

## 常用命令

### 启动/停止数据库
```bash
docker start interviewcheater-db      # 启动
docker stop interviewcheater-db       # 停止
docker ps | grep interviewcheater-db  # 检查状态
```

### 查看数据库内容
```bash
# 连接数据库
psql -h localhost -p 5432 -U interviewcheater -d interviewcheater

# SQL命令(在psql内执行)
\dt                        # 列出所有表
SELECT * FROM screenshots;  # 查看所有截图
SELECT * FROM solutions;    # 查看所有解答
```

### 数据库备份和恢复
```bash
# 备份
pg_dump -h localhost -U interviewcheater -d interviewcheater > backup.sql

# 恢复
psql -h localhost -U interviewcheater -d interviewcheater < backup.sql
```

## 配置文件位置

| 文件 | 用途 |
|------|------|
| `.env` | 当前配置(已使用PostgreSQL) |
| `backend/.env.example` | 配置示例参考 |
| `app/core/database.py` | 数据库引擎配置 |
| `app/models/problem.py` | 数据模型定义 |

## 故障排除

### 数据库连接失败
```bash
# 检查PostgreSQL是否运行
docker ps | grep postgres

# 检查端口是否开放
lsof -i :5432 || netstat -tuln | grep 5432
```

### 重新初始化数据库
```bash
# 删除所有表
python -c "from app.core.database import Base, engine; Base.metadata.drop_all(bind=engine)"

# 重新创建
python init_db.py
```

## API 端点

```
POST   /api/v1/screenshot/capture       上传截图
GET    /api/v1/screenshot/{id}          获取截图
DELETE /api/v1/screenshot/{id}          删除截图
POST   /api/v1/screenshot/analyze       分析并生成解答
```

## 相关文档

- **DATABASE.md** - 完整的数据库文档
- **DB_SETUP_SUMMARY.md** - 实施总结
- **backend/README.md** - 应用启动说明

---

**记住**: PostgreSQL 容器需要持续运行才能使用数据库！
使用 `bash setup_postgres.sh` 启动后，它会在后台运行。
