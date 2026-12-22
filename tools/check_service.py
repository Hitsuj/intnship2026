from langchain_core.tools import tool
import json
import os
import os.path as path


@tool
def check_service(service_name: str) -> str:
    """
    Query the running status of a service.
    Input: service name, e.g. payment-api, nginx, mysql
    Output: service status and a short description
    """
    data_path = path.join(path.dirname(path.dirname(__file__)), "data", "services.json")
    try:
        with open(data_path, "r", encoding="utf-8") as f:
            services_data = json.load(f)
        if service_name not in services_data:
            return f"No data found for service '{service_name}'."
        info = services_data[service_name]
        # Build the output line by line so source indentation is not included in the tool result
        return (
            f"Service: {service_name}\n"
            f"Status: {info.get('status', 'unknown')}\n"
            f"Host: {info.get('host', 'unknown')}\n"
            f"Port: {info.get('port', 'unknown')}\n"
            f"Last error: {info.get('last_error', 'none')}"
        )
    except FileNotFoundError:
        return f"Service data file {data_path} does not exist."
    except json.JSONDecodeError:
        return f"Service data file {data_path} is malformed and cannot be parsed as JSON."
    except Exception as e:
        return f"Error while checking service status: {str(e)}"
