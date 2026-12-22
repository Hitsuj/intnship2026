from langchain_core.tools import tool
import os


@tool
def search_log(keyword: str) -> str:
    """
    根据关键字检索日志。
    输入：关键字，例如 timeout、payment-api、database、ERROR
    输出：匹配的关键日志行
    """
    logs_dir = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "data", "logs"
    )

    results = []

    try:
        if not os.path.isdir(logs_dir):
            return "错误：日志目录不存在"

        for log_file in sorted(os.listdir(logs_dir)):
            if log_file.endswith(".log"):
                filepath = os.path.join(logs_dir, log_file)
                with open(filepath, "r", encoding="utf-8") as f:
                    for line in f:
                        if keyword.lower() in line.lower():
                            results.append(f"[{log_file}] {line.strip()}")

        if not results:
            return f"未找到包含 '{keyword}' 的日志记录"

        return "\n".join(results[:20])
    except Exception as e:
        return f"检索日志时出错：{str(e)}"
