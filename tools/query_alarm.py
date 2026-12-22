from langchain_core.tools import tool
import json
import os


@tool
def query_alarm(service_name: str) -> str:
    """
    Query alarm information for a service.
    Input: service name, e.g. payment-api
    Output: alarm name, severity, status, fired time
    """
    data_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "data", "alarms.json"
    )

    try:
        with open(data_path, "r", encoding="utf-8") as f:
            alarms = json.load(f)

        if service_name not in alarms:
            return f"No alarm found for '{service_name}'"

        info = alarms[service_name]
        return (
            f"Alarm: {info.get('alarm_name')}\n"
            f"Severity: {info.get('severity')}\n"
            f"Status: {info.get('status')}\n"
            f"Fired at: {info.get('fired_at', 'unknown')}\n"
            f"Description: {info.get('description', 'none')}"
        )
    except FileNotFoundError:
        return "Error: alarm data file does not exist"
    except json.JSONDecodeError:
        return "Error: alarm data file is malformed"
    except Exception as e:
        return f"Error while querying alarms: {str(e)}"
