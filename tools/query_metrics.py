from langchain_core.tools import tool
import json
import os


@tool
def query_metrics(service_name: str) -> str:
    """
    Query performance metrics for a service or host.
    Input: service name or host identifier, e.g. payment-api
    Output: CPU, memory, disk, latency and other metrics
    """
    data_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "data", "metrics.json"
    )

    try:
        with open(data_path, "r", encoding="utf-8") as f:
            metrics = json.load(f)

        if service_name not in metrics:
            return f"No metrics found for '{service_name}'"

        info = metrics[service_name]
        lines = [f"Metrics - {service_name}:"]
        for key, value in info.items():
            lines.append(f"  {key}: {value}")

        return "\n".join(lines)
    except FileNotFoundError:
        return "Error: metrics data file does not exist"
    except json.JSONDecodeError:
        return "Error: metrics data file is malformed"
    except Exception as e:
        return f"Error while querying metrics: {str(e)}"
