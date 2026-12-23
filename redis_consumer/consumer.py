import redis
import settings
from datetime import timedelta

import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()
    ],
)
logger = logging.getLogger(__name__)


class RedisConsumer:

    def __init__(self, host, port):
        self.redis_client = redis.Redis(host=host, port=port, db=0)

    def save_result(self, task_id, result):
        """Сохранение результата выполнения задачи в Redis."""
        self.redis_client.set(task_id, result)
        self.redis_client.expire(task_id, time=timedelta(days=1))

    def get_result(self, task_id):
        """Получение результата из Redis по идентификатору задачи."""
        result = self.redis_client.get(task_id)
        if result:
            return result
        return None
