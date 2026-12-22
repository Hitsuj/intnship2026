import streamlit as st
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from agent.ops_agent import build_agent
from agent.report_chain import generate_report

st.set_page_config(page_title="智能运维助手", layout="wide")

st.title("🔧 智能运维助手")
st.markdown("基于 LangChain Agent 的故障诊断与根因分析系统")

# ---- 侧边栏 ----
with st.sidebar:
    st.header("📋 系统信息")
    st.markdown("**可用工具:**")
    st.markdown("- `check_service`: 服务状态查询")
    st.markdown("- `search_log`: 日志检索")
    st.markdown("- `query_metrics`: 指标查询")
    st.markdown("- `query_alarm`: 告警查询")
    st.markdown("- `check_connectivity`: 网络连通性诊断")

    st.divider()

    if st.button("🔄 重置对话"):
        st.session_state.messages = []
        st.session_state.report_generated = False
        st.session_state.latest_report = ""
        st.session_state.last_answer = None
        st.rerun()

    st.divider()
    st.caption("LangChain + Streamlit + Ollama")

# ---- 主区域 ----
if "messages" not in st.session_state:
    st.session_state.messages = []
if "report_generated" not in st.session_state:
    st.session_state.report_generated = False
if "latest_report" not in st.session_state:
    st.session_state.latest_report = ""

# 聊天记录展示
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 用户输入
if prompt := st.chat_input("请输入运维问题"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Agent 分析中..."):
            try:
                agent = build_agent()
                invoking = agent.invoke({"input": prompt})
                print(list(invoking.keys()))
                for k,v in invoking.items():
                     print(f"查看类型和前部分内容{k}: {type(v).__name__}, {repr(v)[:80]}")
                answer = invoking.get("output")
                steps = invoking.get("intermediate_steps")
                if steps and len(steps) > 0:
                    st.json(steps, expanded=True)
                
                st.markdown(answer)

                if steps: 
                    with st.expander(" 查看 Agent 工具调用过程"): 
                        for i, (action, obs) in enumerate(steps, 1): 
                            tool_name = getattr(action, "tool", "unknown") 
                            tool_input = getattr(action, "tool_input", "") 
                            st.markdown(f"### 工具调用 {i}: `{tool_name}`") 
                            st.markdown(f"**输入:** `{tool_input}`") 
                            st.markdown(f"**返回:**\n```\n{obs}\n```") 
                            st.divider()

                st.session_state.messages.append(
                    {"role": "assistant", "content": answer}
                )

                # 保存本轮结果：st.chat_input 是触发型组件，提交后值会被清空，
                # 报告按钮触发的重跑里 prompt 为 None，只能从 session_state 取数据
                st.session_state.last_prompt = prompt
                st.session_state.last_answer = answer
                st.session_state.last_steps = steps or []

            except Exception as e:
                print(f"异常：{str(e)}")
                st.error(f"Agent 执行出错: {e}")
                st.info("请检查 LLM 配置和网络连接")

# ---- 故障报告区 ----
# 必须放在 if prompt 块之外：点击按钮触发的重跑里 chat_input 返回 None，
# 若按钮在块内则根本不会被渲染，点击事件也就不会生效
if st.session_state.get("last_answer"):
    col1, col2 = st.columns([1, 3])
    with col1:
        if st.button("生成故障报告"):
            report = generate_report(
                st.session_state.last_prompt,
                st.session_state.last_answer,
                st.session_state.last_steps,
            )
            os.makedirs("output", exist_ok=True)
            report_path = "output/report.md"
            with open(report_path, "w", encoding="utf-8") as file:
                file.write(report)
            st.session_state.report_generated = True
            st.session_state.latest_report = report
            st.success(f"报告已保存到 `{report_path}`")

    if st.session_state.get("report_generated"):
        with st.expander("查看故障报告"):
            st.markdown(st.session_state.get("latest_report", ""))
