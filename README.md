# AI 财报总结器

基于项目开发包搭起来的首版 MVP，当前已经包含：

- FastAPI 后端
- SQLite 数据存储
- SEC watchlist / filing 抓取接口
- 财报类型可选抓取
- 双层 Web UI
- 财报摘要报告生成占位流程

## 目录

```text
backend/   FastAPI API、数据库模型、SEC client、测试
frontend/  Next.js 前端页面实验目录
work/      参考开发包
```

## 当前页面结构

- `/`：面向用户的产品首页，突出价值、快速开始、推荐公司和使用路径
- `/workspace`：数据工作台，承载 watchlist、filing 抓取、报告和指标
- `/docs`：FastAPI Swagger 接口文档

## 推荐公司与市场支持

- 当前可直接支持：美股公司、以及向 SEC 披露财报的中概公司
- 当前已做推荐目录：美股热门、中国公司推荐、中国内地 / 港股热门
- 当前未直接支持：A 股、港股原生披露抓取

这样做是为了先把用户体验和推荐路径搭起来，再逐步扩展数据源：

- 首页先帮助用户“知道该看谁”
- 工作台先服务当前可直接抓取的数据源
- 后续新增港股 / A 股时，不需要重做整个信息结构

## 当前开发路线

1. 先把首页做成更像正式产品的用户入口，而不是功能说明页。
2. 再把工作台做成稳定的核心使用路径：选公司、抓财报、看摘要。
3. 然后继续增强免费能力：指标提取、趋势对比、规则化总结。
4. 最后再逐步接入更多市场数据源和更深的 AI 分析能力。

这样拆分是为了后续更容易部署成公开网站：

- 首页保持简洁，适合新用户第一次访问
- 工作台承载高密度操作，后续可继续拆成更多内部页面
- 未来接登录、用户系统、套餐权限时更自然

## 启动后端

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```

后端默认地址：`http://127.0.0.1:8000`

## 启动前端

```powershell
cd frontend
npm install
copy .env.local.example .env.local
npm run dev
```

前端默认地址：`http://127.0.0.1:3000`

## 当前已支持的接口

- `GET /health`
- `GET /companies`
- `POST /companies/watchlist`
- `GET /filings`
- `POST /filings/fetch?ticker=NVDA&form_types=10-Q&form_types=10-K`
- `POST /filings/{filing_id}/analyze`
- `GET /reports`
- `GET /reports/{report_id}`

## 下一步建议

1. 接入 companyfacts，提取 Revenue / Net Income / EPS 等指标。
2. 补真正的 OpenAI 报告生成逻辑，保留 citations。
3. 增加 filings 详情页和图表卡片。
4. 加 APScheduler 自动轮询 watchlist。
