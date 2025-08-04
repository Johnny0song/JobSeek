#!/usr/bin/env python3
"""
测试职位搜索重复请求修复
"""

import asyncio
import httpx
import json

async def test_search_api():
    """测试职位搜索API"""
    print("🧪 测试职位搜索API重复请求问题")
    print("=" * 50)
    
    async with httpx.AsyncClient() as client:
        # 测试搜索API
        search_data = {
            "keyword": "Python",
            "location": "",
            "company": "",
            "limit": 5
        }
        
        print("📤 发送搜索请求...")
        response = await client.post(
            "http://localhost:8000/api/jobs/search",
            json=search_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 搜索成功")
            print(f"📊 找到 {data['total']} 个职位")
            print(f"📦 响应大小: {len(json.dumps(data))} 字节")
        else:
            print(f"❌ 搜索失败: {response.status_code}")
            print(f"📄 错误信息: {response.text}")

async def test_health_check():
    """测试健康检查"""
    print("\n🏥 测试健康检查")
    print("-" * 30)
    
    async with httpx.AsyncClient() as client:
        response = await client.get("http://localhost:8000/health")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 服务健康: {data['status']}")
            print(f"⏰ 时间戳: {data['timestamp']}")
        else:
            print(f"❌ 健康检查失败: {response.status_code}")

async def main():
    """主测试函数"""
    print("🚀 开始测试职位搜索重复请求修复")
    print("=" * 60)
    
    # 测试健康检查
    await test_health_check()
    
    # 测试搜索API
    await test_search_api()
    
    print("\n🎉 测试完成！")
    print("\n💡 修复说明:")
    print("1. 问题原因: main.js 和 jobs.html 都绑定了搜索表单事件")
    print("2. 解决方案: 在main.js中添加页面路径检查，避免重复绑定")
    print("3. 现在职位搜索页面只使用自己的JavaScript处理事件")
    print("\n🔍 请在浏览器中测试:")
    print("1. 访问 http://localhost:8000/jobs")
    print("2. 点击搜索按钮或热门搜索")
    print("3. 在开发者工具Network面板中观察请求数量")

if __name__ == "__main__":
    asyncio.run(main()) 