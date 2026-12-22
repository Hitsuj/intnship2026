from datetime import datetime


def generate_report(user_query: str, agent_answer: str | None,
                    intermediate_steps: list) -> str:
    """
    根据 Agent 分析结果生成结构化 Markdown 故障报告。

    参数:
        user_query: 用户原始问题
        agent_answer: Agent 最终回答
        intermediate_steps: 工具调用中间步骤列表

    返回:
        完整的 Markdown 格式故障报告
    """
    tools_section = ""
    evidence_section = ""
    if intermediate_steps:
        for i, (action, observation) in enumerate(intermediate_steps, 1):
            tool_name = getattr(action, "tool", "unknown")
            tool_input = getattr(action, "tool_input", "")
            obs_text = str(observation).strip()

            tools_section += f"{i}. **工具名称**: {tool_name}\n"
            tools_section += f"   - **输入参数**: {tool_input}\n"
            tools_section += f"   - **返回内容预览**: {obs_text[:200]}\n\n"

            evidence_section += f"- **{tool_name}**: {obs_text[:150]}\n"

    # 故障摘要取回答首行（去掉开头空行，避免摘要为空）
    if agent_answer:
        summary = agent_answer.strip().splitlines()[0]
    else:
        summary = "N/A"

    # 模板不能有缩进：Markdown 里 4 个空格会被渲染成代码块；
    # 标题与内容也要分行，否则会被当成标题文字的一部分
    return f"""# 智能运维故障分析报告

## 一、故障摘要
{summary}

## 二、用户问题
{user_query}

## 三、调用工具
{tools_section if tools_section else "无工具调用记录"}

## 四、关键证据
{evidence_section if evidence_section else "无"}

## 五、根因分析
{agent_answer}

## 六、处理建议
详见根因分析部分。

## 七、后续观察项
- 持续监控相关指标
- 验证处理措施效果
- 更新运维知识库

## 八、报告生成时间
{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""
