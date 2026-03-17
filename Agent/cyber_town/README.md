# 赛博小镇 - Cyber Town

## 简介

赛博小镇(Cyber Town)是一个基于大型语言模型的多智能体社会模拟系统。该项目实现了Datawhale Hello-Agents教程第十五章的内容,构建了一个包含多个AI智能体的虚拟小镇,模拟真实社会中的互动、对话和协作。

## 功能特性

### 核心功能

- **智能体系统**: 具有个性、记忆、情绪和需求的AI智能体
- **记忆系统**: 智能体可以记录、反思和检索记忆
- **环境系统**: 包含多种地点类型(住宅、商业、公共、工作场所、娱乐)
- **交互系统**: 智能体之间可以进行对话和社交互动
- **事件系统**: 随机事件会影响整个小镇
- **模拟引擎**: 可配置的模拟引擎,支持多种运行模式

### 智能体特性

每个智能体都具备:
- 📋 **独特档案**: 姓名、年龄、职业、性格、背景故事
- 🧠 **记忆系统**: 记录经历、反思、生成推论
- 😊 **情绪系统**: 正面/负面情绪,动态变化
- 🏃 **需求系统**: 能量、饱腹度、社交需求
- 🎯 **目标系统**: 根据需求决定行动
- 💬 **社交能力**: 与其他智能体对话交流

### 小镇环境

小镇包含多个地点:
- 🏠 **住宅区**: 智能体居住的地方
- ☕ **咖啡馆**: 社交、休闲的场所
- 🍽️ **餐厅**: 满足饮食需求
- 🌳 **公园**: 户外活动、社交
- 📚 **图书馆**: 学习、工作
- 🏢 **办公楼**: 工作场所
- 🏫 **学校**: 教育机构
- 📖 **书店**: 购物、阅读
- 💪 **健身房**: 运动健身
- 🎉 **酒吧**: 夜间娱乐

## 安装

### 环境要求

- Python 3.7+
- pip

### 安装步骤

1. 克隆或下载项目
```bash
cd Agent/cyber_town
```

2. 安装依赖
```bash
pip install -r requirements.txt
```

## 使用方法

### 方式一: 使用启动脚本

**Windows:**
```bash
run.bat
```

**Linux/Mac:**
```bash
chmod +x run.sh
./run.sh
```

### 方式二: 直接运行主程序

```bash
python -m cyber_town.main
```

### 方式三: 命令行参数

```bash
# 快速演示
python -m cyber_town.main --mode quick

# 标准模拟
python -m cyber_town.main --mode standard

# 大规模模拟
python -m cyber_town.main --mode large

# 交互式模式
python -m cyber_town.main --mode interactive

# 自定义参数
python -m cyber_town.main --mode custom --agents 20 --steps 100 --delay 0.2
```

### 方式四: 在代码中使用

```python
from cyber_town.town import create_default_town
from cyber_town.simulation import create_simulation

# 创建小镇
town = create_default_town("赛博小镇", num_agents=10)

# 创建模拟引擎
engine = create_simulation(town, time_step_delay=0.2)

# 运行模拟
result = engine.run(steps=50, verbose=True)

# 查看结果
print(result)
```

## 运行模式

### 1. 快速演示
- 5个智能体
- 模拟20步
- 适合快速体验

### 2. 标准模拟
- 10个智能体
- 模拟50步
- 平衡的配置

### 3. 大规模模拟
- 25个智能体
- 模拟100步
- 复杂的社会互动

### 4. 交互式模式
- 自定义智能体数量
- 手动控制每一步
- 适合观察细节

### 5. 自定义模拟
- 完全自定义所有参数
- 灵活配置

## 项目结构

```
cyber_town/
├── __init__.py           # 包初始化
├── agent.py              # 智能体类
├── memory.py             # 记忆系统
├── environment.py        # 环境系统
├── town.py               # 小镇管理
├── simulation.py         # 模拟引擎
├── main.py               # 主程序
├── config.py             # 配置文件
├── requirements.txt      # 依赖包
├── run.bat               # Windows启动脚本
├── run.sh                # Linux/Mac启动脚本
└── README.md             # 说明文档
```

## 核心概念

### 智能体(Agent)
智能体是小镇的居民,具有:
- 独特的个性和背景
- 记忆系统记录经历
- 需求系统驱动行为
- 社交能力建立关系

### 记忆(Memory)
记忆系统允许智能体:
- 记录重要事件
- 按地点、情感、相关智能体检索
- 反思记忆生成高层次推论
- 影响未来的决策

### 环境(Environment)
环境包含:
- 多种类型的地点
- 每个地点有容量限制
- 地点之间的空间关系
- 时间系统(白天/夜晚)

### 小镇(Town)
小镇管理:
- 所有智能体
- 环境
- 对话记录
- 随机事件

## 示例输出

```
============================================================
开始模拟: 赛博小镇
智能体数量: 5
模拟步数: 20
============================================================

--- 步骤 1/20 (上午) ---
活动:
  张三: 我饿了,需要吃东西
  李四: 我太累了,需要休息

对话:
  张三说:你好,最近怎么样?
  李四点点头,表示理解

============================================================
模拟完成!
============================================================
执行步数: 20
执行时间: 3.45秒
对话次数: 8
事件次数: 1
平均情绪: 0.62
```

## 扩展功能

### 添加自定义智能体

```python
from cyber_town.agent import Agent, AgentProfile

profile = AgentProfile(
    name="小明",
    age=25,
    occupation="设计师",
    personality="开朗",
    background="刚毕业的设计师",
    hobbies=["绘画", "摄影"]
)

agent = Agent("agent_100", profile, "home")
town.add_agent(agent)
```

### 添加自定义地点

```python
from cyber_town.environment import Location, LocationType

location = Location(
    name="museum",
    location_type=LocationType.PUBLIC,
    capacity=30,
    description="艺术博物馆",
    facilities=["展厅", "咖啡厅"]
)

town.environment.add_location(location)
```

### 自定义事件处理

```python
def on_event(event):
    print(f"⚡ 事件触发: {event['description']}")
    # 处理事件...

engine.add_event_callback(on_event)
```

## 技术特点

1. **模块化设计**: 清晰的模块划分,易于理解和扩展
2. **纯Python实现**: 无外部LLM依赖,使用规则引擎模拟
3. **灵活配置**: 支持多种配置选项和运行模式
4. **详细文档**: 代码注释和文档齐全
5. **可观测性**: 丰富的输出和状态查询

## 应用场景

- 🎓 教学演示: 展示多智能体系统原理
- 🔬 研究实验: 研究社会交互和群体行为
- 🎮 游戏开发: NPC行为模拟
- 🤖 AI研究: 智能体协作和社交

## 贡献

欢迎提交Issue和Pull Request!

## 许可证

MIT License

## 致谢

本项目基于Datawhale Hello-Agents教程第十五章内容实现。

## 联系方式

如有问题或建议,欢迎联系。

---

**赛博小镇 - 让AI智能体生活在虚拟世界**
