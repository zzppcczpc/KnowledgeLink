import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    print("测试健康检查...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"状态: {response.status_code}")
    print(f"响应: {response.json()}\n")

def test_list_papers():
    print("测试获取论文列表...")
    response = requests.get(f"{BASE_URL}/api/papers/")
    print(f"状态: {response.status_code}")
    print(f"论文数量: {len(response.json())}\n")

def test_search():
    print("测试语义检索...")
    data = {
        "query": "Transformer 注意力机制",
        "top_k": 3
    }
    response = requests.post(f"{BASE_URL}/api/search/", json=data)
    print(f"状态: {response.status_code}")
    print(f"检索结果数: {len(response.json())}\n")

def test_chat():
    print("测试对话...")
    data = {
        "session_id": "test_session_001",
        "message": "你好，请列出所有论文"
    }
    response = requests.post(f"{BASE_URL}/api/chat/", json=data)
    print(f"状态: {response.status_code}")
    result = response.json()
    print(f"回复: {result.get('response')}\n")

if __name__ == "__main__":
    print("=" * 50)
    print("PaperQA API 测试")
    print("=" * 50 + "\n")
    
    try:
        test_health()
        test_list_papers()
        test_search()
        test_chat()
        print("✓ 所有测试完成")
    except requests.exceptions.ConnectionError:
        print("✗ 无法连接到服务器，请确保后端已启动")
    except Exception as e:
        print(f"✗ 测试失败: {str(e)}")
