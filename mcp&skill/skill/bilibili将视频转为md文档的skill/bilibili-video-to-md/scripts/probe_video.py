#!/usr/bin/env python3
"""探测 B 站视频的元数据与播放流，自动判断是否试看限制。

用法：
    python probe_video.py <BV号>
    python probe_video.py BV1Ri596EE7U

依赖：仅 Python 标准库。
说明：若网络经代理返回 502，本脚本会失败；改用 WebFetch 请求同样 API 即可。
"""
import sys
import json
import urllib.request

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"


def get_json(url, referer=None):
    headers = {"User-Agent": UA}
    if referer:
        headers["Referer"] = referer
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def probe(bvid):
    ref = "https://www.bilibili.com/video/" + bvid
    view = get_json(
        "https://api.bilibili.com/x/web-interface/view?bvid=" + bvid, ref
    )
    if view.get("code") != 0:
        print("[错误] 元数据获取失败:", view.get("message"))
        return

    d = view["data"]
    cid = d["cid"]
    dur = d["duration"]
    print("标题   :", d["title"])
    print("UP 主  :", d.get("owner", {}).get("name"))
    print("时长   : %d 秒 (%d 分 %d 秒)" % (dur, dur // 60, dur % 60))
    print("cid    :", cid)
    print("aid    :", d.get("aid"))

    play = get_json(
        "https://api.bilibili.com/x/player/playurl?bvid=%s&cid=%s&qn=64&fnval=16&fourk=0"
        % (bvid, cid),
        ref,
    )
    data = play.get("data", {})
    dash = data.get("dash") or {}
    audios = dash.get("audio") or []
    durl = data.get("durl") or []
    timelength = data.get("timelength", 0) / 1000.0

    print("\n=== 流探测 ===")
    if audios:
        best = sorted(audios, key=lambda a: -a.get("bandwidth", 0))[0]
        print("独立音轨   : %d 条" % len(audios))
        print("最高带宽   :", best.get("bandwidth"))
        est_mb = best.get("bandwidth", 0) * dur / 8 / 1024 / 1024
        print("预计大小   : %.1f MB" % est_mb)
        print("\n[判定] 完整可转录。最佳音轨 baseUrl（已把 \\u0026 还原为 &）：")
        print(best["baseUrl"].replace("\\u0026", "&"))
    elif durl:
        lens = [round(x.get("length", 0) / 1000.0) for x in durl]
        print("分段 MP4   : %d 段，各段时长 %s 秒" % (len(durl), lens))
        print("标称总时长 : %.0f 秒" % timelength)
        if len(durl) == 1 and lens[0] <= 200 and timelength > lens[0] * 2:
            print(
                "\n[判定] ⚠️ 疑似试看限制：只放行前 ~180 秒，"
                "无法获取完整内容。建议如实告知用户，只做残缺笔记或放弃。"
            )
        else:
            print("\n[判定] 分段格式，可下载各段拼接后转录。")
    else:
        print("[判定] 未找到可用流（可能需要登录/大会员，或接口被风控）。")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python probe_video.py <BV号>")
        sys.exit(1)
    probe(sys.argv[1].strip())
