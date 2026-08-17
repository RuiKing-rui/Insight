# Insight 项目消化与求职准备指南

> 目标：不追求先学完所有理论，而是通过“跑通、读懂、讲清、修复、改造、复盘”六个动作，把 Insight 逐步变成自己真正掌握、能够写进简历并经得住面试追问的项目。

## 1. 使用这份指南的方法

学习时遵守以下原则：

1. 先运行项目，再阅读代码；先理解主链路，再研究局部实现。
2. 遇到不懂的知识点，只补足解决当前问题所需的部分。
3. 每学完一个模块，都必须留下可验证的产物，例如流程图、笔记、测试、代码提交或性能数据。
4. 不以“看懂了”为完成标准，而以“能脱离代码讲清楚、能修改、能排错”为完成标准。
5. 不把原项目原封不动包装成自己的项目。必须记录原始问题、自己的方案、修改过程和验证结果。

建议为本指南中的复选框持续打卡，并建立一个单独的 `notes/` 目录保存学习产物。

---

## 2. 项目定位

Insight 是一个基于 LangGraph 编排的自动化深度调研与报告生成系统，包含以下能力：

- 使用意图路由区分新研究任务和报告修改请求。
- 使用 Planner 将问题拆成多个检索子任务。
- 使用本地 RAG 和 Tavily 网络搜索收集资料。
- 使用 Writer 根据检索资料生成 Markdown 报告。
- 使用 Reviewer 检查报告，并在失败时触发有限次数的重新规划。
- 使用 Refiner 根据用户指令修改已有报告。
- 使用 SQLite Checkpoint 和 `thread_id` 保存会话状态。
- 使用 FastAPI 和 SSE 向 Vue 前端发送节点执行事件。

更准确的项目表述是：

> 基于 LangGraph 的多角色 Agentic Workflow，而不是多个完全独立、自主运行的 Agent。

主流程如下：

```text
用户请求
   ↓
Intent Router
   ├── 新研究任务 → Planner → Researcher → Writer → Reviewer
   │                                            │       ├── PASS → END
   │                                            │       └── FAIL → Planner
   │                                            │
   │                                            └── 文档不相关且为 Document Only → END
   │
   └── 修改已有报告 → Refiner → END
```

---

## 3. 最终能力目标

完成本指南后，应达到以下标准。

### 3.1 能运行

- [ ] 能独立配置环境并启动前后端。
- [ ] 能走通网络搜索、本地文档检索和报告修改三条路径。
- [ ] 能使用 Swagger 或其他工具直接调试后端接口。
- [ ] 能定位启动失败、模型调用失败、检索失败和 SSE 中断等问题。

### 3.2 能讲清

- [ ] 能在 3 分钟内介绍项目背景、架构、技术选型和自己的工作。
- [ ] 能不看代码画出 LangGraph 拓扑。
- [ ] 能说清每个节点读取和更新了哪些 State 字段。
- [ ] 能解释条件边、循环、Checkpoint、RAG、Rerank 和 SSE。
- [ ] 能主动说明项目当前的边界与不足。

### 3.3 能修改

- [ ] 能新增一个 LangGraph 节点并正确接入工作流。
- [ ] 能修改 State 并处理新旧会话的兼容问题。
- [ ] 能调整检索策略和 Prompt，并验证修改效果。
- [ ] 能修改 FastAPI 接口及前端事件处理逻辑。
- [ ] 能为关键节点编写不依赖真实模型的测试。

### 3.4 能应对面试

- [ ] 能说明为什么使用 LangGraph，而不只是普通函数或 LangChain 顺序链。
- [ ] 能讲出至少三个亲自发现并修复的工程问题。
- [ ] 能用数据说明一次改造前后的变化。
- [ ] 能回答并发、安全、成本、稳定性和效果评估方面的追问。

---

## 4. 第一阶段：跑通项目并建立全局认识

建议用时：1～2 天。

### 4.1 环境与启动

- [ ] 阅读根目录 `README.md`，记录所有环境变量和外部服务。
- [ ] 检查 Python、Node.js 和依赖版本。
- [ ] 安装后端依赖并启动 FastAPI。
- [ ] 安装前端依赖并启动 Vite。
- [ ] 访问 FastAPI Swagger 页面并调用健康检查接口。
- [ ] 核对 README 中的启动命令和实际入口文件是否一致。
- [ ] 核对 README 技术栈描述和实际模型配置是否一致。

核心入口：

