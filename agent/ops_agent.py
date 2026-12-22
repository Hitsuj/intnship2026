from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate

from agent.llm import build_llm
from agent.prompt import SYSTEM_PROMPT
from tools.check_service import check_service
from tools.search_log import search_log
from tools.query_metrics import query_metrics
from tools.query_alarm import query_alarm
from tools.check_connectivity import check_connectivity

def build_agent():
    """Build and return the LangChain AgentExecutor."""
    llm = build_llm()

    tools = [
        check_service,
        search_log,
        query_metrics,
        query_alarm,
        check_connectivity
    ]

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            ("human", "{input}"),
            ("placeholder", "{agent_scratchpad}"),
        ]
    )

    agent = create_tool_calling_agent(
        llm=llm,
        tools=tools,
        prompt=prompt
    )
    executor = AgentExecutor(
        agent=agent,
        tools=tools,
        return_intermediate_steps=True,
        verbose=True,
    )
    return executor
