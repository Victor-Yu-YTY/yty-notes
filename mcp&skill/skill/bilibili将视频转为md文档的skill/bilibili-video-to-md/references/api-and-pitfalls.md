# B 站 API 速查与踩坑记录

遇到链接解析失败、代理错误、试看判定时读取本文件。

## 常用 API 端点

| 用途 | 端点 |
| --- | --- |
| 视频元数据 | `https://api.bilibili.com/x/web-interface/view?bvid=<BV>` |
| 播放流（DASH） | `https://api.bilibili.com/x/player/playurl?bvid=<BV>&cid=<cid>&qn=64&fnval=16&fourk=0` |
| 字幕列表 | `https://api.bilibili.com/x/player/v2?bvid=<BV>&cid=<cid>` |
| AI 总结（需登录） | `https://api.bilibili.com/x/web-interface/view/conclusion/get?bvid=<BV>&cid=<cid>` |
| 关键词搜索 | `https://api.bilibili.com/x/web-interface/search/type?search_type=video&keyword=<词>` |
| 短链解析 | `curl -s -o /dev/null -w '%{url_effective}\n' -L "<b23.tv短链>"` |

请求时带 `User-Agent: Mozilla/5.0` 和 `Referer: https://www.bilibili.com/video/<BV>`。

## 试看判定的可靠方法

`playurl` 的返回有两种形态：

1. **DASH 格式（好）**：`data.dash.audio` 是数组 → 有独立音轨，选 `bandwidth` 最大的 `baseUrl` 下载，可得完整音频。
2. **老式 MP4 分段（`data.durl`）**：检查——
   - `len(durl) == 1` 且该段 `length ≈ 180000 ms`
   - 同时 `data.timelength` 远大于 180 秒（如 960000 ms）
   - 且无 `dash.audio`
   - → **试看限制**。接口只放行前 3 分钟，不要浪费时间尝试改片段编号、加 Cookie、换平台参数、yt-dlp、页面内嵌 playinfo——这些在实战中全部失败过。
   - 正确做法：下载这 180 秒转录，或在有权限的客户端看完整版后再处理，文档中如实标注范围。

**快速自检**：先跑 `scripts/probe_video.py <BV号>`，它会打印上述判定。

## 代理 502 与网络兜底

- 症状：`curl` 访问 `api.bilibili.com` 返回 `curl: (56) Received HTTP code 502 from proxy after CONNECT`。
- 兜底顺序：
  1. 用 **WebFetch** 工具请求同一 API URL（走不同网络通道，通常可用），让它返回原始 JSON 里的具体字段。
  2. 仍失败时，用 WebFetch 请求 `https://r.jina.ai/<目标URL>` 让第三方代理抓取。
  3. 短链解析失败时，用 WebFetch 请求 `b23.tv` 短链让它报最终 URL；或用 WebSearch / B 站搜索页按标题找到 BV 号。
- 音频 CDN（`upos-sz-*.bilivideo.com`）的 `curl` 下载通常不受 502 影响。

## URL 转义陷阱

WebFetch 返回的 JSON 里，`baseUrl` 中的 `&` 常被转成 `\u0026`：

```
...m4s?e=xxx\u0026og=hw\u0026platform=pc...
```

拼进 `curl` 命令前必须替换回真正的 `&`，否则参数解析错误、下载到错误内容：

```bash
URL=$(echo "$RAW" | sed 's/\\u0026/\&/g')
curl -sS -L "$URL" -H "User-Agent: Mozilla/5.0" -H "Referer: https://www.bilibili.com/video/<BV>" -o audio.m4a
```

## 音频下载与路径

- URL 用**单引号**包裹，避免 shell 把 `&` 当后台符号。
- 下载后校验大小：合理值 ≈ `bandwidth(bps) × duration(s) / 8`。例：106546 bps × 1031 s / 8 ≈ 13.7 MB。若只有几 MB 而视频很长，多半只拿到片段。
- Git Bash 下 `/tmp` 映射到 `C:\Users\<用户>\AppData\Local\Temp\`。用 `cd /tmp/xxx && pwd -W` 拿 Windows 路径；`AudioTranscribe` 等工具要求本地绝对路径，传 `/tmp/...` 会失败。
- 文件扩展名用 `.m4a`（即使源是 `.m4s`），部分转录工具按扩展名识别。

## 转录质量处理

- 通读逐字稿，标出前后矛盾处：按上下文逻辑一致性修正，并在笔记里加一句说明（例："音频讲顶部巨阳时说'多头割肉'，与上下文'逼空空头投降'不一致，按逻辑一致性处理为'空头回补'"）。
- 专有名词、数字、外语易错，笔记中注明"以原片为准"。
- 时间戳可用于定位视频章节，帮助分章节整理。

## av/bv 转换（备用）

从合集/老链接拿到纯数字 `aid` 时，可转 BV 号。注意：有些合集里显示的编号不是标准 aid（实测转换失败），此时改用 `ugc_season` 接口拿 `episodes[].arc.bvid`，或用搜索接口核对。

```python
table = 'fZodR9XQDSUm21yCkr6zBqiveYah8bt4xsWpHnJE7jL5VG3guMTKNPAwcF'
s = [11, 10, 3, 8, 4, 6]
xor, add = 177451812, 8728348608
def av2bv(aid):
    x = (int(aid) ^ xor) + add
    r = list('BV1  4 1 7  ')
    for i in range(6):
        r[s[i]] = table[x // 58**i % 58]
    return ''.join(r)
```

## 内容可靠性的经验提醒

- 视频引用的数据（如"某 ETF 十年回报 X%"）多为第三方口径，笔记中应标注"视频引用的第三方数据，需核实原文"。
- 遇到明显带有引流/卖课倾向的内容，整理时保持客观，并在给用户的回复里提示其立场。
- 用户偏好：不要额外做"关键数字速查表"章节，把数字融入正文即可。
