"""
Redis连接工具

提供Redis连接管理，支持缓存、消息队列等功能。
使用连接池管理Redis连接，提高性能。
"""
import redis
from redis import ConnectionPool
from typing import Optional, Any, List, Union
import json
import logging

from config import settings

logger = logging.getLogger(__name__)


class RedisClient:
    """
    Redis客户端封装
    
    使用单例模式确保全局只有一个Redis连接池。
    提供常用的Redis操作方法。
    
    Example:
        from utils.redis_client import redis_client
        
        # 字符串操作
        redis_client.set("key", "value", ex=3600)
        value = redis_client.get("key")
        
        # JSON操作
        redis_client.set_json("user:1", {"name": "张三", "age": 25})
        user = redis_client.get_json("user:1")
        
        # 缓存装饰器
        @redis_client.cache(key="my_data", ttl=300)
        def get_data():
            return expensive_operation()
    """
    
    _instance: Optional['RedisClient'] = None
    _pool: Optional[ConnectionPool] = None
    _client: Optional[redis.Redis] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._pool is None:
            # 创建连接池
            self._pool = ConnectionPool(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                db=settings.REDIS_DB,
                password=settings.REDIS_PASSWORD,
                decode_responses=True,
                max_connections=50,          # 最大连接数
                socket_timeout=5,            # 套接字超时(秒)
                socket_connect_timeout=5,    # 连接超时(秒)
                retry_on_timeout=True        # 超时重试
            )
            self._client = redis.Redis(connection_pool=self._pool)
            logger.info(f"Redis connection pool created: {settings.REDIS_HOST}:{settings.REDIS_PORT}")
    
    @property
    def client(self) -> redis.Redis:
        """获取Redis客户端"""
        return self._client
    
    # ============== 连接检查 ==============
    
    def ping(self) -> bool:
        """
        检查Redis连接是否正常
        
        Returns:
            bool: 连接是否正常
        """
        try:
            return self._client.ping()
        except Exception as e:
            logger.error(f"Redis ping failed: {e}")
            return False
    
    def check_connection(self) -> bool:
        """
        检查Redis连接状态
        
        Returns:
            bool: 连接是否正常
        """
        try:
            self._client.ping()
            logger.info("Redis connection successful")
            return True
        except Exception as e:
            logger.error(f"Redis connection failed: {e}")
            return False
    
    # ============== 字符串操作 ==============
    
    def get(self, key: str) -> Optional[str]:
        """
        获取字符串值
        
        Args:
            key: 键名
            
        Returns:
            Optional[str]: 值，不存在返回None
        """
        try:
            return self._client.get(key)
        except Exception as e:
            logger.error(f"Redis get error: {e}")
            return None
    
    def set(
        self,
        key: str,
        value: str,
        ex: Optional[int] = None,
        px: Optional[int] = None,
        nx: bool = False,
        xx: bool = False
    ) -> bool:
        """
        设置字符串值
        
        Args:
            key: 键名
            value: 值
            ex: 过期时间(秒)
            px: 过期时间(毫秒)
            nx: 仅当键不存在时设置
            xx: 仅当键存在时设置
            
        Returns:
            bool: 是否设置成功
        """
        try:
            return self._client.set(key, value, ex=ex, px=px, nx=nx, xx=xx)
        except Exception as e:
            logger.error(f"Redis set error: {e}")
            return False
    
    def setex(self, key: str, seconds: int, value: str) -> bool:
        """
        设置带过期时间的字符串值
        
        Args:
            key: 键名
            seconds: 过期时间(秒)
            value: 值
            
        Returns:
            bool: 是否设置成功
        """
        try:
            return self._client.setex(key, seconds, value)
        except Exception as e:
            logger.error(f"Redis setex error: {e}")
            return False
    
    def incr(self, key: str, amount: int = 1) -> Optional[int]:
        """
        递增整数值
        
        Args:
            key: 键名
            amount: 递增量
            
        Returns:
            Optional[int]: 递增后的值
        """
        try:
            return self._client.incr(key, amount)
        except Exception as e:
            logger.error(f"Redis incr error: {e}")
            return None
    
    def decr(self, key: str, amount: int = 1) -> Optional[int]:
        """
        递减整数值
        
        Args:
            key: 键名
            amount: 递减量
            
        Returns:
            Optional[int]: 递减后的值
        """
        try:
            return self._client.decr(key, amount)
        except Exception as e:
            logger.error(f"Redis decr error: {e}")
            return None
    
    # ============== JSON操作 ==============
    
    def get_json(self, key: str) -> Optional[Any]:
        """
        获取JSON值
        
        Args:
            key: 键名
            
        Returns:
            Optional[Any]: 解析后的JSON对象
        """
        try:
            value = self._client.get(key)
            if value:
                return json.loads(value)
            return None
        except json.JSONDecodeError as e:
            logger.error(f"Redis JSON decode error: {e}")
            return None
        except Exception as e:
            logger.error(f"Redis get_json error: {e}")
            return None
    
    def set_json(
        self,
        key: str,
        value: Any,
        ex: Optional[int] = None
    ) -> bool:
        """
        设置JSON值
        
        Args:
            key: 键名
            value: 要序列化的对象
            ex: 过期时间(秒)
            
        Returns:
            bool: 是否设置成功
        """
        try:
            json_str = json.dumps(value, ensure_ascii=False, default=str)
            return self._client.set(key, json_str, ex=ex)
        except Exception as e:
            logger.error(f"Redis set_json error: {e}")
            return False
    
    # ============== 键操作 ==============
    
    def delete(self, *keys: str) -> int:
        """
        删除一个或多个键
        
        Args:
            keys: 要删除的键名
            
        Returns:
            int: 删除的键数量
        """
        try:
            return self._client.delete(*keys)
        except Exception as e:
            logger.error(f"Redis delete error: {e}")
            return 0
    
    def exists(self, *keys: str) -> int:
        """
        检查键是否存在
        
        Args:
            keys: 要检查的键名
            
        Returns:
            int: 存在的键数量
        """
        try:
            return self._client.exists(*keys)
        except Exception as e:
            logger.error(f"Redis exists error: {e}")
            return 0
    
    def expire(self, key: str, seconds: int) -> bool:
        """
        设置键的过期时间
        
        Args:
            key: 键名
            seconds: 过期时间(秒)
            
        Returns:
            bool: 是否设置成功
        """
        try:
            return self._client.expire(key, seconds)
        except Exception as e:
            logger.error(f"Redis expire error: {e}")
            return False
    
    def ttl(self, key: str) -> int:
        """
        获取键的剩余过期时间
        
        Args:
            key: 键名
            
        Returns:
            int: 剩余秒数，-1表示永不过期，-2表示键不存在
        """
        try:
            return self._client.ttl(key)
        except Exception as e:
            logger.error(f"Redis ttl error: {e}")
            return -2
    
    def keys(self, pattern: str = "*") -> List[str]:
        """
        获取匹配模式的所有键
        
        Args:
            pattern: 匹配模式
            
        Returns:
            List[str]: 匹配的键列表
        """
        try:
            return self._client.keys(pattern)
        except Exception as e:
            logger.error(f"Redis keys error: {e}")
            return []
    
    # ============== 列表操作 ==============
    
    def lpush(self, key: str, *values: str) -> int:
        """
        列表左侧插入
        
        Args:
            key: 键名
            values: 要插入的值
            
        Returns:
            int: 列表长度
        """
        try:
            return self._client.lpush(key, *values)
        except Exception as e:
            logger.error(f"Redis lpush error: {e}")
            return 0
    
    def rpush(self, key: str, *values: str) -> int:
        """
        列表右侧插入
        
        Args:
            key: 键名
            values: 要插入的值
            
        Returns:
            int: 列表长度
        """
        try:
            return self._client.rpush(key, *values)
        except Exception as e:
            logger.error(f"Redis rpush error: {e}")
            return 0
    
    def lpop(self, key: str) -> Optional[str]:
        """
        列表左侧弹出
        
        Args:
            key: 键名
            
        Returns:
            Optional[str]: 弹出的值
        """
        try:
            return self._client.lpop(key)
        except Exception as e:
            logger.error(f"Redis lpop error: {e}")
            return None
    
    def rpop(self, key: str) -> Optional[str]:
        """
        列表右侧弹出
        
        Args:
            key: 键名
            
        Returns:
            Optional[str]: 弹出的值
        """
        try:
            return self._client.rpop(key)
        except Exception as e:
            logger.error(f"Redis rpop error: {e}")
            return None
    
    def lrange(self, key: str, start: int, end: int) -> List[str]:
        """
        获取列表范围
        
        Args:
            key: 键名
            start: 起始索引
            end: 结束索引
            
        Returns:
            List[str]: 列表元素
        """
        try:
            return self._client.lrange(key, start, end)
        except Exception as e:
            logger.error(f"Redis lrange error: {e}")
            return []
    
    def llen(self, key: str) -> int:
        """
        获取列表长度
        
        Args:
            key: 键名
            
        Returns:
            int: 列表长度
        """
        try:
            return self._client.llen(key)
        except Exception as e:
            logger.error(f"Redis llen error: {e}")
            return 0
    
    # ============== 哈希操作 ==============
    
    def hget(self, name: str, key: str) -> Optional[str]:
        """
        获取哈希字段值
        
        Args:
            name: 哈希名
            key: 字段名
            
        Returns:
            Optional[str]: 字段值
        """
        try:
            return self._client.hget(name, key)
        except Exception as e:
            logger.error(f"Redis hget error: {e}")
            return None
    
    def hset(self, name: str, key: str = None, value: str = None, mapping: dict = None) -> int:
        """
        设置哈希字段值
        
        Args:
            name: 哈希名
            key: 字段名
            value: 字段值
            mapping: 字段映射字典
            
        Returns:
            int: 新增字段数量
        """
        try:
            if mapping:
                return self._client.hset(name, mapping=mapping)
            return self._client.hset(name, key, value)
        except Exception as e:
            logger.error(f"Redis hset error: {e}")
            return 0
    
    def hgetall(self, name: str) -> dict:
        """
        获取哈希所有字段
        
        Args:
            name: 哈希名
            
        Returns:
            dict: 字段字典
        """
        try:
            return self._client.hgetall(name)
        except Exception as e:
            logger.error(f"Redis hgetall error: {e}")
            return {}
    
    def hdel(self, name: str, *keys: str) -> int:
        """
        删除哈希字段
        
        Args:
            name: 哈希名
            keys: 要删除的字段名
            
        Returns:
            int: 删除的字段数量
        """
        try:
            return self._client.hdel(name, *keys)
        except Exception as e:
            logger.error(f"Redis hdel error: {e}")
            return 0
    
    # ============== 发布订阅 ==============
    
    def publish(self, channel: str, message: Union[str, dict]) -> int:
        """
        发布消息
        
        Args:
            channel: 频道名
            message: 消息内容(字符串或字典)
            
        Returns:
            int: 接收消息的订阅者数量
        """
        try:
            if isinstance(message, dict):
                message = json.dumps(message, ensure_ascii=False, default=str)
            return self._client.publish(channel, message)
        except Exception as e:
            logger.error(f"Redis publish error: {e}")
            return 0
    
    def subscribe(self, *channels: str):
        """
        订阅频道
        
        Args:
            channels: 频道名列表
            
        Returns:
            PubSub: 订阅对象
        """
        try:
            pubsub = self._client.pubsub()
            pubsub.subscribe(*channels)
            return pubsub
        except Exception as e:
            logger.error(f"Redis subscribe error: {e}")
            return None
    
    # ============== 缓存装饰器 ==============
    
    def cache(self, key: str, ttl: int = 300):
        """
        缓存装饰器
        
        Args:
            key: 缓存键名
            ttl: 过期时间(秒)，默认5分钟
            
        Returns:
            装饰器函数
            
        Example:
            @redis_client.cache(key="user_list", ttl=600)
            def get_users():
                return db.query(User).all()
        """
        def decorator(func):
            def wrapper(*args, **kwargs):
                # 尝试从缓存获取
                cached = self.get_json(key)
                if cached is not None:
                    return cached
                
                # 执行函数并缓存结果
                result = func(*args, **kwargs)
                self.set_json(key, result, ex=ttl)
                return result
            return wrapper
        return decorator
    
    # ============== 清理操作 ==============
    
    def flushdb(self) -> bool:
        """
        清空当前数据库
        
        警告：此操作会删除所有数据，仅用于测试环境
        
        Returns:
            bool: 是否成功
        """
        try:
            self._client.flushdb()
            logger.warning("Redis database flushed")
            return True
        except Exception as e:
            logger.error(f"Redis flushdb error: {e}")
            return False
    
    def close(self):
        """关闭连接池"""
        if self._pool:
            self._pool.disconnect()
            logger.info("Redis connection pool closed")


# 全局Redis客户端实例
redis_client = RedisClient()
