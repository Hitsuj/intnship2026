from datetime import datetime


def generate_report(user_query: str, agent_answer: str | None,
                    intermediate_steps: list) -> str:
    """
    Build a structured Markdown failure report from the agent's result.

    Args:
        user_query: the user's original question
        agent_answer: the agent's final answer
        intermediate_steps: list of intermediate tool-call steps

    Returns:
        The complete Markdown failure report
    """
    tools_section = ""
    evidence_section = ""
    if intermediate_steps:
        for i, (action, observation) in enumerate(intermediate_steps, 1):
            tool_name = getattr(action, "tool", "unknown")
            tool_input = getattr(action, "tool_input", "")
            obs_text = str(observation).strip()

            tools_section += f"{i}. **Tool**: {tool_name}\n"
            tools_section += f"   - **Input**: {tool_input}\n"
            tools_section += f"   - **Result preview**: {obs_text[:200]}\n\n"

            evidence_section += f"- **{tool_name}**: {obs_text[:150]}\n"

    # The failure summary is the first line of the answer (skip leading blank lines
    # so the summary is never empty)
    if agent_answer:
        summary = agent_answer.strip().splitlines()[0]
    else:
        summary = "N/A"

    # Do not indent the template: 4 leading spaces render as a code block in Markdown;
    # headings and content must also be on separate lines, or they merge into one heading
    return f"""# AI Ops Failure Analysis Report

## 1. Failure Summary
{summary}

## 2. User Question
{user_query}

## 3. Tools Called
{tools_section if tools_section else "No tool calls recorded"}

## 4. Key Evidence
{evidence_section if evidence_section else "None"}

## 5. Root Cause Analysis
{agent_answer}

## 6. Recommended Actions
See the Root Cause Analysis section.

## 7. Follow-up Checks
- Keep monitoring the related metrics
- Verify the effect of remediation actions
- Update the operations knowledge base

## 8. Report Generated At
{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""
