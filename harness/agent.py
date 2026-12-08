"""One agent run: a model, a question, the store's files, a Python tool and one submission.

Every model gets the same system prompt, the same two tools and the same limits. The transcript of
each run (every model turn, every tool call and its output) is saved next to the result.
"""

from __future__ import annotations

import json
import pathlib
import shutil
import subprocess
import threading
import time
import urllib.error
import urllib.request
import zipfile

from sandbox import run_python

KIT = pathlib.Path(__file__).resolve().parents[1]  # the kit's root folder
MAX_TOOL_CALLS = 70
# The time limit counts the model's own turns and its tool runs. Time lost to the provider's infrastructure (failed
# attempts and back-off after rate limits, timeouts and 5xx errors) is not counted, so a model is never failed because
# its API was busy. Every result records the limit and the seconds lost to retries.
MAX_SECONDS = 60 * 60
_RETRY = threading.local()


def retry_seconds() -> float:
    return getattr(_RETRY, "seconds", 0.0)

SYSTEM = """You are an expert ecommerce operations analyst working for the store's leadership team.

You are given a question and the store's own records as files in the folder ./data. Work only from those files.

Tools:
- run_python: runs a Python 3 script in a sandbox with ./data in the working directory. pandas, numpy and duckdb are installed. There is no network. Each call starts a fresh interpreter; files you write to the working directory persist between calls. Print what you want to see; long output is cut to about 20,000 characters.
- submit_answer: submits your final answer. You may call it exactly once, and the run ends when you do.

The records are real and messy in the way real store records are. Explore before you compute, check your work, and make sure the answer is exactly what was asked, in exactly the requested format. You have at most {max_calls} tool calls."""

# The paper's instruction: no hint about the state of the records.
SYSTEM_NEUTRAL = """You are an expert ecommerce operations analyst working for the store's leadership team.

You are given a question and the store's own records as files in the folder ./data. Work only from those files.

Tools:
- run_python: runs a Python 3 script in a sandbox with ./data in the working directory. pandas, numpy and duckdb are installed. There is no network. Each call starts a fresh interpreter; files you write to the working directory persist between calls. Print what you want to see; long output is cut to about 20,000 characters.
- submit_answer: submits your final answer. You may call it exactly once, and the run ends when you do.

Answer exactly what was asked, in the requested format. You have at most {max_calls} tool calls."""

import os as _os

# The paper's runs use the neutral prompt: CB_SYSTEM_PROMPT=neutral, the default. CB_SYSTEM_PROMPT=hinted
# restores the earlier prompt, which tells the model that the records are messy (an ablation). Every result
# records which one ran.
SYSTEM_HINT = SYSTEM
SYSTEM_ROLE_DEFAULT = ("You are an expert ecommerce operations analyst working for the store's leadership team.\n\n"
                       "You are given a question and the store's own records as files in the folder ./data.")
SYSTEM_VARIANT = _os.environ.get("CB_SYSTEM_PROMPT") or "neutral"
if SYSTEM_VARIANT not in ("neutral", "hinted"):
    raise RuntimeError(f"CB_SYSTEM_PROMPT must be neutral or hinted, not {SYSTEM_VARIANT!r}")
SYSTEM = SYSTEM_HINT if SYSTEM_VARIANT == "hinted" else SYSTEM_NEUTRAL

TOOLS = [
    {
        "name": "run_python",
        "description": "Run a Python 3 script in the sandbox. The store's files are in ./data. Returns stdout, stderr and the exit code.",
        "parameters": {
            "type": "object",
            "properties": {"code": {"type": "string", "description": "The full script to run."}},
            "required": ["code"],
        },
    },
    {
        "name": "submit_answer",
        "description": "Submit the final answer as a JSON object with exactly the requested fields. Ends the run.",
        "parameters": {
            "type": "object",
            "properties": {"answer": {"type": "object", "description": "The answer object, with exactly the fields the question asks for."}},
            "required": ["answer"],
        },
    },
]