- `backend/main.py`
- `backend/app/api/routes.py`
- `frontend/src/main.js`
- `frontend/src/App.vue`

### 4.2 手工走通核心场景

每个场景都记录输入、执行节点、最终输出和异常日志。

#### 场景 A：纯网络调研

- [ ] 不上传文档，使用 Hybrid 模式提出一个调研问题。
- [ ] 观察 Planner 生成的子问题。
- [ ] 观察 Researcher 调用 Tavily 的次数。
- [ ] 观察 Reviewer 是否通过以及是否触发循环。

#### 场景 B：本地文档问答

- [ ] 上传一份内容明确的 PDF。
- [ ] 使用 Document Only 模式提出文档内问题。
- [ ] 确认 PDF 被切片、向量化、召回和重排。
- [ ] 检查报告内容是否能追溯到原文。

#### 场景 C：文档不相关

- [ ] 上传一份与问题完全无关的 PDF。
- [ ] 分别测试 Document Only 和 Hybrid 模式。
- [ ] 观察 `should_stop` 如何影响条件路由。
- [ ] 检查前端能否给用户明确反馈。

#### 场景 D：多轮修改

- [ ] 生成一份报告。
- [ ] 使用相同 `thread_id` 输入“把第二部分写得更通俗”。
- [ ] 观察 Router 是否进入 Refiner。
- [ ] 更换 `thread_id` 后重复修改指令，观察结果差异。

### 4.3 阶段产物

- [ ] 一张系统架构图。
- [ ] 一张 LangGraph 节点和边的流程图。
- [ ] 一份启动问题清单。
- [ ] 一份四个核心场景的运行记录。

### 4.4 验收标准

不看代码回答：

1. 一次 `/api/chat` 请求经过了哪些组件？
2. 什么情况下进入 Refiner？
3. 什么情况下 Researcher 会提前结束？
4. Reviewer 失败后为什么会重新进入 Planner？
5. `thread_id` 改变后会发生什么？

---

## 5. 第二阶段：沿一次请求阅读主链路

建议用时：3～5 天。

不要按照目录顺序阅读，按照真实请求的执行顺序阅读：

```text
POST /api/chat
→ event_generator
→ AsyncSqliteSaver
→ create_graph
→ route_query
→ plan_node
→ research_node
→ write_node
→ review_node
→ SSE
→ Vue 消费事件
```

阅读每个函数时填写下面的模板：

```text
函数名称：
职责：
输入：
输出：
读取的 State 字段：
更新的 State 字段：
外部依赖：
可能出现的异常：
异常后的系统行为：
我认为可以改进的地方：
```

### 5.1 AgentState

文件：`backend/app/graph/state.py`

- [ ] 理解 `TypedDict` 的作用和局限。
- [ ] 列出每个字段的生产者和消费者。
- [ ] 观察节点只返回部分字段时 LangGraph 如何合并状态。
- [ ] 分析哪些字段属于当前任务，哪些字段应跨轮保留。
- [ ] 分析开启新话题时旧 `critique`、`final_report` 等字段是否可能残留。

需要补的知识：Python 类型标注、字典、状态合并。

### 5.2 Graph 拓扑

文件：`backend/app/graph/graph.py`

- [ ] 理解 `StateGraph`、节点、普通边和条件边。
- [ ] 理解条件入口为什么能够进入 Planner 或 Refiner。
- [ ] 理解 `route_after_research` 的提前终止逻辑。
- [ ] 理解 `should_continue` 的循环终止条件。
- [ ] 手工推演 PASS、FAIL、Document Only 三条路径。

需要补的知识：有限状态机、循环终止条件、LangGraph Conditional Edge。

### 5.3 Router 与 Refiner

文件：

- `backend/app/graph/nodes/router.py`
- `backend/app/graph/nodes/refiner.py`

- [ ] 理解 Router 为什么先判断是否已有报告。
- [ ] 分析 LLM 路由与关键词兜底各自的优缺点。
- [ ] 构造至少 10 条输入测试路由准确率。
- [ ] 分析 Refiner 是否真的能做到“只改指定部分”。
- [ ] 思考超长报告全部放入 Prompt 的成本和上下文风险。

需要补的知识：意图分类、Prompt、确定性兜底、上下文窗口。

### 5.4 Planner、Writer 与 Reviewer

文件：

- `backend/app/graph/nodes/planner.py`
- `backend/app/graph/nodes/writer.py`
- `backend/app/graph/nodes/reviewer.py`

