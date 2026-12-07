import json
import streamlit as st
from core import next_gap, fingerprint
from agent import run_task

st.set_page_config(page_title='Gastronomic Marketing Studio', layout='wide')
st.title('Gastronomic Marketing Studio')
st.caption('单品牌试验版 · 本次会话暂存 · 请下载成果 · 不自动发布')
st.info('仅输入获授权的资料。原型没有联网搜索、视觉分析或持久数据库。来源必须随原文提供。')
with st.sidebar:
    st.header('1. 品牌与资料')
    brand_name = st.text_input('品牌名称', 'Pilot brand')
    brand = st.text_area('品牌故事 / 战略 + 来源', height=110)
    menu = st.text_area('菜单 / 食材 + 来源', height=110)
    culture = st.text_area('文化资料 / 品牌体现 + 来源（可选）', height=100)
    images = st.text_area('图片 ID / 人工描述 / 授权（可选）', height=100)
    preferences = st.text_area('已确认写作偏好 / 历史文案（可选）')
    language = st.selectbox('文案语言', ['Australian English', 'Chinese', 'English and Chinese'])
st.header('2. 当前 Campaign')
campaign = st.text_area('Campaign Brief + 来源', height=120)
post_plan = st.text_area('Social Media Plan + 来源', height=100)
data = dict(brand_name=brand_name, brand=brand, menu=menu, culture=culture, images=images,
            preferences=preferences, language=language, campaign=campaign, post_plan=post_plan)
key = fingerprint(data)
if st.session_state.get('key') != key:
    for name in ('analysis', 'draft', 'approved', 'final', 'edited_copy', 'feedback_reason', 'learned_rule'):
        st.session_state.pop(name, None)
    st.session_state['key'] = key

def call(task, analysis=''):
    try:
        with st.spinner('Agent 正在处理本次任务…'):
            return run_task(task, data, analysis)
    except Exception as exc:
        st.error(f'运行失败：{type(exc).__name__}。在开发终端检查配置；不要分享 API Key。')
        return None

gap = next_gap(data)
if gap:
    st.warning('下一项资料：' + gap)
    st.caption('理由：它是当前创作准备所缺少的最先决材料。可粘贴原文、链接和人工确认摘要。')
if st.button('检查品牌知识缺口', disabled=not bool(brand.strip())):
    result = call('Use brand-understanding skill. Summarise sourced facts, then request one most useful missing item; no writing.')
    if result:
        st.markdown(result)
st.header('3. Campaign Analyst')
if st.button('分析活动', disabled=bool(gap)):
    result = call('Use campaign-analysis skill. Produce a Creative Brief with evidence, unknowns, proposed angles and a clear readiness verdict.')
    if result:
        st.session_state['analysis'] = result
        for name in ('draft', 'approved', 'final', 'edited_copy', 'feedback_reason', 'learned_rule'):
            st.session_state.pop(name, None)
if st.session_state.get('analysis'):
    st.markdown(st.session_state['analysis'])
    st.checkbox('我已检查事实、活动条件与创作依据，允许进入写作', key='approved')
st.header('4. Social Media Writer')
if st.button('生成文案', disabled=not st.session_state.get('approved', False)):
    result = call('Use social-media-writing skill. Write one platform-appropriate post and a separate source/visual note. If critical information is still missing, request it rather than drafting.', st.session_state['analysis'])
    if result:
        st.session_state['draft'] = result
        for name in ('final', 'edited_copy', 'feedback_reason', 'learned_rule'):
            st.session_state.pop(name, None)
if st.session_state.get('draft'):
    st.markdown(st.session_state['draft'])
    edited = st.text_area('人工编辑：填写最终候选文案（请勿包含分析备注）', key='edited_copy', height=150)
    reason = st.text_area('修改原因（可选）', key='feedback_reason')
    rule = st.text_area('经确认可复用的写作偏好（可选）', key='learned_rule')
    if st.button('确认最终稿并记录反馈', disabled=not edited.strip()):
        st.session_state['final'] = {'edited': edited, 'reason': reason, 'confirmed_preference': rule}
    if st.session_state.get('final'):
        record = {'inputs': data, 'analysis': st.session_state['analysis'], 'draft': st.session_state['draft'], 'human_review': st.session_state['final']}
        st.download_button('下载任务记录 JSON', json.dumps(record, ensure_ascii=False, indent=2), 'campaign-record.json', 'application/json')
        st.caption('下载的是审核记录，不代表已发布。下次可将已确认偏好粘贴到资料栏。')
