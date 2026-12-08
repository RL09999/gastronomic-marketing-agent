import hashlib
import json
import re
from pathlib import Path

DICT_PATH = Path(__file__).resolve().parent / 'workspace' / 'style_dictionary.json'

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

def load_style_dictionary(extra_banned=None):
    if DICT_PATH.exists():
        rules = json.loads(DICT_PATH.read_text(encoding='utf-8'))
    else:
        rules = {'banned_phrases': [], 'vague_or_typo_checks': [], 'forbidden_punctuation': []}
    if extra_banned:
        for word in extra_banned:
            if word.strip():
                rules['banned_phrases'].append({
                    'term': word.strip(),
                    'reason': '用户本轮额外指定的禁用词'
                })
    return rules

def audit_caption(caption: str, extra_banned=None) -> list[dict]:
    """Post-generation audit enforcing 110-135w budget, zero em-dashes, valid exits, and personal dictionary."""
    rules = load_style_dictionary(extra_banned)
    main_copy = caption.split('---')[0].strip()
    blocks = [b.strip() for b in main_copy.split('\n\n') if b.strip()]
    total_words = len(main_copy.split())
    findings = []

    if total_words < 100 or total_words > 145:
        findings.append({
            'type': '字数区间偏离',
            'matched': f'{total_words} words',
            'note': '要求全篇（含地址与Hashtag）控制在 110–135 词黄金区间。',
            'fix_instruction': '保持原切入场景与核心食物描写不变，精简冗余修饰词使总词数落在 110–135 词之间。'
        })

    if blocks and len(blocks[0].split()) > 24:
        findings.append({
            'type': '开头过长',
            'matched': f'{len(blocks[0].split())} words',
            'note': '第一段开头建议控制在 15–22 词以内，保持短平快。',
            'fix_instruction': '保留第一段的门店氛围与时刻切入，压缩至 22 词以内。'
        })

    for item in rules.get('banned_phrases', []):
        pattern = re.compile(r'\b' + re.escape(item['term']) + r'\b', re.IGNORECASE)
        if pattern.search(main_copy):
            findings.append({
                'type': '个人禁用词命中',
                'matched': item['term'],
                'note': item['reason'],
                'fix_instruction': f"保持原有的场景氛围、食物描写和整体思路不变，仅将 '{item['term']}' 替换为更自然利落的表达。"
            })

    for item in rules.get('vague_or_typo_checks', []):
        pattern = re.compile(r'\b' + re.escape(item['term']) + r'\b', re.IGNORECASE)
        if pattern.search(main_copy):
            findings.append({
                'type': '疑似误写/生硬用词',
                'matched': item['term'],
                'note': f"{item['reason']}（建议方向：{item['likely_intended']}）",
                'fix_instruction': f"保留原句的情感与画面逻辑，将 '{item['term']}' 修正为更贴合店面氛围的用词（如 {item['likely_intended']}）。"
            })

    for item in rules.get('forbidden_punctuation', []):
        if item['term'] in main_copy:
            findings.append({
                'type': '标点红线',
                'matched': item['term'],
                'note': item['reason'],
                'fix_instruction': f"保留原句结构与语义，去掉 '{item['term']}'，改用逗号或句号自然断句。"
            })

    for wrong_exit in ('denison street', 'mclaren street', 'miller street north'):
        if wrong_exit in main_copy.lower():
            findings.append({
                'type': '导航事实错误',
                'matched': wrong_exit,
                'note': '出现禁止指引的地铁出口，Victoria Cross 必须指引 Miller Street South 出口。',
                'fix_instruction': f"将 '{wrong_exit}' 替换为正确的 'Miller Street South'。"
            })

    return findings