- [ ] 理解 Planner 如何利用 Reviewer 的 critique 重新规划。
- [ ] 检查逗号分割 Planner 输出是否稳定。
- [ ] 理解 Writer 如何组织检索上下文。
- [ ] 理解 Reviewer 的 JSON 清洗、重试和 fail-closed 策略。
- [ ] 分析 Reviewer 自增 `revision_number` 的时机。
- [ ] 思考仅用另一个 LLM 评价报告是否可靠。

需要补的知识：结构化输出、Pydantic Schema、重试、模型评估。

### 5.5 FastAPI、Checkpoint 与 SSE

文件：`backend/app/api/routes.py`

- [ ] 理解 `ChatRequest` 的请求校验。
- [ ] 理解异步生成器如何持续产生 SSE 事件。
- [ ] 理解 `AsyncSqliteSaver` 和 `thread_id` 的关系。
- [ ] 打开 SQLite 数据库查看一次会话保存了什么。
- [ ] 区分节点级事件流和模型 Token 级流式输出。
- [ ] 分析同步 LLM、搜索和文件处理对异步接口的影响。
- [ ] 思考客户端断开连接后后台任务会如何处理。

需要补的知识：`async/await`、异步生成器、SSE、数据库持久化。

### 5.6 阶段产物

- [ ] AgentState 字段生产者/消费者表。
- [ ] 每个节点的一页代码阅读笔记。
- [ ] 一份从 HTTP 请求到前端渲染的时序图。
- [ ] 一份不少于 10 条的待改进问题清单。

---

## 6. 第三阶段：吃透 RAG 检索链路

建议用时：3～5 天。

核心文件：

- `backend/app/rag/engine.py`
- `backend/app/graph/nodes/researcher.py`
- `backend/app/tools/search.py`

### 6.1 文档处理

- [ ] 理解 PDF Loader 的输出结构。
- [ ] 理解 `chunk_size=500` 和 `chunk_overlap=50` 的意义。
- [ ] 检查 metadata 中是否包含文件名和页码。
- [ ] 用一份 PDF 打印切片结果并判断语义是否被切断。
- [ ] 比较不同 chunk 大小带来的召回变化。

### 6.2 Embedding 与向量召回

- [ ] 理解 Embedding 是把文本映射为向量，而不是让模型生成答案。
- [ ] 理解相似度搜索的 Top-K。
- [ ] 确认当前实际使用的 Embedding 服务及所需环境变量。
- [ ] 分析 Chroma 持久化目录和 Collection 的生命周期。
- [ ] 分析全局知识库对多用户隔离的影响。

### 6.3 Rerank

- [ ] 理解双塔向量召回速度快但精度有限。
- [ ] 理解 Cross-Encoder 为什么更准但更慢。
- [ ] 解释 `fetch_k=20`、`top_k=5` 的两阶段检索。
- [ ] 对比开启和关闭 Rerank 后的前五条结果。
- [ ] 检查对应依赖是否已写入 `requirements.txt`。

### 6.4 文档相关性 Grader

- [ ] 理解“向量相似”与“足以回答问题”并不完全相同。
- [ ] 构造相关、部分相关、完全无关三组测试。
- [ ] 检查使用 `"YES" in grade` 是否可能误判。
- [ ] 比较 LLM Grader、相似度阈值和混合规则的取舍。

### 6.5 网络搜索

- [ ] 检查 Tavily 返回的原始结构。
- [ ] 分析当前只保留 `content` 丢失了哪些信息。
- [ ] 记录标题、URL、分数和正文对引用溯源的价值。
- [ ] 思考多个搜索子问题产生重复结果时如何去重。

### 6.6 阶段验收

能够脱离代码解释：

```text
PDF → Document → Chunk → Embedding → Chroma
                                  ↓
Query → Vector Recall → Cross-Encoder Rerank → Grader → Writer
```

并回答：

1. 为什么不能把整份 PDF 直接交给模型？
2. Chunk 太大或太小分别有什么问题？
3. 为什么有了向量检索还需要 Rerank？
4. RAG 能降低幻觉，但为什么不能消除幻觉？
5. 怎样证明一次检索改造真的有效？

---

## 7. 第四阶段：完成第一轮工程修复

建议用时：3～7 天。

这一阶段优先修复范围明确、容易验证的问题。每个问题都单独提交，并记录：问题现象、根因、解决方案和验证方法。

### 7.1 文档与依赖一致性

