# GameAgent：自动游戏开发多 Agent 系统设计文档

## 1. 概述

### 1.1 目标
构建一个多 Agent 系统，接收自然语言描述，输出一个可直接在 Godot 4 中打开并运行的简单 2D 游戏项目。系统在设计上通过 `GameEngine` 抽象保持引擎无关，当前实现以 Godot 4 + GDScript + GUT 为目标适配器。系统本身采用 TDD（测试驱动开发）方式构建，同时系统内部的代码生成流程也嵌入 TDD 循环（Red → Green → Refactor）。

### 1.2 最小可用形态（MVP）
- 输入：一句自然语言，例如 "做一个 Pong 游戏，玩家用 W/S 控制"
- 输出：完整的 Godot 4 项目文件夹（含 GDScript、场景、GUT 测试、占位资源、文档）
- 支持游戏类型：简单 2D 游戏（Pong 等）
- 输出目标：可在 Godot Editor 中打开并运行

### 1.3 非目标
- 3D 游戏、复杂 AI、网络联机
- 真实美术/音效资源生成（MVP 仅使用占位资源或 prompt 描述）
- 自动部署到 WebGL 并发布
- 多语言/本地化

## 2. 架构设计

### 2.1 选型
采用 **混合式架构**：由 Orchestrator 控制 TDD 主流程，各阶段内部允许 Agent 基于共享产物仓库反复迭代。

对比方案：
- 集中式顺序流水线：清晰但僵化
- 事件总线：灵活但调试困难
- 混合式（选中）：兼顾清晰与灵活，最贴合 TDD

### 2.2 核心组件

| 组件 | 职责 | 依赖 |
|------|------|------|
| Orchestrator | 维护状态机，调度 Agent，决定前进/回退/终止 | Artifact Repository、Test Runner、各 Agent |
| Designer Agent | 根据输入产出 GDD | LLM Client |
| Tester Agent | Red 阶段写失败测试；验收阶段运行 playable 测试 | Artifact Repository、LLM Client |
| Programmer Agent | Green 阶段写最小程序让测试通过 | Artifact Repository、LLM Client |
| Reviewer Agent | Refactor 阶段重构代码，保持测试通过 | Artifact Repository、LLM Client |
| Artist Agent | 产出占位资源描述 / prompt | Artifact Repository、LLM Client |
| Artifact Repository | 文件系统形式的唯一真实数据源 | 文件系统 |
| GameEngine | 引擎无关抽象端口：项目初始化、运行测试、校验 | 引擎二进制 |
| GodotEngine | `GameEngine` 的 Godot 4 适配器 | Godot 4 二进制、GUT |
| Test Runner | 执行单元/集成/可玩性测试 | GUT、Godot Editor |
| LLM Client | 按角色路由到不同模型，封装 prompt/重试/解析 | 各 LLM Provider |

### 2.3 产物仓库结构

```
output/
├─ docs/
│  ├─ GDD.md
│  └─ test_plan.md
└─ godot_project/
   ├─ project.godot
   ├─ scripts/
   │  ├─ paddle.gd
   │  ├─ ball.gd
   │  └─ game_manager.gd
   ├─ scenes/
   │  └─ main.tscn
   ├─ tests/
   │  ├─ unit/
   │  │  ├─ test_paddle.gd
   │  │  └─ test_ball.gd
   │  ├─ integration/
   │  │  └─ test_scene.gd
   │  └─ playmode/
   │     └─ test_playable.gd
   └─ addons/
      └─ gut/
```

### 2.4 Agent 统一接口

系统本身使用 Python 实现，Agent 接口概念如下（伪代码）：

```python
class Agent(ABC):
    role: Role
    @abstractmethod
    def execute(self, phase: Phase, repo: ArtifactRepo, llm: LLMClient) -> TaskResult:
        ...
```

## 3. 数据流与 TDD 阶段

### 3.1 主流程

```
用户输入 → Orchestrator
    ↓
[1] Design（Designer 写 GDD）
    ↓
[2] Red（Tester 根据 GDD 写失败测试）
    ↓
[3] Green（Programmer 写最小程序）
    ↓
[4] Refactor（Reviewer 重构，测试保持绿色）
    ↓
[5] Asset（Artist 产出占位资源描述）
    ↓
[6] Acceptance（三层测试全绿）
    ↓
输出 Unity 项目
```

