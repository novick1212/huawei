# test_travel_assistant.py
import requests
import json
import time
import asyncio
import threading
from typing import Generator
import sys

BASE_URL = "http://10.190.41.12:8000"
TEST_SESSION_ID = None  # 用于存储测试创建的会话ID

def print_step(step_num: int, description: str):
    """打印测试步骤"""
    print(f"\n{'='*50}")
    print(f"步骤 {step_num}: {description}")
    print(f"{'='*50}")

def print_success(message: str):
    """打印成功信息"""
    print(f"✅ {message}")

def print_error(message: str):
    """打印错误信息"""
    print(f"❌ {message}")

def print_info(message: str):
    """打印信息"""
    print(f"ℹ️  {message}")

def test_server_connection():
    """测试服务器连接"""
    print_step(1, "测试服务器连接")
    try:
        response = requests.get(f"{BASE_URL}/docs", timeout=5)
        if response.status_code == 200:
            print_success("服务器连接正常，API文档可访问")
            return True
        else:
            print_error(f"服务器返回异常状态码: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print_error("无法连接到服务器，请确保服务正在运行")
        print_info("启动命令: python app.py")
        return False
    except Exception as e:
        print_error(f"连接测试失败: {str(e)}")
        return False

def test_create_session():
    """测试创建新会话"""
    print_step(2, "测试创建新会话")
    global TEST_SESSION_ID
    
    try:
        response = requests.get(f"{BASE_URL}/sessions/new", timeout=10)
        print_info(f"响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            TEST_SESSION_ID = data.get('session_id')
            print_success(f"成功创建会话: {TEST_SESSION_ID}")
            print_info(f"会话详情: {json.dumps(data, indent=2, ensure_ascii=False)}")
            return True
        else:
            print_error(f"创建会话失败: {response.text}")
            return False
    except Exception as e:
        print_error(f"创建会话测试异常: {str(e)}")
        return False

def test_list_sessions():
    """测试列出所有会话"""
    print_step(3, "测试列出所有会话")
    
    try:
        response = requests.get(f"{BASE_URL}/sessions", timeout=10)
        print_info(f"响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            sessions = response.json()
            print_success(f"成功获取 {len(sessions)} 个会话")
            for i, session in enumerate(sessions):
                print_info(f"会话 {i+1}: ID={session.get('session_id')}, 名称={session.get('name')}")
            return True
        else:
            print_error(f"获取会话列表失败: {response.text}")
            return False
    except Exception as e:
        print_error(f"列出会话测试异常: {str(e)}")
        return False

def test_get_session_info():
    """测试获取会话信息"""
    print_step(4, "测试获取会话信息")
    
    if not TEST_SESSION_ID:
        print_error("没有可用的会话ID，请先运行创建会话测试")
        return False
    
    try:
        params = {'session_id': TEST_SESSION_ID}
        response = requests.get(f"{BASE_URL}/sessions/info", params=params, timeout=10)
        print_info(f"响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print_success(f"成功获取会话信息: {data.get('session_id')}")
            print_info(f"会话详情: {json.dumps(data, indent=2, ensure_ascii=False)}")
            return True
        else:
            print_error(f"获取会话信息失败: {response.text}")
            return False
    except Exception as e:
        print_error(f"获取会话信息测试异常: {str(e)}")
        return False

def test_rename_session():
    """测试重命名会话"""
    print_step(5, "测试重命名会话")
    
    if not TEST_SESSION_ID:
        print_error("没有可用的会话ID，请先运行创建会话测试")
        return False
    
    new_name = f"测试会话_{int(time.time())}"
    
    try:
        params = {
            'session_id': TEST_SESSION_ID,
            'new_name': new_name
        }
        response = requests.get(f"{BASE_URL}/sessions/rename", params=params, timeout=10)
        print_info(f"响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print_success(f"成功重命名会话为: {new_name}")
            
            # 验证重命名是否成功
            verify_params = {'session_id': TEST_SESSION_ID}
            verify_response = requests.get(f"{BASE_URL}/sessions/info", params=verify_params, timeout=10)
            if verify_response.status_code == 200:
                session_info = verify_response.json()
                if session_info.get('name') == new_name:
                    print_success("验证: 会话名称已更新")
                else:
                    print_error("验证: 会话名称未正确更新")
            return True
        else:
            print_error(f"重命名会话失败: {response.text}")
            return False
    except Exception as e:
        print_error(f"重命名会话测试异常: {str(e)}")
        return False

def test_chat_stream():
    """测试流式聊天功能"""
    print_step(6, "测试流式聊天功能")
    
    if not TEST_SESSION_ID:
        print_error("没有可用的会话ID，请先运行创建会话测试")
        return False
    
    print_info("开始流式聊天测试...")
    print_info("注意: 这将测试与AI模型的连接，请确保后端服务配置正确")
    
    try:
        payload = {
            "session_id": TEST_SESSION_ID,
            "message": "你好，请介绍一下你自己"
        }
        
        print_info(f"发送消息: {payload['message']}")
        
        response = requests.post(
            f"{BASE_URL}/chat/stream",
            json=payload,
            stream=True,
            timeout=30,
            headers={
                'Accept': 'text/event-stream',
                'Cache-Control': 'no-cache',
                'Connection': 'keep-alive'
            }
        )
        
        print_info(f"响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            print_success("流式连接建立成功")
            print_info("开始接收流式数据...")
            
            received_data = False
            for line in response.iter_lines():
                if line:
                    line_text = line.decode('utf-8')
                    if line_text.startswith('data:'):
                        data_str = line_text[5:].strip()
                        if data_str:
                            try:
                                data = json.loads(data_str)
                                if 'error' in data:
                                    print_error(f"服务器返回错误: {data['error']}")
                                else:
                                    print_info(f"收到数据: {data_str}")
                                    received_data = True
                            except json.JSONDecodeError:
                                print_info(f"收到非JSON数据: {data_str}")
            
            if received_data:
                print_success("流式聊天测试完成，成功收到数据")
            else:
                print_error("流式聊天测试完成，但未收到有效数据")
            
            return received_data
        else:
            print_error(f"流式聊天请求失败: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print_error("流式聊天请求超时")
        return False
    except Exception as e:
        print_error(f"流式聊天测试异常: {str(e)}")
        return False
"""
def test_delete_session():
    print_step(7, "测试删除会话")

    if not TEST_SESSION_ID:
        print_error("没有可用的会话ID，请先运行创建会话测试")
        return False
    
    try:
        params = {'session_id': TEST_SESSION_ID}
        response = requests.delete(f"{BASE_URL}/sessions/session", params=params, timeout=10)
        print_info(f"响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print_success("成功删除会话")
            
            # 验证会话是否已被删除
            verify_params = {'session_id': TEST_SESSION_ID}
            verify_response = requests.get(f"{BASE_URL}/sessions/info", params=verify_params, timeout=10)
            if verify_response.status_code == 404:
                print_success("验证: 会话已成功删除")
            else:
                print_error("验证: 会话可能未被正确删除")
            
            return True
        else:
            print_error(f"删除会话失败: {response.text}")
            return False
    except Exception as e:
        print_error(f"删除会话测试异常: {str(e)}")
        return False
"""

def run_comprehensive_test():
    """运行全面测试"""
    print("🚀 开始差旅助手API全面测试")
    print(f"📡 目标服务器: {BASE_URL}")
    print(f"⏰ 开始时间: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    test_results = []
    
    # 运行各个测试
    test_results.append(("服务器连接", test_server_connection()))
    test_results.append(("创建会话", test_create_session()))
    test_results.append(("列出会话", test_list_sessions()))
    test_results.append(("获取会话信息", test_get_session_info()))
    test_results.append(("重命名会话", test_rename_session()))
    test_results.append(("流式聊天", test_chat_stream()))
    # test_results.append(("删除会话", test_delete_session()))
    
    # 输出测试总结
    print("\n" + "="*60)
    print("📊 测试总结")
    print("="*60)
    
    passed_tests = sum(1 for _, result in test_results if result)
    total_tests = len(test_results)
    
    for test_name, result in test_results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{test_name}: {status}")
    
    print(f"\n总测试数: {total_tests}, 通过: {passed_tests}, 失败: {total_tests - passed_tests}")
    
    if passed_tests == total_tests:
        print_success("🎉 所有测试通过！")
        return True
    else:
        print_error("💥 部分测试失败，请检查服务器状态和配置")
        return False

def quick_test():
    """快速测试 - 只测试基本功能"""
    print("🔍 运行快速测试（基础功能）")
    
    basic_tests = [
        ("服务器连接", test_server_connection()),
        ("创建会话", test_create_session()),
        ("列出会话", test_list_sessions()),
        ("获取会话信息", test_get_session_info()),
    ]
    
    print("\n快速测试完成")
    return all(result for _, result in basic_tests)

if __name__ == "__main__":
    print("差旅助手 API 测试脚本")
    print("使用说明:")
    print("  python test_travel_assistant.py          # 运行全面测试")
    print("  python test_travel_assistant.py quick    # 运行快速测试")
    print("  python test_travel_assistant.py stream   # 只测试流式聊天")
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "quick":
            quick_test()
        elif sys.argv[1] == "stream":
            # 只测试流式聊天，需要先有会话
            if test_server_connection() and test_create_session():
                test_chat_stream()
        else:
            run_comprehensive_test()
    else:
        run_comprehensive_test()    
