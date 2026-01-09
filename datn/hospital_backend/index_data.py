import json
import chromadb
from chromadb.utils import embedding_functions # Dùng hàm chuẩn của Chroma
import os

# --- 1. CẤU HÌNH ---
# Dùng đúng hàm embedding giống hệt bên Chatbot Server để không bị lệch pha
vn_embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="bkai-foundation-models/vietnamese-bi-encoder"
)

client = chromadb.PersistentClient(path="chroma_db")

print("--- Đang khởi tạo Collection với Model Tiếng Việt ---")

# Tạo collection có khai báo rõ ràng embedding_function
kb_collection = client.get_or_create_collection(
    name="hospital_knowledge_base",
    embedding_function=vn_embedding_fn 
)

qa_collection = client.get_or_create_collection(
    name="hospital_qa_data",
    embedding_function=vn_embedding_fn
)

# --- 2. HÀM NẠP DỮ LIỆU ---

def index_knowledge_base():
    print("\n--- Bắt đầu nạp knowledge_base.json ---")
    file_path = 'knowledge_base.json'
    
    if not os.path.exists(file_path):
        print(f"Lỗi: Không tìm thấy {file_path}")
        return

    try:
        with open(file_path, 'r', encoding='utf-8-sig') as f:
            data = json.load(f)
            # Xử lý nếu json bọc trong 'data'
            if isinstance(data, dict):
                for key in ['data', 'content', 'chunks']:
                    if key in data: data = data[key]; break
    except Exception as e:
        print(f"Lỗi đọc file: {e}")
        return

    documents = []
    metadatas = []
    ids = []

    for i, chunk in enumerate(data):
        if isinstance(chunk, dict) and 'content' in chunk:
            documents.append(chunk['content'])
            meta = chunk.get('metadata', {}) or {}
            metadatas.append(meta)
            ids.append(f"kb_{i}")

    if documents:
        # Batch size nhỏ để tránh quá tải
        batch_size = 50
        total = len(documents)
        print(f"Tìm thấy {total} văn bản. Đang nạp...")
        
        for i in range(0, total, batch_size):
            end = min(i + batch_size, total)
            kb_collection.add(
                documents=documents[i:end],
                metadatas=metadatas[i:end],
                ids=ids[i:end]
            )
            print(f"   -> Đã nạp {end}/{total}")
            
    print("✅ Hoàn thành nạp Knowledge Base!")

def index_qa_data():
    print("\n--- Bắt đầu nạp q&a_data.json ---")
    file_path = 'q&a_data.json'
    
    if not os.path.exists(file_path):
        print(f"Lỗi: Không tìm thấy {file_path}")
        return

    try:
        with open(file_path, 'r', encoding='utf-8-sig') as f:
            data = json.load(f)
            if isinstance(data, dict) and "qa_pairs" in data:
                data = data["qa_pairs"]
    except Exception as e:
        print(f"Lỗi đọc file: {e}")
        return

    documents = []
    metadatas = []
    ids = []

    for i, pair in enumerate(data):
        if isinstance(pair, dict) and 'questions' in pair:
            questions_text = " ".join(pair['questions'])
            documents.append(questions_text)
            
            meta = pair.get('metadata', {}) or {}
            meta['answer'] = pair.get('answer', '')
            if 'topic' not in meta and 'topic' in pair:
                 meta['topic'] = pair['topic']
            
            metadatas.append(meta)
            ids.append(f"qa_{i}")

    if documents:
        qa_collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        print(f"✅ Hoàn thành nạp {len(documents)} câu hỏi QA!")

# --- 3. CHẠY ---
if __name__ == "__main__":
    # Xóa dữ liệu cũ nếu có để tránh trùng lặp id
    try:
        if kb_collection.count() > 0: kb_collection.delete(kb_collection.get()['ids'])
        if qa_collection.count() > 0: qa_collection.delete(qa_collection.get()['ids'])
    except: pass
    
    index_knowledge_base()
    index_qa_data()