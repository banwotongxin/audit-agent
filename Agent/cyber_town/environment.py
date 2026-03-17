"""
环境系统 - 赛博小镇的场地和设施
"""

from typing import Dict, List, Set, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import random


class LocationType(Enum):
    """地点类型枚举"""
    RESIDENTIAL = "residential"  # 住宅
    COMMERCIAL = "commercial"  # 商业
    PUBLIC = "public"  # 公共
    WORKPLACE = "workplace"  # 工作场所
    ENTERTAINMENT = "entertainment"  # 娱乐


@dataclass
class Location:
    """地点"""
    name: str
    location_type: LocationType
    capacity: int = 10  # 最大容纳人数
    description: str = ""
    facilities: List[str] = field(default_factory=list)  # 设施列表
    current_occupants: Set[str] = field(default_factory=set)  # 当前 occupants

    def add_occupant(self, agent_id: str) -> bool:
        """添加occupant"""
        if len(self.current_occupants) < self.capacity:
            self.current_occupants.add(agent_id)
            return True
        return False

    def remove_occupant(self, agent_id: str):
        """移除occupant"""
        self.current_occupants.discard(agent_id)

    def get_occupant_count(self) -> int:
        """获取occupant数量"""
        return len(self.current_occupants)

    def get_nearby_agents(self, exclude_agent: Optional[str] = None) -> List[str]:
        """获取附近的智能体列表"""
        occupants = list(self.current_occupants)
        if exclude_agent and exclude_agent in occupants:
            occupants.remove(exclude_agent)
        return occupants

    def is_full(self) -> bool:
        """是否已满"""
        return len(self.current_occupants) >= self.capacity

    def __repr__(self) -> str:
        return f"Location({self.name}, {len(self.current_occupants)}/{self.capacity})"


