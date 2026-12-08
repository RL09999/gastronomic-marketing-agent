import json
import streamlit as st
from core import next_gap, fingerprint, audit_caption
from agent import run_task

st.set_page_config(page_title='Gastronomic Marketing Studio v2.0', layout='wide')
st.title('Gastronomic Marketing Studio (v2.0)')
st.caption('双轨输入 · 串行策略防撞车 · 并行结构化写作 · 后置词典审计')
st.info('仅输入获授权的资料。原型没有联网搜索、视觉分析或持久数据库。来源必须随原文提供。')

with st.sidebar:
    st.header('1. 静态品牌与门店底盘 (Fixed)')
    brand_name = st.text_input('品牌名称', 'MENSHO TOKYO')
    brand = st.text_area('品牌哲学 + 空间氛围（暖木/暖帘/木盘/日语问候/音乐）', height=120)
    menu = st.text_area('菜单原料与单品角色（附来源与单店限定标注）', height=130)
    culture = st.text_area('地址页脚 / 营业时间 / 核实地铁出口', height=100)
    images = st.text_area('图片 ID / 视觉描述 / 授权（可选）', height=80)
    preferences = st.text_area('已确认写作偏好 / 固定 Hashtags', height=80)
    banned_input = st.text_input('个人禁用词 / 纠错词典（逗号分隔）', 'slow down, flash, location, sentence')
    language = st.selectbox('文案语言', ['Australian English', 'Chinese', 'English and Chinese'])

st.header('2. 当期活动动态包 (Dynamic Campaign)')
campaign = st.text_area('Campaign Brief（时令节日、受众、商业机会如众口难调/Veggie）', height=110)
post_plan = st.text_area('Social Media Plan（平台、发帖数量、单店或双店模式）', height=90)

data = dict(
    brand_name=brand_name, brand=brand, menu=menu, culture=culture,
    images=images, preferences=preferences, banned_words=banned_input,
    language=language, campaign=campaign, post_plan=post_plan
)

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

st.header('3. Campaign Strategist（战略拆解与防撞车蓝图）')
if st.button('分析活动', disabled=bool(gap)):
    result = call('Use campaign-analysis skill. Walk through the 4-step reasoning chain for each planned post (Food Fact -> Season & Audience -> Commercial Opportunity -> 3-Part Narrative Arc) and mark readiness.')
    if result:
        st.session_state['analysis'] = result
        for name in ('draft', 'approved', 'final', 'edited_copy', 'feedback_reason', 'learned_rule'):
            st.session_state.pop(name, None)

if st.session_state.get('analysis'):
    st.markdown(st.session_state['analysis'])
    st.checkbox('我已检查事实、活动条件与起承合主线，允许进入写作', key='approved')

st.header('4. Social Media Writer（110–135词氛围成稿 + 后置词典审计）')
if st.button('生成文案', disabled=not st.session_state.get('approved', False)):
    result = call('Use social-media-writing skill. Write the 110-135 word 5-block caption(s) based on the approved strategy, then run the final dictionary audit at the bottom.', st.session_state['analysis'])
    if result:
        st.session_state['draft'] = result
        for name in ('final', 'edited_copy', 'feedback_reason', 'learned_rule'):
            st.session_state.pop(name, None)

if st.session_state.get('draft'):
    st.markdown(st.session_state['draft'])
    extra_banned = [w.strip() for w in banned_input.split(',') if w.strip()]
    findings = audit_caption(st.session_state['draft'], extra_banned=extra_banned)
    if findings:
        st.warning('后置个人词典与规则检查发现以下提示：')
        for f in findings:
            st.write(f"- **{f['type']}** (`{f['matched']}`): {f['note']} -> {f['fix_instruction']}")
    else:
        st.success('后置词典与字数检查通过（0 违规项）。')

    edited = st.text_area('人工编辑：填写最终候选文案（请勿包含分析备注）', key='edited_copy', height=160)
    reason = st.text_area('修改原因（可选）', key='feedback_reason')
    rule = st.text_area('经确认可复用的写作偏好 / 新增禁用词（可选）', key='learned_rule')
    if st.button('确认最终稿并记录反馈', disabled=not edited.strip()):
        st.session_state['final'] = {'edited': edited, 'reason': reason, 'confirmed_preference': rule}
    if st.session_state.get('final'):
        record = {'inputs': data, 'analysis': st.session_state['analysis'], 'draft': st.session_state['draft'], 'human_review': st.session_state['final']}
        st.download_button('下载任务记录 JSON', json.dumps(record, ensure_ascii=False, indent=2), 'campaign-record.json', 'application/json')
        st.caption('下载的是审核记录，不代表已发布。下次可将已确认偏好或新增禁用词粘贴到侧边栏。')
