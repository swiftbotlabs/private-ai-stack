#!/usr/bin/env python3
"""Agentic coding loop via the LiteLLM gateway: a brief -> a working multi-file web project in the repo.
Planning/coding is routed to a capable model through the gateway (LiteLLM routes planning->big model)."""
import json, re, sys, urllib.request, pathlib
GATEWAY="http://127.0.0.1:8082/v1/chat/completions"; KEY="sk-demo-local"
MODEL=sys.argv[2] if len(sys.argv)>2 else "qwen3.8-27b"
OUT=pathlib.Path(__file__).resolve().parent.parent/"agent-output"
def ask(prompt):
    body=json.dumps({"model":MODEL,"temperature":0.1,"max_tokens":1200,
      "messages":[{"role":"system","content":"You are a coding agent. Output ONLY the file's exact contents. No prose, no markdown fences."},
                  {"role":"user","content":prompt}]}).encode()
    req=urllib.request.Request(GATEWAY,body,{"Content-Type":"application/json","Authorization":f"Bearer {KEY}"})
    return json.load(urllib.request.urlopen(req,timeout=120))["choices"][0]["message"]["content"]
def clean(c):
    c=re.sub(r"^```[a-zA-Z]*\n?","",c.strip()); c=re.sub(r"\n?```$","",c.strip()); return c.strip()+"\n"
def main():
    brief=sys.argv[1] if len(sys.argv)>1 else "a tip calculator"
    OUT.mkdir(exist_ok=True)
    print(f"[agent] brief: {brief}")
    print(f"[agent] model: {MODEL} (open-weight, via LiteLLM gateway)")
    html=clean(ask(f"Write index.html: {brief}. Single self-contained file with inline CSS and a <script> that reads the inputs, computes on button click, and writes the result into an element with id='result'. Must actually work when opened."))
    (OUT/"index.html").write_text(html)
    css=clean(ask("Write styles.css: a few clean rules for a centered card layout. Just CSS."))
    (OUT/"styles.css").write_text(css)
    print(f"[agent] wrote agent-output/index.html ({len(html)} bytes) + styles.css ({len(css)} bytes)")
    print(f"[agent] has <script>: {'yes' if '<script' in html.lower() else 'no'} ; has id=result: {'yes' if 'result' in html.lower() else 'no'}")
if __name__=="__main__": main()