### 3.2 阶段内迭代

- 每个阶段执行后，Orchestrator 检查阶段产物是否满足退出条件。
- 若不满足（如测试未失败、编译错误、测试未通过），回退到对应阶段重新执行，附带错误上下文。
- 每阶段设置最大迭代次数，超出则 Orchestrator 终止并输出报告。

### 3.3 示例：Pong

| 阶段 | 输入 | 输出 |
|------|------|------|
| Design | "做一个 Pong 游戏，玩家用 W/S 控制" | docs/GDD.md（玩法、输入、胜负条件、对象） |
| Red | GDD | godot_project/tests/unit/test_paddle.gd（初始失败） |
| Green | 失败测试 + GDD | godot_project/scripts/paddle.gd、ball.gd、game_manager.gd |
| Refactor | 实现代码 + 测试 | 重构后的代码，测试仍绿 |
| Asset | GDD | asset_prompts.md（色块/形状描述） |
| Acceptance | 完整项目 | 测试报告 + 可运行项目 |

## 4. 测试策略

### 4.1 三层测试金字塔

1. **单元测试（EditMode）**
   - 大量、快速、纯逻辑
   - 断言：Paddle 移动速度、Ball 反弹方向、得分计算
   - 由 Tester Agent 在 Red 阶段生成

2. **集成测试（PlayMode/EditMode）**
   - 中等数量，验证场景加载、组件绑定
   - 断言：Paddle 上存在 Controller、Ball 有 Rigidbody2D

3. **可玩性验收（PlayMode）**
   - 少量、较慢、价值高
   - 断言：球开始运动后位置改变、得分能变化、游戏能正常结束

### 4.2 测试执行

- 使用 GUT（Godot Unit Test）框架
- 单元测试继承 `GutTest`，使用 `assert_eq`、`assert_true` 等断言
- 通过 Godot 4 headless 模式在命令行运行全部测试
- PlayMode 测试启动 Godot 运行时，可通过预定义输入序列模拟玩家

## 5. 错误处理与回退策略

### 5.1 可恢复错误

| 错误 | 处理 |
|------|------|
| 编译失败 | 返回 Programmer + 编译错误日志 |
| 单个测试失败 | 重试 3 次，仍失败则回退 |
| GDD 与实现冲突 | 返回 Designer 修订 |

### 5.2 不可恢复错误

| 错误 | 处理 |
|------|------|
| LLM 调用失败/超时 | 重试并降级模型 |
| Unity 编辑器崩溃 | 标记失败，保留产物 |
| 超过全局最大轮次 | 优雅终止并输出报告 |

## 6. LLM 配置

不同 Agent 使用不同模型。以下模型名仅为示例，实际以可用模型和配置为准：

```yaml
llm:
  designer:   { model: example-designer-model,   temperature: 0.7 }
  programmer: { model: example-coder-model,      temperature: 0.2 }
  tester:     { model: example-reasoner-model,   temperature: 0.3 }
  reviewer:   { model: example-light-model,      temperature: 0.2 }
  artist:     { model: example-general-model,    temperature: 0.6 }
```

LLM Client 统一封装 prompt 模板、重试、输出解析，使 Orchestrator 和各 Agent 不直接依赖具体模型。

## 7. 实现语言与运行时

- 多 Agent 系统本身：Python 3.10+
- 生成游戏：Godot 4 + GDScript（通过 `GameEngine` 抽象，未来可接入其他引擎）
- 测试框架：GUT (Godot Unit Test)
- 产物管理：文件系统

## 8. 风险与缓解

| 风险 | 缓解 |
|------|------|
| LLM 生成 GDScript 代码编译失败率高 | 在 prompt 中嵌入 Godot 4 API 示例；失败后回退重试 |
| GUT 插件安装失败或版本不兼容 | 使用固定 release 源码 zip；本地缓存避免重复下载 |
| 可玩性测试不稳定 | 使用确定性输入序列；设置宽松断言 |
| 阶段间上下文丢失 | 所有产物写入文件；Orchestrator 维护完整日志 |
| Godot Editor 自动化复杂 | 优先使用 GUT 单元测试；PlayMode 测试作为补充 |

## 9. 后续步骤

1. 确认本设计文档
2. 使用 writing-plans skill 制定实施计划
3. 以 TDD 方式逐步实现 Orchestrator、Agent 抽象、LLM Client、Test Runner 集成