- [ ] 修正 README 中可能错误的后端启动命令。
- [ ] 让 README 的模型描述与实际配置保持一致。
- [ ] 补齐运行项目必需的 Python 依赖。
- [ ] 提供 `.env.example`，但绝不提交真实密钥。
- [ ] 增加合理的 `.gitignore`，排除 `.env`、`__pycache__`、上传文件等。

### 7.2 结构化输出

- [ ] 将 Planner 的逗号字符串升级为结构化列表输出。
- [ ] 将 Reviewer 的手工 JSON 清洗升级为 Pydantic 结构化输出。
- [ ] 保留合理的失败重试和兜底策略。
- [ ] 为非法模型输出编写测试。

### 7.3 状态正确性

- [ ] 明确新任务开始时应该重置哪些 State 字段。
- [ ] 检查旧 critique 是否会影响新话题。
- [ ] 检查循环达到上限时系统是否仍能给用户可理解的结果。
- [ ] 检查 Document Only 提前结束时前端展示是否完整。

### 7.4 文件上传安全

- [ ] 校验扩展名和 MIME 类型。
- [ ] 限制单文件大小和总大小。
- [ ] 不直接信任用户提交的原始文件名。
- [ ] 防止路径穿越和同名覆盖。
- [ ] 确保失败后的临时文件能够清理。

### 7.5 最低限度测试

- [ ] Router 路由测试。
- [ ] Reviewer 合法/非法输出测试。
- [ ] `should_continue` 最大循环次数测试。
- [ ] `route_after_research` 提前结束测试。
- [ ] 上传数量和非法文件测试。
- [ ] 使用 Fake LLM 或 Mock，避免单元测试调用真实 API。

### 7.6 阶段验收

- [ ] 项目可以按 README 从零启动。
- [ ] 核心测试可用一条命令运行。
- [ ] 每个修复都有独立 Git 提交。
- [ ] 能展示至少三个“原问题 → 根因 → 修改 → 验证”的案例。

---

## 8. 第五阶段：完成一项简历级核心改造

建议用时：1～2 周。

推荐主题：**带来源引用、会话隔离和可观测性的混合检索系统**。

### 8.1 改造目标

- 网络搜索保留标题、URL、正文和相关性分数。
- 本地文档保留文件名、页码、chunk id 等 metadata。
- Writer 的关键结论能够标注引用编号。
- 报告末尾生成可点击的参考资料列表。
- 不同 `thread_id` 或用户的知识库相互隔离。
- 记录各节点耗时、模型调用次数、循环次数和错误信息。

### 8.2 建议实施顺序

#### 第一步：定义统一资料结构

例如：

```python
class Evidence(TypedDict):
    source_type: str
    title: str
    content: str
    url: str | None
    file_name: str | None
    page: int | None
    score: float | None
```

- [ ] 将网络搜索和本地检索都转换为统一 Evidence。
- [ ] 避免在 State 中只保存不可解析的大字符串。

#### 第二步：增加引用生成

- [ ] 为 Evidence 分配稳定编号。
- [ ] 在 Writer Prompt 中明确引用规则。
- [ ] 检查引用编号是否真实存在。
- [ ] 处理多个结论引用同一来源的情况。

#### 第三步：会话隔离

- [ ] 分析 Chroma Collection 如何按会话划分。
- [ ] 上传、查询和清空接口都携带会话标识。
- [ ] 确保清空一个会话不会影响其他会话。
- [ ] 编写两个会话交叉查询的隔离测试。

#### 第四步：可观测性

- [ ] 为每个节点记录开始、结束、耗时和状态。
- [ ] 记录检索候选数、最终采用数和 Reviewer 重试次数。
- [ ] 为一次请求生成 trace id。
- [ ] 前端展示必要状态，不泄露 Prompt、密钥或敏感信息。

#### 第五步：效果评估

准备 10～20 个固定问题及预期来源，比较改造前后：

- 检索命中率。
- 引用正确率。
- 无依据结论数量。
- 平均响应时间。
- 平均模型调用次数。
- Reviewer 平均循环次数。

不要虚构提升百分比。只有实际测量后才写入简历。

### 8.3 备选改造主题

如果引用系统已经完成，可继续选择一个方向：

1. 真正的 Token 级流式生成与取消任务。
2. 基于 Redis/Celery 的后台任务和断点恢复。
3. Human-in-the-loop：用户确认计划后再执行搜索。
4. 多模型路由：按任务难度选择模型，降低成本。
5. 检索评测集与自动化 Agent Evaluation。

