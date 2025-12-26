import uuid
import logging
from typing import Dict, Callable, List, Optional
from .message import MCPMessage

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("MCPProtocol")

class MCPProtocol:
    """MCP协议实现，管理Agent间通信"""
    
    def __init__(self):
        self.agents: Dict[str, Callable[[MCPMessage], MCPMessage]] = {}
        self.message_history: List[MCPMessage] = []
    
    def register_agent(self, agent_id: str, handler: Callable[[MCPMessage], MCPMessage]):
        """注册Agent及其消息处理函数"""
        self.agents[agent_id] = handler
        logger.info(f"Agent {agent_id} registered successfully")
    
    def unregister_agent(self, agent_id: str):
        """注销Agent"""
        if agent_id in self.agents:
            del self.agents[agent_id]
            logger.info(f"Agent {agent_id} unregistered successfully")
    
    def send_message(self, message: MCPMessage) -> Optional[MCPMessage]:
        """发送消息并获取响应"""
        logger.info(f"Sending message from {message.sender} to {message.receiver}: {message.action}")
        
        # 记录消息历史
        self.message_history.append(message)
        
        # 检查接收者是否存在
        if message.receiver not in self.agents:
            logger.error(f"Receiver {message.receiver} not found")
            return None
        
        try:
            # 调用接收者的处理函数
            response = self.agents[message.receiver](message)
            logger.info(f"Received response from {message.receiver}")
            
            # 记录响应
            self.message_history.append(response)
            return response
        except Exception as e:
            logger.error(f"Error processing message: {str(e)}")
            return None
    
    def create_message(self, sender: str, receiver: str, action: str, content: any, message_type: str = "request") -> MCPMessage:
        """创建新消息"""
        return MCPMessage(
            message_id=str(uuid.uuid4()),
            sender=sender,
            receiver=receiver,
            timestamp="",
            message_type=message_type,
            action=action,
            content=content
        )
    
    def get_message_history(self, context_id: Optional[str] = None) -> List[MCPMessage]:
        """获取消息历史"""
        if context_id:
            return [msg for msg in self.message_history if msg.context_id == context_id]
        return self.message_history
    
    def clear_message_history(self):
        """清除消息历史"""
        self.message_history.clear()
        logger.info("Message history cleared")
