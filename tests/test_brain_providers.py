"""ULTRON_PROVIDER sends the voice brain straight to a provider instead of OmniRoute."""

from ultron.server import ultron_brain as b


def test_default_is_omniroute(monkeypatch):
    monkeypatch.delenv("ULTRON_PROVIDER", raising=False)
    url, headers, model = b._endpoint(b.CLOUD_MODEL)
    assert url == f"{b.OMNIROUTE}/v1/chat/completions"
    assert headers == {} and model == b.CLOUD_MODEL


def test_each_provider_gets_its_url_key_and_model(monkeypatch):
    for name, (base, key_name, default) in b.PROVIDERS.items():
        if name == "custom":
            continue
        monkeypatch.setenv("ULTRON_PROVIDER", name.upper())
        monkeypatch.setenv(key_name, "test-key")
        url, headers, model = b._endpoint(b.CLOUD_MODEL)
        assert url == f"{base}/chat/completions"
        assert headers == {"Authorization": "Bearer test-key"}
        assert model == default
        assert b._endpoint("my-model")[2] == "my-model"  # ULTRON_BRAIN_MODEL wins


def test_custom_provider_uses_its_base(monkeypatch):
    monkeypatch.setenv("ULTRON_PROVIDER", "custom")
    monkeypatch.setenv("ULTRON_API_BASE", "https://llm.example/v1/")
    monkeypatch.setenv("ULTRON_API_KEY", "k")
    assert b._endpoint("m")[0] == "https://llm.example/v1/chat/completions"


def _drain(generator):
    chunks = []
    while True:
        try:
            chunks.append(next(generator))
        except StopIteration as stop:
            return chunks, stop.value


def test_desktop_local_brain_uses_native_ollama_with_fast_settings(monkeypatch):
    import json

    monkeypatch.setenv("ULTRON_LOCAL_BRAIN", "1")
    monkeypatch.setenv("OMNIROUTE_LOCAL_FALLBACK", "qwen3:4b")
    monkeypatch.setattr(b, "LOCAL_MODEL", "qwen3:4b")
    monkeypatch.setenv("ULTRON_NUM_CTX", "8192")
    monkeypatch.delenv("ULTRON_PROVIDER", raising=False)
    seen = {}

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def raise_for_status(self):
            return None

        def iter_lines(self):
            yield json.dumps(
                {"model": "qwen3:4b", "message": {"content": "Ready."}}
            )
            yield json.dumps(
                {
                    "model": "qwen3:4b",
                    "message": {
                        "tool_calls": [
                            {
                                "function": {
                                    "name": "get_weather",
                                    "arguments": {"location": "Cairo"},
                                }
                            }
                        ]
                    },
                }
            )
            yield json.dumps({"model": "qwen3:4b", "done": True})

    def fake_stream(method, url, **kwargs):
        seen.update(method=method, url=url, body=kwargs["json"])
        return Response()

    monkeypatch.setattr(b.httpx, "stream", fake_stream)
    chunks, result = _drain(
        b._chat_stream([{"role": "user", "content": "Weather in Cairo?"}], False)
    )

    assert chunks == ["Ready."]
    assert seen["method"] == "POST"
    assert seen["url"] == f"{b.LOCAL_URL}/api/chat"
    assert seen["body"]["model"] == "qwen3:4b"
    assert seen["body"]["think"] is False
    assert seen["body"]["options"]["num_ctx"] == 8192
    assert not any(
        tool["function"]["name"].startswith("browser_")
        for tool in seen["body"]["tools"]
    )
    call = result["tool_calls"][0]
    assert call["function"]["name"] == "get_weather"
    assert json.loads(call["function"]["arguments"]) == {"location": "Cairo"}


def test_desktop_local_brain_falls_back_to_cloud_before_speaking(monkeypatch):
    import json
    import httpx

    monkeypatch.setenv("ULTRON_LOCAL_BRAIN", "1")
    monkeypatch.delenv("ULTRON_PROVIDER", raising=False)
    urls = []

    class Response:
        def __init__(self, lines):
            self.lines = lines

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def raise_for_status(self):
            return None

        def iter_lines(self):
            yield from self.lines

    def fake_stream(method, url, **kwargs):
        urls.append(url)
        if url.endswith("/api/chat"):
            raise httpx.ConnectError("Ollama is offline")
        return Response(
            [
                "data: "
                + json.dumps(
                    {
                        "model": "ultron-free",
                        "choices": [{"delta": {"content": "Cloud fallback."}}],
                    }
                ),
                "data: [DONE]",
            ]
        )

    monkeypatch.setattr(b.httpx, "stream", fake_stream)
    chunks, result = _drain(
        b._chat_stream([{"role": "user", "content": "Hello"}], False)
    )

    assert urls == [f"{b.LOCAL_URL}/api/chat", f"{b.OMNIROUTE}/v1/chat/completions"]
    assert chunks == ["Cloud fallback."]
    assert result["content"] == "Cloud fallback."