---

## 9. 必补知识地图

按遇到问题的顺序补，不要求一次学完。

### 9.1 Python

- `TypedDict`、Pydantic 和类型标注。
- 异常处理和自定义异常。
- 生成器与异步生成器。
- `async/await`、阻塞调用和事件循环。
- 模块导入、虚拟环境和依赖管理。

### 9.2 FastAPI

- 请求模型与参数校验。
- `UploadFile` 和文件安全。
- `StreamingResponse`。
- 中间件、CORS 和异常处理。
- 依赖注入与应用生命周期。

### 9.3 LangChain 与 LangGraph

- Chat Model、Prompt、Message。
- Runnable 的 `invoke`、`ainvoke`、`stream`、`astream`。
- State、Node、Edge 和 Conditional Edge。
- Checkpoint、thread 和持久化。
- 结构化输出、工具调用和重试。

### 9.4 RAG

- 文档加载和文本切片。
- Embedding 和向量相似度。
- 向量数据库、Top-K 和 metadata filter。
- Recall 与 Rerank。
- Query Rewrite、去重和引用溯源。
- 检索指标和回答忠实度。

### 9.5 工程能力

- Git 分支和小步提交。
- pytest、Mock 和 Fake LLM。
- 配置管理和密钥安全。
- 日志、Tracing 和性能指标。
- 并发、超时、重试、限流和降级。

---

## 10. 面试准备

### 10.1 三分钟项目介绍模板

按照以下结构组织，不要背诵 README：

1. **背景**：普通 RAG 是一次检索加一次生成，难以完成多步骤调研和自我修正。
2. **方案**：使用 LangGraph 将路由、规划、检索、写作、审核和修订组织成带条件分支与循环的工作流。
3. **关键实现**：混合检索、相关性判断、Reviewer 循环、SQLite Checkpoint、FastAPI SSE。
4. **本人工作**：说明自己发现和解决的问题，以及完成的核心改造。
5. **结果**：只陈述真实测量的数据和效果。
6. **反思**：说明当前系统仍存在的边界及下一步计划。

### 10.2 高频问题

#### Agent 与 LangGraph

- 为什么选择 LangGraph，而不直接写 Python `if/else`？
- 这个项目到底算不算多 Agent？
- State 如何在节点间传递和合并？
- 条件边如何决定下一节点？
- 如何防止 Reviewer 无限循环？
- 为什么失败后回 Planner，而不是只回 Writer？
- 如何实现 Human-in-the-loop？

#### RAG

- 为什么需要切片？Chunk 参数如何选择？
- Embedding 模型如何选择？
- 为什么有向量召回还需要 Rerank？
- 文档相关性 Grader 有什么误判风险？
- 怎样让回答中的引用可以追溯？
- 如何评估检索质量和回答忠实度？

#### FastAPI 与并发

- SSE 与 WebSocket 有什么区别？
- 当前 SSE 是节点级还是 Token 级流式？
- 异步接口中调用同步 LLM 会发生什么？
- 用户中途断开连接怎么办？
- 多个用户同时上传文档会发生什么？

#### 稳定性与安全

- 模型输出不符合 JSON 如何处理？
- 外部搜索超时如何重试和降级？
- 如何防止 Prompt Injection？
- 上传 PDF 有哪些安全风险？
- API Key 应如何保存？
- 如何限制 Token 成本和调用次数？

#### 项目真实性

- 项目最难的问题是什么？
- 你具体负责了什么？
- 原版本有什么问题？
- 为什么采用这个方案而不是其他方案？
- 如何验证修改有效？
- 如果重新设计，你会改什么？

### 10.3 STAR 案例模板

为每个核心改造准备一份：

```text
Situation：当时系统出现了什么问题？
Task：你需要达到什么目标？
Action：你如何定位、设计、实现和验证？
Result：结果如何，有什么数据？
Trade-off：方案牺牲了什么，还有什么边界？
```

至少准备三个案例：

- 一个 Agent 工作流或状态问题。
- 一个 RAG 或引用质量问题。
- 一个异步、并发、测试或稳定性问题。

---

## 11. 简历书写原则

简历不要只罗列技术名词，也不要写无法证明的效果。

不推荐：

> 使用 LangChain、LangGraph、FastAPI、Chroma 构建智能 Agent 系统。

推荐结构：

