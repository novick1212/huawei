import asyncio

from langchain_mcp_adapters.client import MultiServerMCPClient

BOCHA_KEY = "根据要求修改"
AMAP_KEY = "根据要求修改"


class McpClient:
    def __init__(self):
        self.client = MultiServerMCPClient(
            {
                "bocha": {
                    "url": "根据要求修改",
                    "headers": {
                        "Authorization": f"Bearer {BOCHA_KEY}"
                    },
                    "transport": "sse"
                },
                "amap": {
                    "url": f"根据要求修改key={AMAP_KEY}",
                    "transport": "sse"
                },
                "travel_regulations": {
                    "url": "http://127.0.0.1:根据要求修改/sse",
                    "transport": "sse"
                }
            }
        )

    async def tools(self):
        return await self.client.get_tools()


if __name__ == "__main__":
    print(asyncio.run(McpClient().tools()))

