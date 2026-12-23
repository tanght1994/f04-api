import os
import re
import socket

from fastapi import FastAPI
from pydantic import BaseModel, Field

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
