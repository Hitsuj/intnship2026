from langchain_core.tools import tool
import json
import os


@tool
def query_alarm(service_name: str) -> str:
    """
    查询指定服务的告警信息。
    输入：服务名称，例如 payment-api
    输出：告警名称、级别、状态、触发时间
    """
    data_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "data", "alarms.json"
    )

    try:
        with open(data_path, "r", encoding="utf-8") as f:
            alarms = json.load(f)

        if service_name not in alarms:
            return f"未找到 '{service_name}' 的告警信息"

        info = alarms[service_name]
        return (
            f"告警名称：{info.get('alarm_name')}\n"
            f"告警级别：{info.get('severity')}\n"
            f"当前状态：{info.get('status')}\n"
            f"触发时间：{info.get('fired_at', '未知')}\n"
            f"告警描述：{info.get('description', '无')}"
        )
    except FileNotFoundError:
        return "错误：告警数据文件不存在"
    except json.JSONDecodeError:
        return "错误：告警数据文件格式错误"
    except Exception as e:
        return f"查询告警时出错：{str(e)}"
