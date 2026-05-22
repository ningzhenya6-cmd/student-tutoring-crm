import json
from anthropic import Anthropic
from config import Config

_client = None


def _get_client():
    global _client
    if _client is None:
        _client = Anthropic(api_key=Config.ANTHROPIC_API_KEY)
    return _client


def extract_customer_info(text: str) -> dict:
    client = _get_client()
    prompt = f"""从以下留学生辅导咨询对话/信息中，提取关键客户信息。返回纯JSON，不要markdown代码块。

返回格式：
{{
  "name": "",
  "phone": "",
  "wechat": "",
  "country": "",
  "school": "",
  "grade": "",
  "subjects": "",
  "budget": "",
  "source": "",
  "stage": "",
  "intake_date": "",
  "notes": ""
}}

提取规则：
- name: 学生姓名
- phone: 手机号
- wechat: 微信号
- country: 留学目标国家（如澳洲、英国、美国、加拿大等）
- school: 学校名称
- grade: 年级（如大一、研一、高中等）
- subjects: 需要辅导的科目，多个用逗号分隔
- budget: 预算范围
- source: 获客渠道，只填：抖音/视频号/小红书/其他
- stage: 转化阶段，根据对话内容判断：咨询/需求分析/试听/跟单/成交/流失
- intake_date: 录入日期或对话中提到的日期，格式YYYY-MM-DD
- notes: 其他重要备注信息（如特殊需求、痛点、家长态度等）
- 没有信息的字段留空字符串""
- 只返回JSON，不要任何其他文字

对话内容：
{text}"""

    resp = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        temperature=0,
        messages=[{"role": "user", "content": prompt}],
    )

    content = resp.content[0].text.strip()
    if content.startswith("```"):
        content = content.split("\n", 1)[1].rsplit("\n", 1)[0]
    return json.loads(content)