class Environment:
    """赛博小镇环境"""

    def __init__(self, name: str = "赛博小镇"):
        """
        初始化环境

        Args:
            name: 小镇名称
        """
        self.name = name
        self.locations: Dict[str, Location] = {}
        self.time = 0  # 模拟时间步
        self.day_cycle = 0  # 白天/夜晚周期 (0-1)

        # 初始化默认地点
        self._init_default_locations()

    def _init_default_locations(self):
        """初始化默认地点"""
        default_locations = [
            Location("home", LocationType.RESIDENTIAL, 100, "住宅区", ["床", "厨房", "客厅"]),
            Location("cafe", LocationType.COMMERCIAL, 15, "咖啡馆", ["咖啡", "蛋糕", "聊天区"]),
            Location("restaurant", LocationType.COMMERCIAL, 20, "餐厅", ["食物", "座位"]),
            Location("park", LocationType.PUBLIC, 30, "公园", ["长椅", "花坛", "游乐设施"]),
            Location("library", LocationType.PUBLIC, 25, "图书馆", ["书籍", "阅读区", "电脑"]),
            Location("office", LocationType.WORKPLACE, 40, "办公楼", ["办公室", "会议室"]),
            Location("school", LocationType.WORKPLACE, 50, "学校", ["教室", "操场", "图书馆"]),
            Location("bookstore", LocationType.COMMERCIAL, 10, "书店", ["书籍", "咖啡角"]),
            Location("gym", LocationType.ENTERTAINMENT, 20, "健身房", ["健身器材", "淋浴间"]),
            Location("bar", LocationType.ENTERTAINMENT, 25, "酒吧", ["吧台", "座位", "音乐"]),
        ]

        for loc in default_locations:
            self.locations[loc.name] = loc

    def add_location(self, location: Location):
        """添加地点"""
        self.locations[location.name] = location

    def get_location(self, name: str) -> Optional[Location]:
        """获取地点"""
        return self.locations.get(name)

    def get_locations_by_type(self, location_type: LocationType) -> List[Location]:
        """按类型获取地点"""
        return [
            loc for loc in self.locations.values()
            if loc.location_type == location_type
        ]

    def get_all_locations(self) -> List[Location]:
        """获取所有地点"""
        return list(self.locations.values())

    def move_agent(self, agent_id: str, from_location: str, to_location: str) -> bool:
        """
        移动智能体

        Args:
            agent_id: 智能体ID
            from_location: 来源地点
            to_location: 目标地点

        Returns:
            是否移动成功
        """
        from_loc = self.get_location(from_location)
        to_loc = self.get_location(to_location)

        if not from_loc or not to_loc:
            return False

        if to_loc.is_full():
            return False

        from_loc.remove_occupant(agent_id)
        to_loc.add_occupant(agent_id)
        return True

    def agent_enter(self, agent_id: str, location: str) -> bool:
        """
        智能体进入地点

        Args:
            agent_id: 智能体ID
            location: 地点名称

        Returns:
            是否成功进入
        """
        loc = self.get_location(location)
        if loc and not loc.is_full():
            loc.add_occupant(agent_id)
            return True
        return False

    def agent_leave(self, agent_id: str, location: str):
        """
        智能体离开地点

        Args:
            agent_id: 智能体ID
            location: 地点名称
        """
        loc = self.get_location(location)
        if loc:
            loc.remove_occupant(agent_id)

    def get_nearby_locations(self, location: str, radius: int = 1) -> List[Location]:
        """
        获取附近的地点

        Args:
            location: 当前地点
            radius: 搜索半径

        Returns:
            附近的地点列表
        """
        # 简化实现:随机返回一些其他地点
        all_locations = list(self.locations.values())
        current = self.get_location(location)

        if not current:
            return []

        nearby = [loc for loc in all_locations if loc.name != location]

        # 按地点类型相关性排序
        location_priority = {
            LocationType.RESIDENTIAL: [LocationType.COMMERCIAL, LocationType.PUBLIC],
            LocationType.COMMERCIAL: [LocationType.PUBLIC, LocationType.ENTERTAINMENT],
            LocationType.WORKPLACE: [LocationType.COMMERCIAL, LocationType.PUBLIC],
            LocationType.PUBLIC: [LocationType.COMMERCIAL, LocationType.ENTERTAINMENT],
            LocationType.ENTERTAINMENT: [LocationType.COMMERCIAL, LocationType.PUBLIC]
        }

        if current.location_type in location_priority:
            priority_types = location_priority[current.location_type]
            nearby.sort(
                key=lambda loc: (
                    0 if loc.location_type in priority_types else 1,
                    random.random()
                )
            )

        return nearby[:radius + 2]  # 返回最多 radius+2 个地点

    def get_agent_location(self, agent_id: str) -> Optional[str]:
        """获取智能体所在地点"""
        for location_name, location in self.locations.items():
            if agent_id in location.current_occupants:
                return location_name
        return None

    def get_location_stats(self) -> Dict[str, Dict[str, int]]:
        """获取地点统计信息"""
        stats = {}
        for name, location in self.locations.items():
            stats[name] = {
                "occupants": location.get_occupant_count(),
                "capacity": location.capacity
            }
        return stats

    def update_time(self):
        """更新时间"""
        self.time += 1
        self.day_cycle = (self.day_cycle + 0.01) % 1

    def is_day(self) -> bool:
        """是否是白天"""
        return self.day_cycle < 0.5

    def get_time_description(self) -> str:
        """获取时间描述"""
        if self.day_cycle < 0.2:
            return "清晨"
        elif self.day_cycle < 0.4:
            return "上午"
        elif self.day_cycle < 0.5:
            return "中午"
        elif self.day_cycle < 0.7:
            return "下午"
        elif self.day_cycle < 0.8:
            return "傍晚"
        else:
            return "夜晚"

    def get_environment_summary(self) -> str:
        """获取环境摘要"""
        summary_parts = [f"=== {self.name} 环境摘要 ==="]
        summary_parts.append(f"时间: {self.get_time_description()} (周期: {self.day_cycle:.2f})")
        summary_parts.append(f"模拟步数: {self.time}")
        summary_parts.append("\n各地点人员分布:")

        for name, location in self.locations.items():
            occupancy = f"{location.get_occupant_count()}/{location.capacity}"
            summary_parts.append(f"  {name:12s}: {occupancy:>8s} - {location.description}")

        return "\n".join(summary_parts)

    def get_random_location(self, location_type: Optional[LocationType] = None) -> Optional[Location]:
        """获取随机地点"""
        if location_type:
            locations = self.get_locations_by_type(location_type)
        else:
            locations = list(self.locations.values())

        if locations:
            return random.choice(locations)
        return None

    def __repr__(self) -> str:
        total_occupants = sum(loc.get_occupant_count() for loc in self.locations.values())
        return f"Environment({self.name}, {len(self.locations)} locations, {total_occupants} agents)"


def create_default_environment() -> Environment:
    """创建默认环境"""
    return Environment("赛博小镇")


def create_custom_environment(locations: List[Location], name: str = "自定义小镇") -> Environment:
    """
    创建自定义环境

    Args:
        locations: 地点列表
        name: 环境名称

    Returns:
        自定义环境
    """
    env = Environment(name)
    env.locations = {loc.name: loc for loc in locations}
    return env
