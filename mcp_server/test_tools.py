import asyncio
from mcp.client.session import ClientSession
from tool_mapper import create_langchain_tools
from mcp.client.stdio import stdio_client, StdioServerParameters

async def test_tool():
    server_params = StdioServerParameters(command="python", args=["mcp_server/mcp_tools.py"])

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools_list = await session.list_tools()

            tools = create_langchain_tools(session, tools_list)
            print(f"Доступные инструменты: {[t.name for t in tools]}")
            tool_create_name = "create_new_personell_character"
            args = {
                "personnel_id": "dr_dr",
                "personnel_name": "Тест",
                "role_class": "Personnel",
                "description": "Тест",
            }
            print(f"\nВызов {tool_create_name}...")
            result = await session.call_tool(tool_create_name, arguments=args)
            print(f"Результат: {result}")


            tool_read_name = "read_list_all_entities"

            print(f"\nВызов {tool_read_name}...")
            result = await session.call_tool(tool_read_name)

            print(f"Результат: {result}")

if __name__ == "__main__":
    asyncio.run(test_tool())
