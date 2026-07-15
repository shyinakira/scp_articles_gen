from mcp.client.session import ClientSession
from langchain_core.tools import StructuredTool
from pydantic import create_model

def create_langchain_tools(session: ClientSession, mcp_tools_list):
    langchain_tools = []
    for tool in mcp_tools_list.tools:
        schema = tool.inputSchema or {"type": "object", "properties": {}}
        properties = schema.get("properties", {})
        
        fields = {}
        for field_name, field_info in properties.items():
            json_type = field_info.get("type", "string")
            python_type = str if json_type == "string" else (int if json_type == "integer" else float)
            
            if field_name in schema.get("required", []):
                fields[field_name] = (python_type, ...)
            else:
                fields[field_name] = (python_type, None)

        dynamic_model = create_model(f"{tool.name}Schema", **fields)
        async def run_tool(name=tool.name, session=session, **kwargs):
             return await session.call_tool(name, arguments=kwargs)
        
        langchain_tools.append(StructuredTool(
            name=tool.name,
            description=tool.description or "",
            func=lambda *args, **kwargs: "Синхронный вызов не поддерживается",
            coroutine=run_tool,
            args_schema=dynamic_model
        ))
    return langchain_tools
