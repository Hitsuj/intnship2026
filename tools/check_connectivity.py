from langchain_core.tools import tool
import json
import os


def check_connectivity_json(target: str) -> dict:
    """
    Return the connectivity check result as a JSON-serializable dict (convenient for automated scoring).

    Args:
        target: target host, format IP or IP:port

    Returns:
        dict with target, ip, port, ping, port_status, conclusion fields
    """
    data_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "data", "connectivity.json"
    )

    try:
        with open(data_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        if ":" in target:
            # Split only once so IPv6 addresses or multiple colons do not break unpacking
            ip, port = target.split(":", 1)
        else:
            ip, port = target, ""
        # Without an explicit port, port_status is "none" rather than "unknown"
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
    Check network connectivity and port status of a target host.
    Input format: IP or IP:port.
    Must be called when logs or service errors mention connection timeout,
    no route to host, connection refused, or port closed.
    """
    return json.dumps(check_connectivity_json(target), ensure_ascii=False, indent=2)
