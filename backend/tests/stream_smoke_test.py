import asyncio

from app.schemas.chat import ChatRequest
from app.services.chat_service import chat_service


async def main() -> None:
    request = ChatRequest(message='hi', conversation_id='stream-test')
    counter = 0
    async for chunk in chat_service.chat_stream(request):
        print(chunk.strip())
        counter += 1
        if counter >= 2:
            break


if __name__ == '__main__':
    asyncio.run(main())
