import os  # 导入os模块，用于文件和目录操作
import config_data as config  # 导入配置数据模块
import hashlib  # 导入hashlib模块，用于计算MD5值
from langchain_chroma import Chroma  # 导入Chroma向量库
from langchain_community.embeddings import DashScopeEmbeddings  # 导入DashScopeEmbeddings嵌入模型
from langchain_text_splitters import RecursiveCharacterTextSplitter  # 导入文本分割器
from datetime import datetime  # 导入datetime模块，用于获取当前时间

def check_md5(md5_str:str):
    # 检查MD5值是否已存在，避免重复上传
    if not os.path.exists(config.md5_path):
        # 如果MD5文件不存在，创建一个空文件
        open(config.md5_path,'w',encoding = 'utf-8').close()
        return False
    else :
        # 读取MD5文件，检查是否存在相同的MD5值
        for line in open(config.md5_path,'r',encoding = 'utf-8').readlines():
            line = line.strip()  # 去除行尾的换行符
            if line == md5_str:
                return True
        return False    
            

def save_md5(md5_str:str):
    # 保存MD5值到文件中
    with open(config.md5_path,'a',encoding = 'utf-8') as f:
        f.write(md5_str+'\n')


def get_string_md5(input_str:str,encoding = 'utf-8'):
    # 计算字符串的MD5值
    str_bytes = input_str.encode(encoding='utf-8')  # 将字符串转换为字节
    md5_obj = hashlib.md5()  # 创建MD5对象
    md5_obj.update(str_bytes)  # 更新MD5对象的内容
    md5_hex = md5_obj.hexdigest()  # 获取MD5的十六进制字符串
    return md5_hex

class KnowledgeBaseService(object):
    def __init__(self):
        # 如果向量库存储目录不存在则创建
        os.makedirs(config.persist_directory,exist_ok=True)

        # 初始化Chroma向量库
        self.chroma = Chroma(
            collection_name = config.collection_name,  # 向量库集合名称
            embedding_function = DashScopeEmbeddings(
                model ="text-embedding-v4",  # 嵌入模型名称
                dashscope_api_key="sk-d3de077f06924ef3becf55ffb96a987d"  # API密钥
            ),
            persist_directory = config.persist_directory,  # 向量库本地存储路径
        )  # 向量Chroma向量库对象
        
        # 初始化文本分割器
        self.spliter = RecursiveCharacterTextSplitter(
            chunk_size = config.chunk_size,  # 分割后的文本段的最大长度
            chunk_overlap = config.chunk_overlap,  # 连续文本段之间的字符重叠数量
            separators = config.separators,  # 自然段落划分的分隔符
            length_function = len,  # 使用python自带的len函数做长度统计的依据
        )  # 文本分割器
    
    def upload_by_str(self,data, filename):
        '''将传入的字符串，进行向量化，存入向量数据库中'''
        # 先得到传入的字符串的MD5值
        md5_hex = get_string_md5(data)

        # 检查MD5值是否已存在，避免重复上传
        if check_md5(md5_hex):
            return "【跳过】内容已经存在知识库中"
        
        # 如果文本长度超过最大分割字符数，进行分割
        if len(data) > config.max_split_char_number:
            knowledge_chunks: list[str] = self.spliter.split_text(data)
        else:
            # 否则不分割，作为一个整体
            knowledge_chunks = [data]

        # 准备元数据
        metadata = {
            "source": filename,  # 文件名
            "create_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),  # 创建时间
            "operator": "小陈"  # 操作人
        }

        # 将文本段和元数据添加到向量库中
        self.chroma.add_texts(
            knowledge_chunks,  # 文本段列表
            metadatas = [metadata for _ in knowledge_chunks]  # 为每个文本段添加相同的元数据
        )

        # 保存MD5值，标记该文本已上传
        save_md5(md5_hex)
        return "[成功]内容已经上传向量库中"



if __name__ == '__main__':
    # 主函数，暂时不执行任何操作
    pass