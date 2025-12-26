import json
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Any, Dict, Optional

@dataclass
class MCPMessage:
    """MCP协议消息结构"""
    # 消息基本信息
    message_id: str  # 消息唯一标识
    sender: str  # 发送者（Agent标识）
    receiver: str  # 接收者（Agent标识）
    timestamp: str  # 消息时间戳
    message_type: str  # 消息类型：request/response/notification
    
    # 消息内容
    action: str  # 动作类型：analyze/validate/generate/execute
    content: Any  # 消息内容
    
    # 上下文信息
    context_id: Optional[str] = None  # 上下文ID，用于关联相关消息
    metadata: Optional[Dict[str, Any]] = None  # 额外元数据
    
    def __post_init__(self):
        if not self.timestamp:
            self.timestamp = datetime.utcnow().isoformat()
        if not self.metadata:
            self.metadata = {}
    
    def to_json(self) -> str:
        """转换为JSON字符串"""
        return json.dumps(asdict(self), ensure_ascii=False, default=str)
    
    @classmethod
    def from_json(cls, json_str: str) -> "MCPMessage":
        """从JSON字符串解析"""
        data = json.loads(json_str)
        return cls(**data)
