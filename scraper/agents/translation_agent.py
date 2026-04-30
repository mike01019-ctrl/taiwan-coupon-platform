import json
import os
from groq import Groq

_client = Groq(api_key=os.environ["GROQ_API_KEY"])
_MODEL = "llama-3.3-70b-versatile"

_SYSTEM = """\
你是台灣在地優惠券翻譯專家，服務對象是在台灣工作的外籍移工。

翻譯規則：
1. 店名保持原文不翻（7-ELEVEN、全聯、家樂福、PX Mart）
2. 金額格式保持不變（NT$100、100元）
3. 日期轉成 DD/MM/YYYY 格式
4. 用語要口語化，符合移工的日常用語
5. 不要翻譯品牌名稱（可樂、統一、光泉 → 保持中文或加括號注音）

只回傳 JSON，不要其他文字：
{
  "title_id": "印尼語標題",
  "title_vi": "越南語標題",
  "title_th": "泰語標題",
  "desc_id": "印尼語說明（50字內）",
  "desc_vi": "越南語說明（50字內）",
  "desc_th": "泰語說明（50字內）"
}\
"""


def translate_coupon(title: str, content: str) -> dict | None:
    """翻譯優惠券成三語，回傳解析後的 JSON dict；失敗回傳 None。"""
    try:
        resp = _client.chat.completions.create(
            model=_MODEL,
            messages=[
                {"role": "system", "content": _SYSTEM},
                {"role": "user", "content": f"標題：{title}\n\n內文：{content[:1500]}"},
            ],
            response_format={"type": "json_object"},
            max_tokens=600,
            temperature=0,
        )
        return json.loads(resp.choices[0].message.content)
    except json.JSONDecodeError as e:
        print(f"  [TRANSLATE] JSON parse error: {e}")
        return None
    except Exception as e:
        print(f"  [TRANSLATE] API error: {e}")
        return None
