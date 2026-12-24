#!/usr/bin/env python3
"""Send a review prompt to LLM_CHANNEL gpt-6.3-REVIEWER_LLM (streaming), with retries.
用法: python3 REVIEWER_LLM63_send.py <prompt.md> <out.md> [effort=max]
复制自 AGENT_ROLE/scripts/sol_review_any.py，仅改 MODEL / provider 选择 / max_tokens。
"""
import json, re, sys, time, http.client, os
import yaml

KEY_SOURCE = '/home/ubuntu/.hermes/profiles/AGENT_ROLE/config.yaml'
BASE = 'https://LLM_CHANNEL'
PROXY = ('127.0.0.1', PORT)
UA = 'curl/8.7.1'
MODEL = 'gpt-6.3-REVIEWER_LLM'


def get_key():
    cfg = open(KEY_SOURCE).read()
    m = re.search(r'custom_providers:\s*\n((?:- .*\n|\s+.*\n)*)', cfg)
    providers = yaml.safe_load('custom_providers:\n' + m.group(1))['custom_providers']
    cand = [x for x in providers if 'REVIEWER_LLM' in str(x.get('name', '')).lower()]
    if not cand:
        raise RuntimeError('no REVIEWER_LLM provider in config.yaml')
    p = cand[0]
    return p.get('api_key') or p.get('key')


def stream_call(key, prompt, out_fh, reasoning_effort, max_tokens=32000, timeout_s=3600):
    conn = http.client.HTTPConnection(PROXY[0], PROXY[1], timeout=timeout_s)
    body = json.dumps({
        'model': MODEL,
        'messages': [
            {'role': 'system', 'content': '你是独立的生物信息学与统计方法学审稿人，也是单细胞注释资源/方法学论文的资深审稿人。以最高标准、最大思考强度独立判断，不预设任何结论。请用中文回答。'},
            {'role': 'user', 'content': prompt}],
        'reasoning_effort': reasoning_effort,
        'max_tokens': max_tokens,
        'stream': True,
    }).encode()
    conn.request('POST', f'{BASE}/v1/chat/completions', body=body, headers={
        'User-Agent': UA, 'Authorization': f'Bearer {key}', 'Content-Type': 'application/json'})
    resp = conn.getresponse()
    if resp.status != 200:
        raise RuntimeError(f'HTTP {resp.status}: {resp.read(2000)[:300]}')
    buf, content, reasoning, term = b'', '', '', False
    for chunk in iter(lambda: resp.read(4096), b''):
        buf += chunk
        while b'\n' in buf:
            line, buf = buf.split(b'\n', 1)
            line = line.strip()
            if not line.startswith(b'data:'):
                continue
            data = line[5:].strip()
            if data == b'[DONE]':
                term = True
                break
            try:
                j = json.loads(data)
            except Exception:
                continue
            delta = j.get('choices', [{}])[0].get('delta', {})
            rc = delta.get('reasoning_content') or ''
            c = delta.get('content') or ''
            if rc:
                reasoning += rc
            if c:
                content += c
                out_fh.write(c)
                out_fh.flush()
        if term:
            break
    if not term:
        raise RuntimeError('stream ended without [DONE]')
    return content, reasoning


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    prompt_file, out_file = sys.argv[1], sys.argv[2]
    reasoning_effort = sys.argv[3] if len(sys.argv) > 3 else 'max'
    prompt = open(prompt_file).read()
    key = get_key()
    t0 = time.time()
    for attempt in range(1, 5):
        try:
            with open(out_file, 'w') as fh:
                content, reasoning = stream_call(key, prompt, fh, reasoning_effort)
            print(f'OK attempt={attempt} chars={len(content)} reasoning={len(reasoning)} secs={time.time()-t0:.0f}', flush=True)
            return 0
        except Exception as e:
            tail = ''
            try:
                partial = open(out_file).read()
                tail = partial[-200:]
                if partial.strip():
                    with open(f"{out_file}.attempt{attempt}.partial", "w") as pf:
                        pf.write(partial)
            except Exception:
                pass
            print(f'FAIL attempt={attempt} {type(e).__name__}: {str(e)[:200]} partial_tail={tail!r}', flush=True)
            time.sleep(120)
    return 1


if __name__ == '__main__':
    sys.exit(main())
