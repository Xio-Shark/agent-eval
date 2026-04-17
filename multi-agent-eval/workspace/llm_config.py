"""共享 LLM 配置 — 对接 Kimi API（Claude 兼容格式）."""
import os

from crewai import LLM

# 从环境变量读取，不硬编码密钥
_API_KEY = os.environ.get("KIMI_API_KEY", "")
_API_BASE = os.environ.get(
    "KIMI_API_BASE", "https://timesniper.club/v1"
)
_MODEL = os.environ.get("CREWAI_MODEL", "openai/gemini-3.1-pro-preview")


def get_llm() -> LLM:
    """返回配置好的 LLM 实例."""
    if not _API_KEY:
        raise RuntimeError(
            "请设置环境变量 KIMI_API_KEY，例如：\n"
            "  export KIMI_API_KEY='sk-kimi-xxx'"
        )
    return LLM(
        model=_MODEL,
        api_key=_API_KEY,
        base_url=_API_BASE,
    )
