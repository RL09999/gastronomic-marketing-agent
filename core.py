import hashlib
import json

FIELDS = {
    'brand': '品牌介绍及来源（例如官网链接与相关原文）',
    'menu': '相关菜单或产品事实（附来源）',
    'campaign': '活动目标、日期、适用门店及活动规则（附来源；无活动请说明）',
    'post_plan': '平台、受众、帖子目的及计划（附来源）',
}

def next_gap(data):
    return next((label for key, label in FIELDS.items() if not data.get(key, '').strip()), None)

def fingerprint(data):
    return hashlib.sha256(json.dumps(data, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def text_answer(message):
    content = message.content
    if isinstance(content, str):
        return content
    return '\n'.join(part.get('text', '') for part in content if isinstance(part, dict) and part.get('type') == 'text')
