import streamlit as st
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from agent.ops_agent import build_agent
from agent.report_chain import generate_report

st.set_page_config(page_title="AI Ops Assistant", layout="wide")

st.title("🔧 AI Ops Assistant")
st.markdown("Failure diagnosis and root cause analysis powered by a LangChain Agent")

# ---- Sidebar ----
with st.sidebar:
    st.header("📋 System Info")
    st.markdown("**Available Tools:**")
    st.markdown("- `check_service`: Service status lookup")
    st.markdown("- `search_log`: Log search")
    st.markdown("- `query_metrics`: Metrics query")
    st.markdown("- `query_alarm`: Alarm query")
    st.markdown("- `check_connectivity`: Network connectivity diagnostics")

    st.divider()

    if st.button("🔄 Reset Conversation"):
        st.session_state.messages = []
        st.session_state.report_generated = False
        st.session_state.latest_report = ""
        st.session_state.last_answer = None
        st.rerun()

    st.divider()
    st.caption("LangChain + Streamlit + Ollama")

# ---- Main area ----
if "messages" not in st.session_state:
    st.session_state.messages = []
if "report_generated" not in st.session_state:
    st.session_state.report_generated = False
if "latest_report" not in st.session_state:
    st.session_state.latest_report = ""

# Chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# User input
if prompt := st.chat_input("Enter your operations question"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Agent is analyzing..."):
            try:
                agent = build_agent()
                invoking = agent.invoke({"input": prompt})
                print(list(invoking.keys()))
                for k, v in invoking.items():
                    print(f"Field type and preview {k}: {type(v).__name__}, {repr(v)[:80]}")
                answer = invoking.get("output")
                steps = invoking.get("intermediate_steps")
                if steps and len(steps) > 0:
                    st.json(steps, expanded=True)

                st.markdown(answer)

                if steps:
                    with st.expander("View Agent Tool-Call Trace"):
                        for i, (action, obs) in enumerate(steps, 1):
                            tool_name = getattr(action, "tool", "unknown")
                            tool_input = getattr(action, "tool_input", "")
                            st.markdown(f"### Tool Call {i}: `{tool_name}`")
                            st.markdown(f"**Input:** `{tool_input}`")
                            st.markdown(f"**Output:**\n```\n{obs}\n```")
                            st.divider()

                st.session_state.messages.append(
                    {"role": "assistant", "content": answer}
                )

                # Save this round's result: st.chat_input is an event-style widget whose
                # value is cleared after submission; on the rerun triggered by the report
                # button the prompt is None, so the data must come from session_state
                st.session_state.last_prompt = prompt
                st.session_state.last_answer = answer
                st.session_state.last_steps = steps or []

            except Exception as e:
                print(f"Exception: {str(e)}")
                st.error(f"Agent execution failed: {e}")
                st.info("Please check the LLM configuration and network connectivity")

# ---- Failure report area ----
# This must stay outside the `if prompt` block: on the rerun triggered by clicking the
# button, chat_input returns None, so a button inside the block would never be rendered
# and its click event would never fire
if st.session_state.get("last_answer"):
    col1, col2 = st.columns([1, 3])
    with col1:
        if st.button("Generate Failure Report"):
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
            st.success(f"Report saved to `{report_path}`")

    if st.session_state.get("report_generated"):
        with st.expander("View Failure Report"):
            st.markdown(st.session_state.get("latest_report", ""))
