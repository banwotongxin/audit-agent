"""
赛博小镇配置文件
"""

# 小镇配置
TOWN_CONFIG = {
    "name": "赛博小镇",
    "description": "基于大型语言模型的多智能体社会模拟系统"
}

# 默认地点配置
DEFAULT_LOCATIONS = [
    {
        "name": "home",
        "type": "residential",
        "capacity": 100,
        "description": "住宅区"
    },
    {
        "name": "cafe",
        "type": "commercial",
        "capacity": 15,
        "description": "咖啡馆"
    },
    {
        "name": "restaurant",
        "type": "commercial",
        "capacity": 20,
        "description": "餐厅"
    },
    {
        "name": "park",
        "type": "public",
        "capacity": 30,
        "description": "公园"
    },
    {
        "name": "library",
        "type": "public",
        "capacity": 25,
        "description": "图书馆"
    },
    {
        "name": "office",
        "type": "workplace",
        "capacity": 40,
        "description": "办公楼"
    },
    {
        "name": "school",
        "type": "workplace",
        "capacity": 50,
        "description": "学校"
    },
    {
        "name": "bookstore",
        "type": "commercial",
        "capacity": 10,
        "description": "书店"
    },
    {
        "name": "gym",
        "type": "entertainment",
        "capacity": 20,
        "description": "健身房"
    },
    {
        "name": "bar",
        "type": "entertainment",
        "capacity": 25,
        "description": "酒吧"
    }
]

# 默认智能体配置
DEFAULT_AGENTS = [
    {
        "id": "agent_1",
        "name": "张三",
        "age": 28,
        "occupation": "作家",
        "personality": "开朗",
        "background": "出生在小镇,一直在这里生活",
        "hobbies": ["阅读", "写作"],
        "location": "home"
    },
    {
        "id": "agent_2",
        "name": "李四",
        "age": 32,
        "occupation": "艺术家",
        "personality": "温和",
        "background": "从大城市来到小镇寻找宁静",
        "hobbies": ["绘画", "音乐"],
        "location": "home"
    },
    {
        "id": "agent_3",
        "name": "王五",
        "age": 25,
        "occupation": "程序员",
        "personality": "内向",
        "background": "外地来小镇工作",
        "hobbies": ["游戏", "电影"],
        "location": "home"
    },
    {
        "id": "agent_4",
        "name": "赵六",
        "age": 35,
        "occupation": "医生",
        "personality": "乐观",
        "background": "本地居民,深爱这个小镇",
        "hobbies": ["运动", "旅行"],
        "location": "home"
    },
    {
        "id": "agent_5",
        "name": "孙七",
        "age": 29,
        "occupation": "教师",
        "personality": "谨慎",
        "background": "刚搬到小镇不久",
        "hobbies": ["烹饪", "园艺"],
        "location": "home"
    }
]

# 模拟配置
SIMULATION_CONFIG = {
    "time_step_delay": 0.1,  # 每步延迟(秒)
    "max_steps": 100,  # 最大步数
    "conversation_probability": 0.2,  # 对话概率
    "event_probability": 0.05,  # 事件概率
    "verbose": True  # 详细输出
}

# 智能体参数配置
AGENT_CONFIG = {
    "max_memories": 1000,  # 最大记忆数量
    "energy_initial": 100,  # 初始能量
    "hunger_initial": 100,  # 初始饱腹度
    "social_need_initial": 50,  # 初始社交需求
    "mood_initial": 0.5,  # 初始情绪
    "energy_threshold": 30,  # 能量阈值
    "hunger_threshold": 30,  # 饥饿阈值
    "social_need_threshold": 70  # 社交需求阈值
}

# 对话主题
CONVERSATION_TOPICS = [
    "谈论天气",
    "讨论工作",
    "分享最近的生活",
    "计划未来的活动",
    "闲聊兴趣爱好",
    "交换小镇消息"
]

# 随机事件配置
EVENTS_CONFIG = [
    {
        "type": "weather",
        "description": "小镇突然下起了雨",
        "probability": 0.3,
        "effects": ["智能体们纷纷寻找避雨处", "咖啡馆和商店变得更加热闹"]
    },
    {
        "type": "celebration",
        "description": "小镇举办节庆活动",
        "probability": 0.2,
        "effects": ["居民们聚集在广场", "气氛变得欢乐"]
    },
    {
        "type": "news",
        "description": "传来了好消息",
        "probability": 0.25,
        "effects": ["大家的心情变得更好", "讨论变得更加活跃"]
    },
    {
        "type": "market",
        "description": "周末集市开张了",
        "probability": 0.25,
        "effects": ["居民们纷纷去购物", "商业区变得热闹"]
    }
]

# 输出配置
OUTPUT_CONFIG = {
    "save_conversations": True,  # 保存对话记录
    "save_state": True,  # 保存状态
    "output_dir": "./cyber_town_output",  # 输出目录
    "log_level": "INFO"  # 日志级别
}
