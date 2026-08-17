#main.py负责启动业务

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from app.api.routes import router

#创建FastAPI app，创建了后端应用的主对象
app = FastAPI(title="Insight Agent API")

#CORS 配置
#给 FastAPI 加一道 CORS 中间件，让浏览器中的前端能够跨域访问我的 Agent API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],        #所有来源的前端都允许访问，生产环境改为自己的前端
    allow_credentials=True,     #表示允许跨域请求携带 credentials，例如 Cookie 等认证信息
    allow_methods=["*"],        #允许前端使用标准的HTTP方法
    allow_headers=["*"],        #前端请求可以携带各种 HTTP Header
)

#app:整个FastAPI后端应用，router专门收集一组API接口的路由集合
#把 router 里面定义的所有接口，注册到当前 FastAPI 应用 app 中
#统一给这个 router 中的所有 URL 前面加一段前缀
app.include_router(router, prefix="/api")


#如果 FastAPI 收到一个 GET / 请求，就执行下面的函数，网站根目录root的path
@app.get("/")
def health_check():
    return {"status": "running", "model_config": "Qwen-Max + DeepSeek-R1"}


#uvicorn main:app --reload --host 0.0.0.0 --port 8000

if __name__ == "__main__":
    print("🚀 后端服务正在启动...")
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)





'''
    测试Agent功能是否正常
'''
# def main():
#     print("🚀 Insight Agent 启动中...")
    
#     # 1. 创建图
#     app = create_graph()
    
#     # 2. 模拟用户输入
#     user_input = "2026年 AI Agent 的主要技术趋势是什么？"
#     initial_state = {"query": user_input}
    
#     # 3. 运行图
#     # invoke 会同步运行整个流程直到结束
#     result = app.invoke(initial_state)
    
#     # 4. 打印最终结果
#     print("\n" + "="*50)
#     print(" 最终报告生成完毕：")
#     print("="*50 + "\n")
#     print(result["final_report"])

# if __name__ == "__main__":
#     main()
