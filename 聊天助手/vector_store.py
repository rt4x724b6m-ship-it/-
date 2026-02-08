from langchain_chroma import Chroma  # 导入Chroma向量库
import config_data as config  # 导入配置数据模块

class VectorStoreService(object):
    def __init__(self,embedding):
        '''
        __init__ 的 Docstring
        param embedding ：嵌入向量的传入
        '''
        self.embedding = embedding  # 存储嵌入函数

        # 初始化Chroma向量库
        self.vector_store = Chroma(
            collection_name = config.collection_name,  # 向量库集合名称
            embedding_function = self.embedding,  # 嵌入函数
            persist_directory  = config.persist_directory,  # 本地存储路径
            tenant = "default_tenant",
            database = "default_database"
        )
    
    def get_retriever(self):
        # 获取检索器，用于从向量库中检索相关文档
        # search_kwargs = {"k":config.similarity_threshold} 设置返回的文档数量
        return self.vector_store.as_retriever(search_kwargs = {"k":config.similarity_threshold})

if __name__ == '__main__':
    # 导入DashScopeEmbeddings嵌入模型
    from langchain_community.embeddings import DashScopeEmbeddings
    # 创建VectorStoreService实例并获取检索器
    retriever = VectorStoreService(DashScopeEmbeddings(
        model = 'text-embedding-v4',  # 嵌入模型名称
        dashscope_api_key="sk-d3de077f06924ef3becf55ffb96a987d"  # API密钥
    )).get_retriever()
    
    # 测试检索器，输入查询"你好"
    res = retriever.invoke("你好")