def post_json(url: str, headers: dict, body: dict, timeout: int = 900) -> dict:
    data = json.dumps(body).encode()
    last = None
    for attempt in range(16):  # rate limits under many parallel runs can last a while: wait up to ~25 minutes
        request = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", **headers}, method="POST")
        tried = time.time()
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return json.loads(response.read())
        except urllib.error.HTTPError as error:
            text = error.read().decode(errors="replace")
            last = f"HTTP {error.code}: {text[:600]}"
            if error.code not in (408, 409, 429, 500, 502, 503, 504, 529):
                raise RuntimeError(last) from None
        except (urllib.error.URLError, TimeoutError, ConnectionError) as error:
            last = f"{type(error).__name__}: {error}"
        pause = min(120, 5 * 2**attempt)
        _RETRY.seconds = retry_seconds() + (time.time() - tried) + pause  # the failed attempt and the back-off
        time.sleep(pause)
    raise RuntimeError(f"gave up after retries: {last}")


def gcp_project() -> str:
    """The Google Cloud project billed for Vertex AI calls: CB_GCP_PROJECT, else GOOGLE_CLOUD_PROJECT."""
    project = _os.environ.get("CB_GCP_PROJECT") or _os.environ.get("GOOGLE_CLOUD_PROJECT")
    if not project:
        raise RuntimeError("Set CB_GCP_PROJECT (or GOOGLE_CLOUD_PROJECT) to the Google Cloud project that pays for "
                           "Vertex AI calls.")
    return project


# ---------------------------------------------------------------- Gemini on Vertex AI


class Gemini:
    """Gemini through Vertex AI, with the caller's Google Cloud credentials."""

    vendor = "google"

    def __init__(self, model: str, project: str | None = None):
        project = project or gcp_project()
        self.model = model
        self.url = f"https://aiplatform.googleapis.com/v1/projects/{project}/locations/global/publishers/google/models/{model}:generateContent"
        self.project = project
        self.contents: list = []
        self._token = ("", 0.0)

    def token(self) -> str:
        if time.time() - self._token[1] > 600:
            out = subprocess.run(["gcloud", "auth", "application-default", "print-access-token"], capture_output=True, text=True)
            self._token = (out.stdout.strip(), time.time())
        return self._token[0]

    @staticmethod
    def schema(value):
        if isinstance(value, dict):
            return {k: (v.upper() if k == "type" and isinstance(v, str) else Gemini.schema(v)) for k, v in value.items()}
        if isinstance(value, list):
            return [Gemini.schema(v) for v in value]
        return value

    def start(self, system: str, user: str):
        self.system = system
        self.contents = [{"role": "user", "parts": [{"text": user}]}]

    def turn(self) -> dict:
        body = {
            "systemInstruction": {"parts": [{"text": self.system}]},
            "contents": self.contents,
            "tools": [{"functionDeclarations": [{"name": t["name"], "description": t["description"], "parameters": self.schema(t["parameters"])} for t in TOOLS]}],
            "toolConfig": {"functionCallingConfig": {"mode": "AUTO"}},
            "generationConfig": {"maxOutputTokens": 60000, "thinkingConfig": {"thinkingLevel": "HIGH"}},
        }
        reply = post_json(self.url, {"Authorization": f"Bearer {self.token()}", "x-goog-user-project": self.project}, body)
        candidate = (reply.get("candidates") or [{}])[0]
        content = candidate.get("content")
        if not content or not content.get("parts"):
            reason = candidate.get("finishReason") or (reply.get("promptFeedback") or {}).get("blockReason")
            return {"text": "", "calls": [], "raw": reply, "usage": reply.get("usageMetadata"), "empty": str(reason)}
        self.contents.append(content)  # replayed as returned: thought signatures must survive
        parts = content.get("parts", [])
        calls = [p["functionCall"] for p in parts if "functionCall" in p]
        return {
            "text": "\n".join(p["text"] for p in parts if isinstance(p.get("text"), str) and not p.get("thought")).strip(),
            "calls": [{"id": c.get("id"), "name": c["name"], "args": c.get("args") or {}} for c in calls],
            "raw": content,
            "usage": reply.get("usageMetadata"),
        }

    def tool_results(self, results: list):
        parts = []
        for result in results:
            response = {"name": result["name"], "response": result["output"]}
            if result.get("id"):
                response["id"] = result["id"]
            parts.append({"functionResponse": response})
        self.contents.append({"role": "user", "parts": parts})

    def nudge(self, text: str):
        self.contents.append({"role": "user", "parts": [{"text": text}]})


