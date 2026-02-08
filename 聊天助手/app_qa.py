import streamlit as st
import time
import os
import uuid
import shutil
from rag import RagService
import config_data as config
from file_history_store import get_history
from langchain_core.messages import HumanMessage, AIMessage

# Helper functions
def get_all_sessions():
    """获取所有会话ID，按修改时间排序"""
    if not os.path.exists('./chat_history'):
        return []
    files = os.listdir('./chat_history')
    # 按修改时间排序，最新的排在最前面
    return sorted(files, key=lambda x: os.path.getmtime(os.path.join('./chat_history', x)), reverse=True)

def load_messages_from_history(session_id):
    """从文件加载历史消息"""
    history = get_history(session_id)
    messages = []
    for msg in history.messages:
        # 判断消息类型是人类消息还是AI消息
        if isinstance(msg, HumanMessage):
            messages.append({'role': 'user', 'content': msg.content})
        elif isinstance(msg, AIMessage):
            messages.append({'role': 'assistant', 'content': msg.content})
    return messages

def get_session_title(session_id):
    """根据会话ID获取显示标题（第一条用户消息的前6个字）"""
    try:
        # 如果是当前会话且session_state中有消息，直接用内存中的
        if session_id == st.session_state.get('current_session_id') and 'message' in st.session_state:
            messages = st.session_state['message']
        else:
            # 否则从文件加载
            messages = load_messages_from_history(session_id)
            
        # 查找第一条用户消息
        for msg in messages:
            if msg['role'] == 'user':
                content = msg['content']
                return content[:6] + ("..." if len(content) > 6 else "")
        
        return "新对话"
    except Exception:
        return "未命名会话"

def delete_session(session_id):
    """删除指定会话"""
    file_path = os.path.join('./chat_history', session_id)
    if os.path.exists(file_path):
        os.remove(file_path)
    # 如果删除的是当前会话，需要清理状态
    if session_id == st.session_state.get('current_session_id'):
        del st.session_state['current_session_id']
        del st.session_state['message']

# 初始化会话状态
if 'current_session_id' not in st.session_state:
    # 尝试加载最近的会话，如果没有则创建新会话
    sessions = get_all_sessions()
    if sessions:
        st.session_state['current_session_id'] = sessions[0]
    else:
        st.session_state['current_session_id'] = str(uuid.uuid4())

# 初始化RAG服务
if 'rag' not in st.session_state:
    st.session_state['rag'] = RagService()

# 如果当前会话的消息尚未加载，则从文件加载
if 'message' not in st.session_state:
    if st.session_state['current_session_id']:
        st.session_state['message'] = load_messages_from_history(st.session_state['current_session_id'])
    
    if not st.session_state.get('message'):
        st.session_state['message'] = [{'role':'assistant','content':'你好，有什么可以帮助你'}]

# 侧边栏
with st.sidebar:
    st.title("🗂️ 聊天记录")
    
    # 新建对话按钮
    if st.button("➕ 新建对话", use_container_width=True):
        st.session_state['current_session_id'] = str(uuid.uuid4())
        st.session_state['message'] = [{'role':'assistant','content':'你好，有什么可以帮助你'}]
        st.rerun()
    
    st.divider()
    
    sessions = get_all_sessions()
    if sessions:
        st.markdown("### 🕒 历史会话")
        
        display_sessions = sessions.copy()
        # If current session is new and not in the list (not saved yet), add it to the top
        if st.session_state['current_session_id'] not in display_sessions:
            display_sessions.insert(0, st.session_state['current_session_id'])
            
        for session_id in display_sessions:
            col1, col2 = st.columns([0.85, 0.15])
            with col1:
                title = get_session_title(session_id)
                # 确定按钮样式
                is_current = session_id == st.session_state['current_session_id']
                if st.button(title, key=f"sel_{session_id}", use_container_width=True, type="primary" if is_current else "secondary"):
                    if not is_current:
                        st.session_state['current_session_id'] = session_id
                        st.session_state['message'] = load_messages_from_history(session_id)
                        if not st.session_state['message']:
                             st.session_state['message'] = [{'role':'assistant','content':'你好，有什么可以帮助你'}]
                        st.rerun()
            with col2:
                if st.button("🗑️", key=f"del_{session_id}", help="删除此会话"):
                    delete_session(session_id)
                    st.rerun()

# 主界面
st.title("🤖 聊天助手")
# st.caption(f"当前会话 ID: {st.session_state['current_session_id']}") # 可选：调试信息
st.divider()   #分隔符

# 显示消息
for message in st.session_state['message']:
    # 根据角色选择头像图标
    role_icon = "👤" if message['role'] == 'user' else "🤖"
    st.chat_message(message['role'], avatar=role_icon).write(message['content'])

prompt = st.chat_input("请输入你的问题...")

if prompt:
    #在页面输出用户的提问
    st.chat_message('user', avatar="👤").write(prompt)
    st.session_state['message'].append({'role':'user','content':prompt})

    ai_res_list = []
    
    # 准备包含当前会话ID的会话配置
    current_session_config = config.session_config.copy()
    current_session_config['configurable']['session_id'] = st.session_state['current_session_id']
    
    with st.spinner('ai思考中...'):
        res_stream = st.session_state['rag'].chain.stream({'input':prompt}, current_session_config)
       
        full_response = st.chat_message('assistant', avatar="🤖").write_stream(res_stream)
        
        # 将回复添加到会话状态
        st.session_state['message'].append({'role':'assistant','content':full_response})
