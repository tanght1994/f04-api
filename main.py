import os
import re
import socket

import httpx
from fastapi import FastAPI
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field

F03_API_URL = os.environ["F03_API_URL"]

# 超时必须比上一层调用方的短，上一层才能收到这里的报错，而不是自己先超时
client = httpx.AsyncClient(timeout=4)

app = FastAPI(title="f04 字数统计")


class TextIn(BaseModel):
    text: str = Field(max_length=100_000)


# 只给 K8s 探针直接访问 Pod 用，不经过 Ingress，所以不放在 /api 下
@app.get("/healthz")
def healthz():
    return {"status": "ok"}


@app.get("/api/info")
def info():
    return {"product": "f04 字数统计", "env": os.environ.get("APP_ENV", "local"), "pod": socket.gethostname()}


@app.post("/api/stats")
def stats(body: TextIn):
    text = body.text
    return {
        "chars": len(text),
        "chars_no_space": len(re.sub(r"\s", "", text)),
        "chinese": len(re.findall(r"[\u4e00-\u9fff]", text)),
        "english_words": len(re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", text)),
        "lines": len(text.splitlines()),
    }


@app.get("/api/complex_call", response_class=PlainTextResponse)
async def complex_call():
    try:
        r = await client.get(f"{F03_API_URL}/api/complex_call")
    except httpx.HTTPError as e:
        return PlainTextResponse(f"f04 调用 f03 失败: {type(e).__name__} {e}", status_code=502)
    if r.status_code != 200:
        return PlainTextResponse(f"f04 调用 f03 失败: HTTP {r.status_code} {r.text}", status_code=502)
    return f"i-am-f04-call-[{r.text}]"
