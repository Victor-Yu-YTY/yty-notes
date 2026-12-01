#!/usr/bin/env python3
"""解析 b23.tv 短链，或从任意文本中提取 BV 号。

用法：
    python resolve_link.py https://b23.tv/xxxxx
    python resolve_link.py --extract "看这个视频 https://b23.tv/xxx 或 BV1Ri596EE7U"

依赖：仅 Python 标准库。
说明：代理 502 时脚本可能失败，改用 WebFetch 请求同一 URL 兜底。
"""
import re
import sys
import urllib.request
import urllib.error

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

BV_RE = re.compile(r"BV[0-9A-Za-z]{10}")


def resolve_short(url):
    """跟随短链重定向，返回最终 URL。"""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.geturl()
    except Exception as exc:
        return "[解析失败] %s" % exc


def extract_bv(text):
    return sorted(set(BV_RE.findall(text)))


def main():
    if len(sys.argv) < 2:
        print("用法: python resolve_link.py <URL> | python resolve_link.py --extract <文本>")
        sys.exit(1)

    arg = sys.argv[1]
    if arg == "--extract":
        if len(sys.argv) < 3:
            print("请在 --extract 后提供文本")
            sys.exit(1)
        bvs = extract_bv(sys.argv[2])
        print("提取到 BV 号:" if bvs else "未找到 BV 号")
        for bv in bvs:
            print(" ", bv)
        return

    if "b23.tv" in arg:
        final = resolve_short(arg)
        print("最终 URL:", final)
        bvs = extract_bv(final)
        print("BV 号:", bvs[0] if bvs else "未找到（可能需 WebFetch 兜底）")
    elif "bilibili.com" in arg:
        bvs = extract_bv(arg)
        print("BV 号:", bvs[0] if bvs else "未找到")
    else:
        bvs = extract_bv(arg)
        print("BV 号:", bvs if bvs else "未找到任何 BV 号")


if __name__ == "__main__":
    main()
