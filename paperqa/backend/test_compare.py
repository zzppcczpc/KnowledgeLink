import requests
import json

BASE_URL = "http://localhost:8000"

def test_compare_papers():
    """测试跨论文对比分析"""
    print("=" * 60)
    print("测试跨论文对比分析功能")
    print("=" * 60 + "\n")
    
    print("1. 获取论文列表...")
    response = requests.get(f"{BASE_URL}/api/papers/")
    papers = response.json()
    
    if len(papers) < 2:
        print("❌ 需要至少2篇论文才能测试对比功能")
        print("   请先上传至少2篇论文")
        return
    
    print(f"✓ 找到 {len(papers)} 篇论文\n")
    
    for i, paper in enumerate(papers[:5], 1):
        print(f"   [{paper['id']}] {paper['title']}")
    
    paper_ids = [p['id'] for p in papers[:2]]
    print(f"\n2. 对比论文 {paper_ids}...\n")
    
    data = {
        "paper_ids": paper_ids,
        "comparison_aspect": None
    }
    
    response = requests.post(f"{BASE_URL}/api/compare/", json=data)
    
    if response.status_code == 200:
        result = response.json()
        print("✓ 对比分析成功\n")
        print("-" * 60)
        print("对比结果:")
        print("-" * 60)
        print(result['comparison_result'])
        print("-" * 60)
    else:
        print(f"✗ 对比失败: {response.json()}")

def test_agent_compare():
    """测试 Agent 自动调用对比工具"""
    print("\n" + "=" * 60)
    print("测试 Agent 自动对比功能")
    print("=" * 60 + "\n")
    
    data = {
        "session_id": "test_compare_session",
        "message": "请对比一下前两篇论文的研究方法"
    }
    
    print("发送问题: " + data['message'])
    response = requests.post(f"{BASE_URL}/api/chat/", json=data)
    
    if response.status_code == 200:
        result = response.json()
        print("\n✓ Agent 回复:\n")
        print("-" * 60)
        print(result['response'])
        print("-" * 60)
        
        if result.get('sources'):
            print(f"\n引用来源: {len(result['sources'])} 个")
    else:
        print(f"✗ 对话失败: {response.json()}")

if __name__ == "__main__":
    try:
        test_compare_papers()
        test_agent_compare()
        print("\n✓ 所有测试完成")
    except requests.exceptions.ConnectionError:
        print("✗ 无法连接到服务器，请确保后端已启动 (python run.py)")
    except Exception as e:
        print(f"✗ 测试失败: {str(e)}")
