import os  # 导入os模块，用于文件和目录操作

# MD5值存储路径，用于记录已上传的文本MD5值，避免重复上传
md5_path = "./md5.text"

# 向量库集合名称，用于在Chroma中标识不同的向量集合
collection_name = "rag"
# 向量库本地存储路径，用于持久化存储向量数据
persist_directory = "./chroma_db"

# 文本分割参数
chunk_size = 1000  # 分割后的文本段的最大长度
chunk_overlap = 100  # 连续文本段之间的字符重叠数量，用于保持上下文连贯性
# 文本分割的分隔符列表，按照优先级从高到低排列
separators = ["\n\n","\n",".","!","?","。","！","？"," ",""]
# 最大分割字符数，超过此值的文本将被分割
max_split_char_number = 1000

# 检索返回匹配的文档数量
similarity_threshold = 1

# 嵌入模型名称，用于将文本转换为向量
embedding_model_name = 'text-embedding-v4'
# 聊天模型名称，用于生成回答
chat_model_name = 'qwen3-max'

session_config = {
        'configurable':{
        'session_id':'user001',
        }
    }