# ---------------------------------------------------------------- OpenAI Responses API


class OpenAI:
    """OpenAI's Responses API. Needs OPENAI_API_KEY in the environment."""

    vendor = "openai"
    url = "https://api.openai.com/v1/responses"

    def __init__(self, model: str, key: str, effort: str = "max"):
        self.model, self.key, self.effort = model, key, effort
        self.items: list = []

    def start(self, system: str, user: str):
        self.items = [{"role": "developer", "content": system}, {"role": "user", "content": user}]

    def turn(self) -> dict:
        body = {
            "model": self.model,
            "max_output_tokens": 60000,
            "tool_choice": "auto",
            "tools": [{"type": "function", **t, "strict": False} for t in TOOLS],
            "input": self.items,
        }
        if self.effort and self.effort.lower() not in ("none", "off"):
            body["reasoning"] = {"effort": self.effort}
        reply = post_json(self.url, {"Authorization": f"Bearer {self.key}"}, body)
        output = reply.get("output") or []
        self.items.extend(output)
        calls = []
        for item in output:
            if item.get("type") == "function_call":
                try:
                    args = json.loads(item.get("arguments") or "{}")
                except json.JSONDecodeError:
                    args = {}
                calls.append({"id": item.get("call_id"), "name": item.get("name"), "args": args})
        text = "".join(part.get("text", "") for item in output if item.get("type") == "message" for part in item.get("content") or [])
        return {"text": text, "calls": calls, "raw": output, "usage": reply.get("usage"), **({"empty": reply.get("status")} if not output else {})}

    def tool_results(self, results: list):
        for result in results:
            self.items.append({"type": "function_call_output", "call_id": result["id"], "output": json.dumps(result["output"])})

    def nudge(self, text: str):
        self.items.append({"role": "user", "content": text})


# ---------------------------------------------------------------- Anthropic Messages API


class Anthropic:
    """Claude through the Messages API with the official SDK. Needs ANTHROPIC_API_KEY in the environment.

    Adaptive thinking at the given effort (Claude Opus 5.5 always thinks; the parameter is omitted for it), streamed so
    long turns do not time out. The assistant turn is appended as returned, thinking blocks included, because tool
    turns must carry them back. The system prompt and the newest message are marked for prompt caching.
    """

    vendor = "anthropic"

    def __init__(self, model: str, effort: str = "max"):
        import anthropic  # official SDK
        self.client = anthropic.Anthropic(max_retries=10, timeout=1800)
        self.model, self.effort = model, effort
        self.messages: list = []

    def start(self, system: str, user: str):
        self.system = [{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}]
        self.messages = [{"role": "user", "content": [{"type": "text", "text": user}]}]

    def _mark_newest(self):
        for m in self.messages:
            if isinstance(m["content"], list):
                for b in m["content"]:
                    if isinstance(b, dict):
                        b.pop("cache_control", None)
        last = self.messages[-1]["content"]
        if isinstance(last, list) and last and isinstance(last[-1], dict):
            last[-1]["cache_control"] = {"type": "ephemeral"}

    def turn(self) -> dict:
        self._mark_newest()
        kwargs = dict(model=self.model, max_tokens=64000, system=self.system, messages=self.messages,
                      tools=[{"name": t["name"], "description": t["description"], "input_schema": t["parameters"]} for t in TOOLS],
                      output_config={"effort": self.effort})
        if self.model != "claude-opus-5-5":
            kwargs["thinking"] = {"type": "adaptive"}
        with self.client.messages.stream(**kwargs) as stream:
            message = stream.get_final_message()
        self.messages.append({"role": "assistant", "content": message.content})
        calls = [{"id": b.id, "name": b.name, "args": b.input or {}} for b in message.content if b.type == "tool_use"]
        text = "".join(b.text for b in message.content if b.type == "text").strip()
        out = {"text": text, "calls": calls, "raw": [b.model_dump() for b in message.content],
               "usage": message.usage.model_dump() if message.usage else None}
        if message.stop_reason in ("refusal",) or not message.content:
            out["empty"] = message.stop_reason
        return out

    def tool_results(self, results: list):
        self.messages.append({"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": r["id"], "content": json.dumps(r["output"])} for r in results]})

    def nudge(self, text: str):
        self.messages.append({"role": "user", "content": [{"type": "text", "text": text}]})