> 基于 LangGraph 将调研任务拆分为意图路由、规划、混合检索、生成和审核节点，通过条件边与最大重试次数实现可控的自我修正闭环。

> 设计统一 Evidence 数据结构，保留网页 URL 与 PDF 页码，实现报告结论到原始资料的引用溯源，并通过固定评测集验证引用正确率。

> 基于 thread_id 和独立向量集合实现会话级知识库隔离，避免多用户上传、查询和清空操作相互污染。

其中的技术成果和数据必须以实际完成情况为准。

---

## 12. 推荐的 Git 实践

为证明项目演进过程，每次只提交一个明确改动。

示例提交：

```text
docs: correct backend startup instructions
chore: complete backend runtime dependencies
test: add graph routing unit tests
refactor: replace planner string parsing with structured output
fix: reset task-scoped state for new topics
feat: preserve metadata for web and document evidence
feat: add traceable citations to generated reports
feat: isolate vector collections by thread
perf: avoid blocking calls in async chat stream
```

每次提交前确认：

- [ ] 修改范围是否单一。
- [ ] 是否包含必要测试。
- [ ] 是否误提交 `.env`、数据库、上传文件或缓存。
- [ ] README 是否需要同步更新。
- [ ] 能否用一句话解释这次提交的价值。

---

## 13. 建议学习日程

### 第 1 周：能跑、能画、能讲

- 第 1 天：配置环境，启动前后端。
- 第 2 天：走通四个核心场景并记录日志。
- 第 3 天：阅读 State 和 Graph。
- 第 4 天：阅读 Router、Planner、Writer、Reviewer。
- 第 5 天：阅读 FastAPI、Checkpoint 和 SSE。
- 第 6 天：画架构图和时序图。
- 第 7 天：进行第一次 3 分钟项目讲解并录音复盘。

### 第 2 周：吃透 RAG 并补测试

- 第 1～2 天：PDF、切片、Embedding、Chroma。
- 第 3 天：向量召回和 Rerank。
- 第 4 天：Grader 和混合检索策略。
- 第 5～6 天：Mock LLM，编写核心节点测试。
- 第 7 天：整理 RAG 面试题和实验结果。

### 第 3 周：修复原项目问题

- 修正文档和依赖。
- 改进结构化输出。
- 修复新旧任务状态污染。
- 增加上传安全检查。
- 为每项修复准备 STAR 案例。

### 第 4～5 周：核心改造

- 设计 Evidence 数据结构。
- 实现引用溯源。
- 实现会话知识库隔离。
- 增加执行指标。
- 建立小型评测集并测量结果。

### 第 6 周：简历和模拟面试

- 整理 Git 历史和 README。
- 录制演示视频或准备演示脚本。
- 完善三分钟项目介绍。
- 对高频问题逐一口述回答。
- 根据真实改造结果写简历项目描述。

---

## 14. 每日学习记录模板

```markdown
## 日期

### 今天的目标

- [ ]

### 今天追踪的调用链


### 新理解的知识


### 遇到的问题


### 根因


### 修改与验证


### 仍然不确定的地方


### 如果面试官问，我会这样回答


### 明天第一件事

```

---

## 15. 项目消化完成检查表

只有大部分项目都能打勾，才适合在面试中将它作为主项目深入讲解。

- [ ] 我能从零启动项目，而不是依赖已有环境。
- [ ] 我能画出完整工作流并解释每条条件边。
- [ ] 我能列出 AgentState 每个字段的作用。
- [ ] 我能解释一次请求如何从 FastAPI 到达 Vue。
- [ ] 我能解释 Checkpoint 和 thread_id。
- [ ] 我能解释 PDF 从上传到召回的完整过程。
- [ ] 我能解释向量召回与 Rerank 的差异。
- [ ] 我能区分节点级 SSE 和 Token 级流式输出。
- [ ] 我知道当前项目至少五个真实缺陷。
- [ ] 我独立修复了至少三个缺陷。
- [ ] 我完成了至少一项简历级核心改造。
- [ ] 核心逻辑有自动化测试。
- [ ] 我有真实的改造前后评测数据。
- [ ] 我能讲清方案的取舍和未解决问题。
- [ ] 我的 Git 提交能够证明项目的演进过程。
- [ ] 我能完成三分钟介绍并应对十分钟追问。

完成这些项目后，Insight 才不只是一个“看过源码的项目”，而会成为一个你真正运行过、分析过、修复过、改造过并能承担技术决策责任的项目。
