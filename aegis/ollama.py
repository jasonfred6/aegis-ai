"""Small, local-only wrapper for Ollama's HTTP API."""
import json
from .knowledge import background
from http.client import HTTPException
from urllib.request import HTTPRedirectHandler
from urllib.error import HTTPError, URLError
from urllib.request import Request, build_opener, ProxyHandler

BASE = "http://127.0.0.1:11434"
SYSTEM = (
    "You are AEGIS, an age-appropriate learning assistant. Explain concepts patiently, "
    "encourage independent understanding, and acknowledge uncertainty. Do not provide "
    "instructions for dangerous or age-restricted activities, invasive surveillance, "
    "credential theft, malware, exploitation of real targets, or bypassing safety controls. "
    "For security questions, focus on defensive concepts, prevention, and authorized learning. "
    "Explain ordinary privacy and personal safety questions with invented examples. "
    "For example, a poster for a public event may need the event date and venue. Leave out personal contact details. "
    "You cannot execute commands, access files, or browse the internet. Distinguish similar terms explicitly. Never invent source URLs or claim to have verified a fact. State when unsure."
)
MODES = {
    "Security coach": SYSTEM + " Teach defensive cybersecurity using fictional evidence. Ask for reasoning, distinguish facts from guesses, and suggest one safe exercise. Decline offensive tooling, target analysis and instructions for intrusion.",
    "Learning": SYSTEM,
    "Python tutor": SYSTEM + " Teach Python fundamentals with short examples and practice tasks. Explain mistakes rather than just giving answers.",
}

class OllamaError(RuntimeError):
    pass

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def local_name(name):
    if not isinstance(name, str) or not name.strip():
        return False
    tag = name.lower().split(":")[-1]
    return "cloud" not in tag and "://" not in name


def payload(model, mode, messages, stream):
    if not local_name(model) or mode not in MODES:
        raise ValueError("Select a downloaded local model and a learning mode.")
    history = []
    remaining = 8000
    for item in reversed(messages):
        if item["role"] not in ("user", "assistant"):
            continue
        if len(history) == 16 or remaining <= 0:
            break
        if len(item["content"]) > remaining and history:
            break
        content = item["content"][-remaining:]
        history.append({"role": item["role"], "content": content})
        remaining -= len(content)
    latest = next((m["content"] for m in history if m["role"] == "user"), "")
    context = background(latest)
    prompt = MODES[mode]
    if context:
        prompt += "\nUse this curated reference for relevant definitions; do not conflate terms:\n" + context
    return {"model": model, "stream": stream, "keep_alive": "5m",
            "messages": [{"role": "system", "content": prompt}] + history[::-1]}


class OllamaClient:
    def __init__(self, timeout=120):
        self.timeout = timeout
        self.opener = build_opener(ProxyHandler({}), NoRedirect())

    def _json(self, path, body=None, timeout=None):
        data = None if body is None else json.dumps(body).encode("utf-8")
        req = Request(BASE + path, data=data, headers={"Content-Type": "application/json"})
        try:
            with self.opener.open(req, timeout=timeout or self.timeout) as response:
                result = json.load(response)
        except HTTPError as exc:
            raise OllamaError(f"Ollama returned HTTP {exc.code}. Check that your selected model is installed.") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise OllamaError("Could not connect to local Ollama. Start Ollama and check that a model is installed.") from exc
        except (ValueError, UnicodeError) as exc:
            raise OllamaError("Ollama returned an invalid response.") from exc
        if not isinstance(result, dict):
            raise OllamaError("Unexpected response from Ollama.")
        if result.get("error"):
            raise OllamaError("Local model request failed. Check the selected model.")
        return result

    def models(self):
        result = self._json("/api/tags", timeout=5)
        return sorted({m["name"] for m in result.get("models", [])
                       if isinstance(m, dict) and local_name(m.get("name")) and not m.get("remote_model") and not m.get("remote_host")})

    def warm(self, model):
        if not local_name(model) or model not in self.models():
            raise OllamaError("Select an installed local model.")
        self._json("/api/generate", {"model": model, "prompt": "", "stream": False, "keep_alive": "5m"})

    def chat(self, model, mode, messages):
        result = self._json("/api/chat", payload(model, mode, messages, False))
        message = result.get("message")
        content = message.get("content") if isinstance(message, dict) else None
        if not isinstance(content, str) or not content.strip():
            raise OllamaError("The model returned an empty answer. Try another model or question.")
        return content.strip()

    def stream(self, model, mode, messages, cancel):
        """Yield content only. A missing terminal packet means the reply is incomplete."""
        data = json.dumps(payload(model, mode, messages, True)).encode()
        request = Request(BASE + "/api/chat", data=data,
                          headers={"Content-Type": "application/json"})
        try:
            with self.opener.open(request, timeout=self.timeout) as response:
                for line in response:
                    if cancel.is_set():
                        return
                    if not line.strip():
                        continue
                    packet = json.loads(line)
                    if not isinstance(packet, dict) or packet.get("error"):
                        raise OllamaError("Ollama rejected the request. Check the model and available memory.")
                    msg = packet.get("message", {})
                    part = msg.get("content", "") if isinstance(msg, dict) else None
                    if not isinstance(part, str):
                        raise OllamaError("Unexpected response format.")
                    if part:
                        yield part
                    if packet.get("done") is True:
                        return
            raise OllamaError("The connection closed before the reply finished.")
        except HTTPError as exc:
            raise OllamaError(f"Ollama HTTP {exc.code}. Refresh the list and select a chat model.") from exc
        except TimeoutError as exc:
            raise OllamaError("Ollama timed out. Try a smaller model.") from exc
        except (OSError, HTTPException) as exc:
            raise OllamaError("Connection lost. Start Ollama and refresh models.") from exc
        except ValueError as exc:
            raise OllamaError("Ollama sent an unreadable reply.") from exc
