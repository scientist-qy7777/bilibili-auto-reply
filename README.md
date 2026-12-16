# Bilibili Auto Like & Reply (private)
自己视频新一级评论自动点赞+回复。基于 bilibili-api-python。
## 使用
1. Secrets 填 BILI_SESSDATA / BILI_JCT / BILI_BUVID3 / BILI_UID（浏览器 bilibili.com Cookies 里取，本人填）
2. Actions 手动跑 dry_run=1 看日志选了哪些评论
3. 确认无误 dry_run=0 真跑一次
4. 再启用 workflow 里 schedule（每30分钟，每次最多5条）
风险：非官方接口，海外IP可能触发风控；限速已内置，勿调高频率。