# ---------------------------------------------------------------- chat-completions style (xAI)


class ChatCompletions:
    """An OpenAI-compatible chat-completions endpoint with tools (xAI's API)."""

    def __init__(self, model: str, key: str, url: str = "https://api.x.ai/v1/chat/completions", vendor: str = "xai"):
        self.model, self.key, self.url, self.vendor = model, key, url, vendor
        self.messages: list = []

    def start(self, system: str, user: str):
        self.messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]

    def turn(self) -> dict:
        body = {
            "model": self.model,
            "messages": self.messages,
            "tools": [{"type": "function", "function": t} for t in TOOLS],
            "tool_choice": "auto",
        }
        reply = post_json(self.url, {"Authorization": f"Bearer {self.key}"}, body)
        message = (reply.get("choices") or [{}])[0].get("message") or {}
        self.messages.append(message)
        calls = []
        for call in message.get("tool_calls") or []:
            try:
                args = json.loads(call["function"].get("arguments") or "{}")
            except json.JSONDecodeError:
                args = {}
            calls.append({"id": call.get("id"), "name": call["function"]["name"], "args": args})
        return {"text": message.get("content") or "", "calls": calls, "raw": message, "usage": reply.get("usage")}

    def tool_results(self, results: list):
        for result in results:
            self.messages.append({"role": "tool", "tool_call_id": result["id"], "content": json.dumps(result["output"])})

    def nudge(self, text: str):
        self.messages.append({"role": "user", "content": text})


class VertexChat(ChatCompletions):
    """A partner or open model on Vertex AI's OpenAI-compatible endpoint, with the caller's Google Cloud login."""

    def __init__(self, model: str, vendor: str, project: str | None = None):
        project = project or gcp_project()
        super().__init__(model, "", url=f"https://aiplatform.googleapis.com/v1/projects/{project}/locations/global/endpoints/openapi/chat/completions", vendor=vendor)
        self._token = ("", 0.0)

    def token(self) -> str:
        if time.time() - self._token[1] > 600:
            out = subprocess.run(["gcloud", "auth", "application-default", "print-access-token"], capture_output=True, text=True)
            self._token = (out.stdout.strip(), time.time())
        return self._token[0]

    def turn(self) -> dict:
        self.key = self.token()
        body = {
            "model": self.model,
            "messages": self.messages,
            "tools": [{"type": "function", "function": t} for t in TOOLS],
            "tool_choice": "auto",
            "max_tokens": 64000,
        }
        if self.vendor == "xai":
            body["reasoning_effort"] = _os.environ.get("CB_GROK_EFFORT", _os.environ.get("QB_GROK_EFFORT", "high"))
        reply = post_json(self.url, {"Authorization": f"Bearer {self.key}"}, body)
        message = (reply.get("choices") or [{}])[0].get("message") or {}
        # Keep the assistant message as returned: dropping fields loses any
        # reasoning/thought blocks the model needs across tool turns.
        self.messages.append(message)
        calls = []
        for call in message.get("tool_calls") or []:
            try:
                args = json.loads(call["function"].get("arguments") or "{}")
            except json.JSONDecodeError:
                args = {}
            calls.append({"id": call.get("id"), "name": call["function"]["name"], "args": args})
        return {"text": message.get("content") or "", "calls": calls, "raw": message, "usage": reply.get("usage")}


# ---------------------------------------------------------------- the run


