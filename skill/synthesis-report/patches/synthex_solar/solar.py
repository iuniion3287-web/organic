"""Solar (Upstage) implementation of SynthEx 의 provider-neutral LLM contract.

왜 필요한가
  SynthEx submission 브랜치에는 Gemini 구현만 있고 `provider` 가 Literal["gemini"] 로 묶여 있다.
  이 과제는 SynthEx 내부 추론 LLM도 Solar Pro 4 여야 하므로, 같은 계약을 지키는 구현을 하나 더 만든다.
  SynthEx 본체의 논리는 건드리지 않는다. 바꾸는 것은 '누가 응답하는가' 뿐이다.

지킨 것
  - 새 의존성을 추가하지 않는다. uv.lock 이 고정돼 있어 추가 설치가 불가능하기 때문에
    표준 라이브러리 urllib 를 asyncio.to_thread 로 감싸 비동기 계약을 맞춘다.
  - Gemini 구현과 같은 재시도 횟수·타임아웃 규칙을 따른다.
  - 응답은 LLMResponse 로만 돌려준다. 파일을 쓰지 않는다.

확인하지 못한 것 (그대로 적어 둔다)
  - Upstage 가 json_schema 형식의 structured output 을 받는지 문서로 확인하지 못했다.
    그래서 먼저 json_schema 로 보내고, 서버가 거부하면 json_object 로 내려 스키마를 지시문에 붙인다.
    어느 쪽이 쓰였는지 last_response_format 에 남는다.
  - thinking_level 에 대응하는 매개변수를 확인하지 못해 보내지 않는다.
    SynthEx 가 단계별로 주는 thinking_level 은 Solar 에서는 무시된다. 이 차이는 보고서에 적는다.
"""

from __future__ import annotations

import asyncio
import json
import os
import urllib.error
import urllib.request
from typing import Any

from synthex.llm import LLMRequest, LLMResponse, LLMUsage, Message, ToolCall

DEFAULT_BASE_URL = "https://api.upstage.ai/v1"
DEFAULT_MODEL = "solar-pro-4"


