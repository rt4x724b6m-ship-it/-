from vector_store import VectorStoreService  # 导入VectorStoreService类，用于向量存储和检索
from langchain_community.embeddings import DashScopeEmbeddings  # 导入DashScopeEmbeddings嵌入模型
import config_data as config  # 导入配置数据模块
from langchain_core.prompts import ChatPromptTemplate  # 导入ChatPromptTemplate，用于构建聊天提示
from langchain_community.chat_models import ChatTongyi  # 导入ChatTongyi聊天模型
from langchain_core.runnables import RunnablePassthrough  # 导入RunnablePassthrough，用于传递输入
from langchain_core.documents import Document  # 导入Document类，用于表示文档
from langchain_core.runnables.history import RunnableWithMessageHistory
from file_history_store import get_history
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnableLambda

def print_prompt(prompt):
    # 打印分隔线
    print('='*24)
    # 返回输入值，确保执行链能够继续传递
    return prompt

class RagService(object):
    def __init__(self):
        # 初始化向量存储服务
        self.vector_service = VectorStoreService(
            embedding = DashScopeEmbeddings(
                model = config.embedding_model_name,  # 嵌入模型名称
                dashscope_api_key="sk-d3de077f06924ef3becf55ffb96a987d"  # API密钥
            )
        )

        # 初始化聊天提示模板
        self.prompt_template = ChatPromptTemplate.from_messages(
            [
                # 系统消息，指定回答的参考资料
                ('system','以我提供的参考资料为主，见解和专业的回答用户问题。参考资料：{context}'),
                ('system','并且我提供用户的对话历史记录，如下：'),
                MessagesPlaceholder('history'),
                # 用户消息，包含用户的问题
                ('user','请回答用户提问：{input}')

            ]
        )

        # 初始化聊天模型
        self.chat_model = ChatTongyi(
            model_name = config.chat_model_name,  # 聊天模型名称
            dashscope_api_key="sk-d3de077f06924ef3becf55ffb96a987d"  # API密钥
        )

        # 构建执行链
        self.chain = self.__get_chain()

    def __get_chain(self):
        '''获取最终的执行链'''
        # 获取向量检索器
        retriever = self.vector_service.get_retriever()

        # 定义文档格式化函数
        def format_document(docs: list[Document]):
            # 如果没有检索到文档，返回提示信息
            if not docs:
                return '无相关参考资料'
            
            # 格式化检索到的文档
            formatted_str =''
            for doc in docs:
                # 添加文档内容和元数据
                formatted_str += f'文档和片段{doc.page_content}\n文档元数据：{doc.metadata}\n\n'
            return formatted_str
        def format_for_retriever(value):
            # 确保返回一个字符串
            if isinstance(value, dict):
                if 'input' in value:
                    if isinstance(value['input'], str):
                        return value['input']
                    elif isinstance(value['input'], dict) and 'input' in value['input']:
                        return value['input']['input']
            elif isinstance(value, str):
                return value
            # 如果都不是，返回一个默认字符串
            return str(value)

        # 构建执行链
        chain = (
            {
                'input': lambda x: x['input'],
                'history': lambda x: x['history'],
                'context': RunnableLambda(format_for_retriever) | retriever | format_document
            } | self.prompt_template | print_prompt | self.chat_model
        )

        conversation_chain =  RunnableWithMessageHistory(
            chain,
            get_history,
            input_messages_key = 'input',
            history_messages_key = 'history',
        )
        return conversation_chain

if __name__ == '__main__':
    #session_id配置
    session_config = {
        'configurable':{
        'session_id':'user001',
        }
    }
    # 测试RAG服务
    res = RagService().chain.invoke({'input':'春天穿什么'},session_config)  # 输入查询
    print(res)  # 打印回答