"""B站自己视频新一级评论：点赞+回复。基于开源库 bilibili-api-python (GPL-3.0)。
凭据只从环境变量读 (GitHub Secrets): BILI_SESSDATA, BILI_JCT, BILI_BUVID3, BILI_UID
安全: 只处理自己视频、只一级评论、跳过敏感词、限速、每日上限、状态去重、DRY_RUN 默认开。
"""
import asyncio, json, os, random, sys, time
from bilibili_api import Credential, comment, user

DRY = os.environ.get("DRY_RUN", "1") == "1"
MAX_PER_RUN = int(os.environ.get("MAX_PER_RUN", "5"))
STATE = os.path.join(os.path.dirname(__file__), "state.json")
SKIP = ["微信","vx","qq","加我","赚钱","兼职","刷单","贷款","赌","色","私聊","链接","http","www.",".com",".cn",".top","网站","生成站","分享一下","求分享","广告","推广","代练","出售","价格","多少钱","政治","政府","领导"]
REPLIES = [
 "哈哈哈说得对，感谢观看！[doge]",
 "是啊，我当时看到也愣了一下[笑哭]感谢支持！",
 "哈哈这个角度我没想到，学到了[给心心]",
 "感谢观看！后面还有更精彩的，欢迎常来看看",
 "哈哈哈懂的都懂[doge]谢谢评论！",
 "确实，细节拉满了，感谢支持！",
]

def load_state():
    try: return json.load(open(STATE))
    except Exception: return {"done": []}

async def main():
    sess, jct, buvid, uid = (os.environ.get(k, "") for k in
        ["BILI_SESSDATA", "BILI_JCT", "BILI_BUVID3", "BILI_UID"])
    if not (sess and jct and uid):
        print("Missing Secrets: BILI_SESSDATA / BILI_JCT / BILI_UID"); return 1
    cred = Credential(sessdata=sess, bili_jct=jct, buvid3=buvid or None, dedeuserid=uid)
    me = await user.get_self_info(credential=cred)
    print("Logged in as:", me.get("name"), me.get("mid"))
    assert str(me.get("mid")) == str(uid), "UID mismatch, abort"
    state = load_state(); done = set(state["done"]); acted = 0
    u = user.User(uid=int(uid), credential=cred)
    videos = await u.get_videos(pn=1, ps=10)
    for v in videos.get("list", {}).get("vlist", []):
        if acted >= MAX_PER_RUN: break
        aid, title = v["aid"], v.get("title", "")
        page = await comment.get_comments_lazy(aid, comment.CommentResourceType.VIDEO,
                    order=comment.OrderType.TIME, credential=cred)
        for r in page.get("replies") or []:
            if acted >= MAX_PER_RUN: break
            rpid, text = r["rpid"], (r.get("content") or {}).get("message", "")
            author = (r.get("member") or {}).get("uname", "")
            if rpid in done or str((r.get("member") or {}).get("mid")) == str(uid): continue
            if len(text.strip()) < 2 or any(k in text.lower() for k in SKIP):
                print("skip:", author, text[:30]); done.add(rpid); continue
            reply = random.choice(REPLIES)
            print(f"{'[dry] ' if DRY else ''}{title[:20]} | {author}: {text[:40]} -> {reply}")
            if not DRY:
                c = comment.Comment(oid=aid, type_=comment.CommentResourceType.VIDEO,
                                    rpid=rpid, credential=cred)
                try: await c.like(True)
                except Exception as e: print("like failed:", e)
                await asyncio.sleep(random.uniform(20, 40))
                await comment.send_comment(reply, aid, comment.CommentResourceType.VIDEO,
                                           root=rpid, parent=rpid, credential=cred)
                await asyncio.sleep(random.uniform(40, 80))
            done.add(rpid); acted += 1
    state["done"] = sorted(done)[-5000:]
    json.dump(state, open(STATE, "w"))
    print(f"done, acted={acted}, dry={DRY}")
    return 0

if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
