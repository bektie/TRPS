import asyncio,json,logging
from dataclasses import asdict
class NullPublisher:
    async def publish(self,event): pass
class RabbitPublisher:
    def __init__(self,url): self.url=url
    async def publish(self,event):
        import aio_pika
        try:
            async with asyncio.timeout(3):
                conn=await aio_pika.connect(self.url,timeout=2)
                async with conn:
                    ch=await conn.channel(publisher_confirms=True)
                    ex=await ch.declare_exchange('access.events',aio_pika.ExchangeType.TOPIC,durable=True)
                    for qname in ('access.notifications','access.cache'):
                        q=await ch.declare_queue(qname,durable=True); await q.bind(ex,'access.recorded')
                    await ex.publish(aio_pika.Message(json.dumps(asdict(event),default=str).encode(),message_id=event.id,delivery_mode=aio_pika.DeliveryMode.PERSISTENT),routing_key='access.recorded')
        except Exception: logging.getLogger(__name__).warning('event_publish_failed event_id=%s',event.id)
class CachedReport:
    def __init__(self,repo,url,ttl): self.repo,self.url,self.ttl=repo,url,ttl
    async def get(self,day):
        from redis.asyncio import Redis
        key='report:'+day.isoformat(); client=Redis.from_url(self.url,socket_timeout=.5,socket_connect_timeout=.5)
        try:
            try:
                data=await client.get(key)
                if data: return json.loads(data)
            except Exception: pass
            result=await self.repo.report(day)
            try: await client.set(key,json.dumps(result),ex=self.ttl)
            except Exception: pass
            return result
        finally: await client.aclose()
