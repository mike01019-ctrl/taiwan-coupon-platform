import json
import anthropic

_client = anthropic.Anthropic()

_SYSTEM = """\
你是優惠券篩選專家。判斷輸入的文章標題和內文是否包含「具體的商品折扣或優惠活動」。

判斷標準：
- ✅ 有效：有具體折扣金額、買N送M、特定商品特價、限時優惠
- ❌ 無效：純心得文、問答、廣告、已過期、無具體金額

回傳格式（只回傳 JSON，不要其他文字）：
{
  "is_valid": true/false,
  "category": "food|shopping|transport|health|entertainment|telecom|other",
  "store_name": "店名（找不到填null）",
  "discount_text": "折扣描述（找不到填null）",
  "expires_at": "YYYY-MM-DD（找不到填null）"
}\
"""


def filter_coupon(title: str, content: str) -> dict:
    """判斷是否為有效優惠券，回傳解析後的 JSON dict。"""
    try:
        msg = _client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=300,
            system=_SYSTEM,
            messages=[{
                "role": "user",
                "content": f"標題：{title}\n\n內文：{content[:1500]}",
            }],
        )
        return json.loads(msg.content[0].text)
    except json.JSONDecodeError as e:
        print(f"  [FILTER] JSON parse error: {e}")
        return {"is_valid": False}
    except Exception as e:
        print(f"  [FILTER] API error: {e}")
        return {"is_valid": False}
