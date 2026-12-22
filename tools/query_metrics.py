from langchain_core.tools import tool
import json
import os


@tool
def query_metrics(service_name: str) -> str:
    """
    查询指定服务或主机的性能指标。
    输入：服务名称或主机标识，例如 payment-api
    输出：CPU、内存、磁盘、延迟等指标数据
    """
    data_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "data", "metrics.json"
    )

    try:
        with open(data_path, "r", encoding="utf-8") as f:
            metrics = json.load(f)

        if service_name not in metrics:
            return f"未找到 '{service_name}' 的指标数据"

        info = metrics[service_name]
        lines = [f"指标数据 - {service_name}:"]
        for key, value in info.items():
            lines.append(f"  {key}: {value}")

        return "\n".join(lines)
    except FileNotFoundError:
        return "错误：指标数据文件不存在"
    except json.JSONDecodeError:
        return "错误：指标数据文件格式错误"
    except Exception as e:
        return f"查询指标时出错：{str(e)}"
