import json
import os
from groq import Groq

_client = Groq(api_key=os.environ["GROQ_API_KEY"])
_MODEL = "llama-3.3-70b-versatile"

_SYSTEM = """\
你是台灣商品折扣篩選專家。判斷文章是否包含「具體商品優惠或折扣」。

✅ 有效（以下任一即算）：
- 商品特價：「XX 特價 39 元」「本週 XX 只要 49 元」
- 買N送M：「買一送一」「買六送六」「加一元多一件」
- 折扣券：「滿100折50」「8折」「打折」「券後XX元」
- 本週/限時優惠：「本週特惠」「勞動節優惠 4/29~5/3」「限時特價」
- 集點換購：「買三件打95折」「加購優惠」
- 超商週優惠彙整文（標題含本週優惠）

❌ 無效：
- 純新品試吃心得（沒有折扣，只是評分介紹）
- 純問答文、公告、板規
- 捐血贈品、抽獎（無法直接購買的優惠）
- 已完全過期且無現在可用的資訊

只回傳 JSON，不要其他文字：
{
  "is_valid": true/false,
  "category": "food|shopping|transport|health|entertainment|telecom|other",
  "store_name": "店名（找不到填null）",
  "discount_text": "折扣描述，30字內（找不到填null）",
  "expires_at": "YYYY-MM-DD（找不到填null）"
}\
"""


def filter_coupon(title: str, content: str) -> dict:
    """判斷是否為有效優惠券，回傳解析後的 JSON dict。"""
    try:
        resp = _client.chat.completions.create(
            model=_MODEL,
            messages=[
                {"role": "system", "content": _SYSTEM},
                {"role": "user", "content": f"標題：{title}\n\n內文：{content[:1500]}"},
            ],
            response_format={"type": "json_object"},
            max_tokens=300,
            temperature=0,
        )
        return json.loads(resp.choices[0].message.content)
    except json.JSONDecodeError as e:
        print(f"  [FILTER] JSON parse error: {e}")
        return {"is_valid": False}
    except Exception as e:
        print(f"  [FILTER] API error: {e}")
        return {"is_valid": False}
