import asyncio
from mcp.client.session import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters
from langchain.agents import create_agent
from mcp_server.tool_mapper import create_langchain_tools
from llm.deepseek_flash_v4 import llm
import agents.writer
import agents.common
import agents.critic
import agents.archivist

MAX_ITERATIONS = 2

async def writing_cycle(writer_chain, critic_agent, article_section, initial_prompt, current_article, feedback: str | None = None):
    msg = f"Идея объекта: {initial_prompt}\n"
    if current_article:
        msg += f"\nУже написанные разделы:\n{current_article}\n"
    msg += f"\nНапиши раздел: {article_section}."
    if feedback:
        msg += f"\n\nКритик отклонил прошлый вариант. Рецензия:\n{feedback}\nИсправь раздел."

    writer_response = await writer_chain.ainvoke({"messages": [{"role": "user", "content": msg}]})
    writer_ans = agents.common.get_agent_response(writer_response)

    critic_msg = f"Оцени раздел '{article_section}'.\n\nТекст:\n{writer_ans}"
    critic_response = await critic_agent.ainvoke({"messages": [{"role": "user", "content": critic_msg}]})
    critic_ans = agents.common.get_agent_response(critic_response)
    
    return writer_ans, critic_ans

async def main():
    sections = ["Особые условия содержания", "Описание", "Дополнение"]
    server_params = StdioServerParameters(command="python", args=["mcp_server/mcp_tools.py"])

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools_list = await session.list_tools()

            langchain_tools = create_langchain_tools(session, tools_list)
            read_tools = [t for t in langchain_tools if t.name.startswith("read_")]

            writer_agent = create_agent(model=llm, system_prompt=agents.writer.system_prompt)
            critic_agent = create_agent(model=llm, tools=read_tools, system_prompt=agents.critic.system_prompt)
            archivist_agent = create_agent(
                            model=llm,
                            tools=langchain_tools,
                            system_prompt=agents.archivist.system_prompt
                        )

            initial_prompt = input("Введите запрос (какой SCP объект создать): ")

            new_scp_article = ""

            for section in sections:
                feedback = None
                print(f"\n=== Раздел: {section} ===")
                writer_ans, critic_ans = "", ""

                for attempt in range(MAX_ITERATIONS + 1):
                    print(f"--- Итерация {attempt + 1}/{MAX_ITERATIONS + 1} ---")

                    writer_ans, critic_ans = await writing_cycle(
                        writer_agent,
                        critic_agent,
                        section,
                        initial_prompt,
                        new_scp_article,
                        str(feedback),
                    )

                    print(f"\n[ПИСАТЕЛЬ]:\n{str((writer_ans or "")[:300])}...\n")
                    print(f"[КРИТИК]:\n{critic_ans}\n")

                    if str(critic_ans) == "OK" or len(str(critic_ans)) < 10:
                        break
                    else:
                        feedback = critic_ans

                new_scp_article += f"\n\n**{section}**\n{writer_ans}"

            print("\n=== ИТОГОВАЯ СТАТЬЯ ===")
            print(new_scp_article)

            print("\n=== АРХИВАРИУС: СОХРАНЕНИЕ В БАЗУ ДАННЫХ ===")
            archivist_msg = f"Статья полностью написана. Номер/Задумка: {initial_prompt}\n\nТекст статьи:\n{new_scp_article}\n\nПриступай к занесению данных в онтологию."
            
            archivist_response = await archivist_agent.ainvoke({"messages": [{"role": "user", "content": archivist_msg}]})
            archivist_ans = agents.common.get_agent_response(archivist_response)
            print(f"\n[ОТЧЕТ АРХИВАРИУСА]:\n{archivist_ans}")

            print("\n=== ОЦЕНКА КРТИТИКА ===")
            critic_response = await critic_agent.ainvoke({"messages": [{"role": "user", "content": f"Оценка\n\n{new_scp_article}"}]})
            critic_ans = agents.common.get_agent_response(critic_response)
            
            print(critic_ans)

if __name__ == "__main__":
    asyncio.run(main())
