# chatbot/rag_service.py
import chromadb
from django.conf import settings
import os
from chromadb.utils import embedding_functions

# Đường dẫn đến folder chroma_db
CHROMA_DB_PATH = os.path.join(settings.BASE_DIR, 'chroma_db')

class RAGService:
    _instance = None

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def __init__(self):
        print(f"Loading ChromaDB from {CHROMA_DB_PATH}...")
        
        # 1. Khởi tạo Client
        self.client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
        
        # 2. CẤU HÌNH MODEL EMBEDDING (Quan trọng nhất)
        # Phải dùng đúng model đã dùng trong index_data.py để có dimension 768
        self.vn_embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="bkai-foundation-models/vietnamese-bi-encoder"
        )

        # 3. Kết nối Collection với Embedding Function chuẩn
        try:
            self.kb_collection = self.client.get_collection(
                name="hospital_knowledge_base",
                embedding_function=self.vn_embedding_fn
            )
            self.qa_collection = self.client.get_collection(
                name="hospital_qa_data",
                embedding_function=self.vn_embedding_fn
            )
            print("✅ Kết nối ChromaDB thành công với Model Tiếng Việt (768 dims)")
        except Exception as e:
            print(f"❌ Lỗi kết nối Collection: {e}")
            # Fallback để code không crash, nhưng sẽ không tìm thấy gì
            self.kb_collection = None
            self.qa_collection = None

    def search(self, query, n_results=3):
        """Tìm kiếm kiến thức liên quan"""
        if not self.kb_collection or not self.qa_collection:
            return ""

        try:
            # 1. Tìm trong QA (Hỏi đáp ngắn) ưu tiên
            qa_results = self.qa_collection.query(
                query_texts=[query],
                n_results=1
            )
            
            # Nếu tìm thấy câu trả lời khớp (distance càng nhỏ càng tốt, < 0.5 là khá khớp)
            if qa_results['distances'] and len(qa_results['distances'][0]) > 0:
                 if qa_results['distances'][0][0] < 0.5:
                     metadata = qa_results['metadatas'][0][0]
                     return f"Thông tin nhanh: {metadata.get('answer', '')}"

            # 2. Tìm trong Knowledge Base (Tài liệu dài)
            kb_results = self.kb_collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            if kb_results['documents'] and len(kb_results['documents'][0]) > 0:
                context_list = kb_results['documents'][0]
                return "\n\n".join(context_list)
            
            return ""
            
        except Exception as e:
            print(f"Lỗi khi query ChromaDB: {e}")
            return ""