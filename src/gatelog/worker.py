import asyncio,json,logging,random,smtplib
from email.message import EmailMessage
from uuid import uuid4
from datetime import datetime,timezone
from gatelog.config import Settings
async def main():
    import aio_pika
    from redis.asyncio import Redis
    s=Settings(); cache=Redis.from_url(s.cache_url,socket_timeout=2,socket_connect_timeout=2)
    connection=await aio_pika.connect_robust(s.broker_url)
    def send(event):
        message=EmailMessage(); message['From']='gatelog@example.invalid'; message['To']=s.notify_to; message['Subject']='Access denied'; message.set_content('Event: '+event['id']+'; reason: '+event['reason'])
        with smtplib.SMTP(s.smtp_host,1025,timeout=5) as smtp: smtp.send_message(message)
    async with connection:
        channel=await connection.channel(publisher_confirms=True); await channel.set_qos(prefetch_count=4)
        exchange=await channel.declare_exchange('access.events',aio_pika.ExchangeType.TOPIC,durable=True)
        async def setup(name,notification):
            queue=await channel.declare_queue(name,durable=True); await queue.bind(exchange,'access.recorded')
            await channel.declare_queue(name+'.dlq',durable=True)
            async def handler(message):
                key=None; owner=None; attempt=int((message.headers or {}).get('attempt',1)); error=None; permanent=False
                try:
                    event=json.loads(message.body); event_id=event['id']; day=datetime.fromisoformat(event['occurred_at']).astimezone(timezone.utc).date().isoformat()
                    if message.routing_key not in ('access.recorded',name): await message.ack(); return
                    if notification:
                        if not event['allowed']:
                            key='processed:'+event_id; owner=str(uuid4())
                            if not await cache.set(key,owner,nx=True,ex=60):
                                if await cache.get(key)==b'done': await message.ack(); return
                                await asyncio.sleep(60); await message.nack(requeue=True); return
                            await asyncio.wait_for(asyncio.to_thread(send,event),timeout=15)
                            await cache.eval("if redis.call('GET',KEYS[1])==ARGV[1] then return redis.call('SET',KEYS[1],'done','EX',86400) end",1,key,owner)
                    else: await cache.delete('report:'+day)
                    await message.ack(); return
                except (ValueError,KeyError,TypeError) as exc: error=exc; permanent=True
                except Exception as exc: error=exc
                if key and owner:
                    try: await cache.eval("if redis.call('GET',KEYS[1])==ARGV[1] then return redis.call('DEL',KEYS[1]) end",1,key,owner)
                    except Exception: pass
                target=name+'.dlq' if permanent or attempt>=3 else name
                if target==name: await asyncio.sleep(random.uniform(0,2**(attempt-1)))
                try:
                    await channel.default_exchange.publish(aio_pika.Message(message.body,message_id=message.message_id,delivery_mode=aio_pika.DeliveryMode.PERSISTENT,headers={'attempt':attempt+1,'error':type(error).__name__,'failed_at':datetime.now(timezone.utc).isoformat()}),routing_key=target)
                    await message.ack()
                except Exception: await message.nack(requeue=True)
            await queue.consume(handler)
        await setup('access.notifications',True); await setup('access.cache',False)
        try: await asyncio.Future()
        finally: await cache.aclose()
if __name__=='__main__': asyncio.run(main())