class SolarClient:
    """Upstage Solar 어댑터. OpenAI Chat Completions 규약을 쓴다."""

    def __init__(
        self,
        model: str = DEFAULT_MODEL,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout_seconds: float = 600,
        max_attempts: int = 3,
        thinking_level: str | None = None,
    ) -> None:
        self.model = model
        self.base_url = (base_url or os.environ.get("UPSTAGE_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")
        self.timeout_seconds = timeout_seconds
        self.max_attempts = max_attempts
        # 계약을 맞추기 위해 받아 두지만 Solar 로는 보내지 않는다. 위의 '확인하지 못한 것' 참고.
        self.thinking_level = thinking_level
        self.last_response_format: str | None = None

        resolved = api_key or os.environ.get("UPSTAGE_API_KEY")
        if not resolved:
            raise RuntimeError("UPSTAGE_API_KEY environment variable is not set")
        self._api_key = resolved

    # ---- 계약 -> OpenAI 형식 ------------------------------------------------

    @staticmethod
    def _message_payload(message: Message) -> dict[str, Any]:
        if message.role == "tool":
            return {
                "role": "tool",
                "tool_call_id": message.tool_call_id or message.name or "tool",
                "content": message.content,
            }
        payload: dict[str, Any] = {"role": message.role, "content": message.content}
        if message.tool_calls:
            payload["tool_calls"] = [
                {
                    "id": call.id,
                    "type": "function",
                    "function": {
                        "name": call.name,
                        # OpenAI 규약은 인자를 JSON 문자열로 받는다
                        "arguments": json.dumps(call.arguments, ensure_ascii=False),
                    },
                }
                for call in message.tool_calls
            ]
            if not payload["content"]:
                payload["content"] = None
        return payload

    @staticmethod
    def _tools_payload(request: LLMRequest) -> list[dict[str, Any]] | None:
        if not request.tools:
            return None
        return [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.parameters,
                },
            }
            for tool in request.tools
        ]

    def _build_body(self, request: LLMRequest, *, schema_mode: str) -> dict[str, Any]:
        system = request.system
        if request.response_schema is not None and schema_mode == "json_object":
            # 서버가 json_schema 를 받지 않을 때의 대체 경로.
            # 스키마를 지시문에 붙여 같은 모양을 요구한다.
            system = (
                f"{system}\n\n"
                "아래 JSON 스키마를 정확히 따르는 JSON 하나만 출력한다. 다른 글자를 덧붙이지 않는다.\n"
                f"{json.dumps(request.response_schema, ensure_ascii=False)}"
            )

        messages = [{"role": "system", "content": system}]
        messages += [self._message_payload(m) for m in request.messages]

        body: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": request.temperature,
        }
        tools = self._tools_payload(request)
        if tools:
            body["tools"] = tools

        if request.response_schema is not None:
            if schema_mode == "json_schema":
                body["response_format"] = {
                    "type": "json_schema",
                    "json_schema": {
                        "name": "synthex_response",
                        "schema": request.response_schema,
                    },
                }
            else:
                body["response_format"] = {"type": "json_object"}
        return body

    # ---- 호출 --------------------------------------------------------------

    def _post(self, body: dict[str, Any]) -> dict[str, Any]:
        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self._api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=self.timeout_seconds) as resp:
            return json.loads(resp.read().decode("utf-8"))

    @staticmethod
    def _parse(raw: dict[str, Any], model: str) -> LLMResponse:
        choices = raw.get("choices") or []
        message = (choices[0].get("message") if choices else None) or {}

        calls: list[ToolCall] = []
        for index, call in enumerate(message.get("tool_calls") or []):
            fn = call.get("function") or {}
            arguments = fn.get("arguments")
            if isinstance(arguments, str):
                try:
                    arguments = json.loads(arguments)
                except json.JSONDecodeError:
                    arguments = {"_unparsed_arguments": arguments}
            calls.append(
                ToolCall(
                    id=call.get("id") or f"solar-call-{index}",
                    name=fn.get("name") or "",
                    arguments=arguments or {},
                    thought_signature=None,  # Gemini 전용 개념이다
                )
            )

        u = raw.get("usage") or {}
        details = u.get("completion_tokens_details") or {}
        usage = LLMUsage(
            input_tokens=u.get("prompt_tokens"),
            cached_input_tokens=(u.get("prompt_tokens_details") or {}).get("cached_tokens"),
            output_tokens=u.get("completion_tokens"),
            thought_tokens=details.get("reasoning_tokens"),
            total_tokens=u.get("total_tokens"),
        ) if u else None

        return LLMResponse(
            text=message.get("content") or "",
            tool_calls=tuple(calls),
            usage=usage,
            model=raw.get("model") or model,
        )

    async def generate(self, request: LLMRequest) -> LLMResponse:
        modes = ["json_schema", "json_object"] if request.response_schema is not None else ["none"]
        last_error: Exception | None = None

        for mode in modes:
            body = self._build_body(request, schema_mode=mode)
            for attempt in range(1, self.max_attempts + 1):
                try:
                    raw = await asyncio.to_thread(self._post, body)
                    self.last_response_format = mode
                    return self._parse(raw, self.model)
                except urllib.error.HTTPError as exc:
                    detail = exc.read().decode("utf-8", errors="replace")[:500]
                    last_error = RuntimeError(f"Solar HTTP {exc.code}: {detail}")
                    # 400 은 요청 형식 문제다. 같은 몸체로 다시 보내도 같은 답이 온다.
                    # 다음 schema_mode 로 넘어간다.
                    if exc.code == 400:
                        break
                    if attempt < self.max_attempts:
                        await asyncio.sleep(5 * attempt)
                except Exception as exc:  # 연결 오류 등
                    last_error = exc
                    if attempt < self.max_attempts:
                        await asyncio.sleep(5 * attempt)

        assert last_error is not None
        raise last_error


__all__ = ["SolarClient"]
