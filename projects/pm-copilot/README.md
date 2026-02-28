# PM Copilot

产品经理的AI搭档，像资深PM一样和你讨论需求，自动整理成结构化需求和专业PRD。

## 🎯 项目简介

PM Copilot是一个为产品经理设计的AI辅助工具，通过智能对话帮助PM：
- 像资深PM一样讨论需求
- 实时结构化沉淀需求方案
- 基于知识库给出有业务依据的建议
- 一键生成专业PRD文档

## 📁 项目结构

```
pm-copilot/
├── backend/           # 后端服务
│   ├── api/          # FastAPI接口
│   ├── agents/       # AI Agent实现
│   ├── services/     # 业务服务层
│   ├── models/       # SQLAlchemy数据模型
│   └── core/         # 核心配置和工具
├── frontend/         # 前端应用
│   ├── src/
│   │   ├── pages/    # 页面组件
│   │   ├── components/ # 通用组件
│   │   ├── services/ # API服务
│   │   └── hooks/    # 自定义Hooks
│   └── public/
├── infrastructure/   # 基础设施
│   ├── docker/       # Docker配置
│   └── deploy/       # 部署配置
└── docs/            # 项目文档
```

## 🛠️ 技术栈

### 后端
- **框架**: Python FastAPI
- **数据库**: PostgreSQL + pgvector (向量检索)
- **ORM**: SQLAlchemy + Alembic (迁移)
- **AI框架**: LangChain
- **LLM**: OpenAI API (GPT-4o) + 本地可选
- **文档解析**: LangChain Document Loaders
- **缓存**: Redis
- **文件存储**: MinIO/S3

### 前端
- **框架**: React 18 + TypeScript
- **状态管理**: Zustand
- **UI库**: Ant Design
- **路由**: React Router
- **HTTP客户端**: Axios
- **Markdown编辑器**: CodeMirror 6

### 开发工具
- **容器化**: Docker + Docker Compose
- **代码质量**: pre-commit, black, flake8
- **API文档**: Swagger/OpenAPI
- **监控**: Prometheus + Grafana

## 🚀 快速开始

### 环境要求
- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- PostgreSQL 15+

### 开发环境启动
```bash
# 1. 克隆项目
git clone https://github.com/liusucheng1999-lab/pm-copilot.git
cd pm-copilot

# 2. 启动开发环境
docker-compose -f docker-compose.dev.yml up

# 3. 访问应用
# 前端: http://localhost:3000
# 后端API: http://localhost:8000
# API文档: http://localhost:8000/docs
```

## 📋 开发计划

### Phase 1: 基础架构 (Week 1-2)
- [ ] 项目初始化和技术栈搭建
- [ ] 数据库设计和迁移
- [ ] 用户认证和权限系统
- [ ] 基础API框架

### Phase 2: 核心功能 (Week 3-6)
- [ ] 知识库管理（文档上传、解析、RAG）
- [ ] 需求讨论Agent基础实现
- [ ] 项目管理和需求卡片
- [ ] 基础前端界面

### Phase 3: AI Agent增强 (Week 7-10)
- [ ] 完整的对话Agent（意图识别、上下文构建）
- [ ] 实时结构化提取
- [ ] PRD模板管理和生成
- [ ] 前端交互优化

### Phase 4: 优化部署 (Week 11-12)
- [ ] 性能优化和缓存
- [ ] 监控和日志
- [ ] 生产环境部署
- [ ] 文档完善

## 📚 相关文档

- [产品需求文档](docs/PM_Copilot_MVP_v4.0_产品需求文档.md)
- [API接口文档](docs/API文档.md) (待生成)
- [部署指南](docs/部署指南.md) (待生成)

## 🤝 贡献指南

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 👥 联系

- 项目维护者: [liusucheng1999-lab](https://github.com/liusucheng1999-lab)
- 问题反馈: [Issues](https://github.com/liusucheng1999-lab/pm-copilot/issues)