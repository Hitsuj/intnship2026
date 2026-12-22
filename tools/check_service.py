from langchain_core.tools import tool
import json
import os
import os.path as path


@tool
def check_service(service_name: str) -> str:
    """
    查询指定服务的运行状态。
    输入：服务名称，例如 payment-api、nginx、mysql
    输出：服务运行状态和简要说明
    """
    data_path = path.join(path.dirname(path.dirname(__file__)), "data", "services.json")
    try:
        with open(data_path, "r", encoding="utf-8") as f:
            services_data = json.load(f)
        if service_name not in services_data:
            return f"服务 {service_name} 数据不存在。"
        info = services_data[service_name]
        # 逐行拼接，避免三引号把源码缩进带进工具返回值
        return (
            f"服务名称：{service_name}\n"
            f"运行状态：{info.get('status', '未知')}\n"
            f"主机地址：{info.get('host', '未知')}\n"
            f"端口：{info.get('port', '未知')}\n"
            f"最近错误：{info.get('last_error', '无')}"
        )
    except FileNotFoundError:
        return f"服务数据文件 {data_path} 不存在。"
    except json.JSONDecodeError:
        return f"服务数据文件 {data_path} 格式错误，无法解析为 JSON。"
    except Exception as e:
        return f"查询服务状态时出错：{str(e)}"
