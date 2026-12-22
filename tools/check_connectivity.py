from langchain_core.tools import tool
import json
import os


def check_connectivity_json(target: str) -> dict:
    """
    将连通性检查结果以 JSON dict 返回，方便自动评分。

    参数:
        target: 目标主机，格式为 IP 或 IP:端口

    返回:
        dict，包含 target、ip、port、ping、port_status、conclusion 字段
    """
    data_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "data", "connectivity.json"
    )

    try:
        with open(data_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        if ":" in target:
            # 只切一次，避免 IPv6 地址或多个冒号导致解包失败
            ip, port = target.split(":", 1)
        else:
            ip, port = target, ""
        # 未指定端口时 port_status 为 none，而不是 unknown
        port_status = "none" if not port else "unknown"
        ping_status = "unknown"
        conclusion = "unknown"
        if ip in data:
            ping_status = data[ip].get("ping") or "unknown"
            if port:
                port_status = data[ip].get(f"port_{port}", "unknown")
            if ping_status == "failed":
                conclusion = "host_unreachable"
            elif port and port_status == "closed":
                conclusion = "port_closed"
            elif ping_status == "success" and (not port or port_status == "open"):
                conclusion = "network_ok"
            else:
                conclusion = "unknown"

        return {
            "target": target,
            "ip": ip,
            "port": port,
            "ping": ping_status,
            "port_status": port_status,
            "conclusion": conclusion
        }

    except Exception:
        return {
            "target": target,
            "ip": "",
            "port": "",
            "ping": "unknown",
            "port_status": "unknown",
            "conclusion": "unknown"
        }


@tool
def check_connectivity(target: str) -> str:
    """
    检查目标主机的网络连通性和端口状态。
    输入格式：IP 或 IP:端口。
    当日志或服务错误中出现 connection timeout、no route to host、
    connection refused、port closed 时必须调用此工具。
    """
    return json.dumps(check_connectivity_json(target), ensure_ascii=False, indent=2)