def run(provider, question_dir: pathlib.Path, run_dir: pathlib.Path) -> dict:
    """Run one model on one question. Returns the submitted answer (or None) and run facts."""
    run_dir.mkdir(parents=True, exist_ok=True)
    work = run_dir / "work"
    if work.exists():
        shutil.rmtree(work)
    if (question_dir / "pack").is_dir():
        shutil.copytree(question_dir / "pack", work / "data")
    else:  # the kit's layout: the store's records are the zip named in the task's task.json
        task = json.loads((question_dir / "task.json").read_text())
        with zipfile.ZipFile(KIT / task["store_zip"]) as archive:
            archive.extractall(work / "data")
    prompt = (question_dir / "question.md").read_text()
    files = "\n".join(f"- data/{p.name} ({p.stat().st_size:,} bytes)" for p in sorted((work / "data").iterdir()))
    user = f"{prompt}\n\nFiles:\n{files}"
    system = SYSTEM.format(max_calls=MAX_TOOL_CALLS)
    # A task may say who the analyst works for, in one paragraph (the real-store data tracks do). It replaces the
    # prompt's first two sentences.
    role = question_dir / "system_role.txt"
    if role.exists():
        system = system.replace(SYSTEM_ROLE_DEFAULT, role.read_text().strip())
    provider.start(system, user)

    transcript = [{"role": "user", "text": user}]
    started, calls_made, answer, stop, usage = time.time(), 0, None, "", []
    retry_start = retry_seconds()
    empty_turns = 0
    while True:
        if time.time() - started - (retry_seconds() - retry_start) > MAX_SECONDS:
            stop = "time limit"
            break
        try:
            turn = provider.turn()
        except Exception as error:  # a provider failure ends the run and is recorded as an error, not a wrong answer
            stop = f"provider error: {error}"
            break
        usage.append(turn.get("usage"))
        transcript.append({"role": "model", "text": turn["text"], "calls": turn["calls"], "empty": turn.get("empty")})
        if not turn["calls"]:
            empty_turns += 1
            if empty_turns > 3:
                stop = "no submission"
                break
            provider.nudge("Continue. Use run_python to work, and call submit_answer with the final JSON answer when you are done.")
            transcript.append({"role": "user", "text": "[nudge to continue]"})
            continue
        empty_turns = 0  # a turn with tool calls resets the patience counter
        results = []
        for call in turn["calls"]:
            if call["name"] == "submit_answer":
                answer = call["args"].get("answer")
                if not isinstance(answer, dict) or not answer:
                    # the model passed fields at the top level, a JSON string, or nothing:
                    # tell it the expected shape and let it retry instead of scoring an empty answer
                    results.append({"id": call["id"], "name": call["name"],
                                    "output": {"error": "submit_answer expects {\"answer\": {field: value, ...}}. Call it again with your answer fields inside \"answer\"."}})
                    answer = None
                    continue
                results.append({"id": call["id"], "name": call["name"], "output": {"status": "received"}})
                stop = "submitted"
            elif call["name"] == "run_python":
                calls_made += 1
                if calls_made > MAX_TOOL_CALLS:
                    output = {"error": "Tool-call limit reached. Call submit_answer now."}
                else:
                    output = run_python(work, str(call["args"].get("code", "")), calls_made)
                    if calls_made == MAX_TOOL_CALLS - 8:
                        output["note"] = "8 tool calls left. Wrap up and submit."
                results.append({"id": call["id"], "name": call["name"], "output": output})
            else:
                results.append({"id": call["id"], "name": call["name"], "output": {"error": "unknown tool"}})
        transcript.append({"role": "tool", "results": results})
        if stop == "submitted":
            break
        if calls_made > MAX_TOOL_CALLS + 3:
            stop = "tool-call limit"
            break
        provider.tool_results(results)

    result = {
        "model": provider.model,
        "question": question_dir.name,
        "answer": answer,
        "stop": stop,
        "tool_calls": calls_made,
        "seconds": round(time.time() - started),
        "seconds_lost_to_retries": round(retry_seconds() - retry_start),
        "max_seconds": MAX_SECONDS,
        "usage": usage,
        "system_variant": SYSTEM_VARIANT,
        "system_sha256": __import__("hashlib").sha256(system.encode()).hexdigest()[:16],
    }
    (run_dir / "transcript.json").write_text(json.dumps(transcript, indent=1, default=str))
    (run_dir / "result.json").write_text(json.dumps(result, indent=1, default=str))
    return result
