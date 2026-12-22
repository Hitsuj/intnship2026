from langchain_openai import ChatOpenAI
import yaml
import os
from pydantic import SecretStr

def load_llm_config():
    """Load the LLM configuration from the config file."""
    config_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "config", "llm.yaml"
    )
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def build_llm():
    """Build and return a ChatOpenAI instance."""
    config = load_llm_config()["llm"]

    llm = ChatOpenAI(
        base_url=config.get("base_url"),
        api_key=config.get("api_key") or SecretStr("dummy"),
        model=config.get("model"),
        temperature=config.get("temperature", 0.2),
        reasoning_effort="none"
    )
    return llm
