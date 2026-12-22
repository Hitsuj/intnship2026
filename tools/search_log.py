from langchain_core.tools import tool
import os


@tool
def search_log(keyword: str) -> str:
    """
    Search logs by keyword.
    Input: keyword, e.g. timeout, payment-api, database, ERROR
    Output: matching log lines
    """
    logs_dir = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "data", "logs"
    )

    results = []

    try:
        if not os.path.isdir(logs_dir):
            return "Error: log directory does not exist"

        for log_file in sorted(os.listdir(logs_dir)):
            if log_file.endswith(".log"):
                filepath = os.path.join(logs_dir, log_file)
                with open(filepath, "r", encoding="utf-8") as f:
                    for line in f:
                        if keyword.lower() in line.lower():
                            results.append(f"[{log_file}] {line.strip()}")

        if not results:
            return f"No log records found containing '{keyword}'"

        return "\n".join(results[:20])
    except Exception as e:
        return f"Error while searching logs: {str(e)}"
