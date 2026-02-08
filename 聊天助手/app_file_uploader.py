import streamlit as st  # 导入streamlit库，用于创建Web界面
import time  # 导入time模块，用于添加延时
from knowledge_base import KnowledgeBaseService  # 导入KnowledgeBaseService类，用于知识库操作

# 设置页面标题
st.title("知识库更新")

# 创建文件上传组件，用于上传txt文件
uploader_file = st.file_uploader(
    "请上传txt文件",  # 上传提示文本
    type=['txt'],  # 允许上传的文件类型
    accept_multiple_files=False  # 不允许批量上传
)

# 检查会话状态中是否存在service对象，如果不存在则创建
if 'service' not in st.session_state:
    st.session_state["service"] = KnowledgeBaseService()

# 如果上传了文件
if uploader_file is not None:
    # 获取文件名
    file_name = uploader_file.name
    # 获取文件类型
    file_type = uploader_file.type
    # 计算文件大小（转换为KB）
    file_size = uploader_file.size / 1024

    # 显示文件信息
    st.subheader(f"文件名{file_name}")
    st.write(f"文件类型{file_type}| 文件大小{file_size:.2f}KB")

    # 读取文件内容并解码为字符串
    text = uploader_file.getvalue().decode('utf-8')

    # 显示加载动画
    with st.spinner('载入知识库中...'):
        time.sleep(1)  # 添加1秒延时，增强用户体验

        # 调用知识库服务的upload_by_str方法上传文本
        result = st.session_state["service"].upload_by_str(text, file_name)
        # 显示上传结果
        st.write(result)
