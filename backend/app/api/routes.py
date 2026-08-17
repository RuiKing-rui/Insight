# 接收外部请求，把 HTTP 的数据转换成 Agent 的数据，然后调用业务模块，再把结果返回给前端。
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List
from app.graph.graph import create_graph
import json
import asyncio
import os
import shutil
from app.rag.engine import process_documents, reset_knowledge_base, UPLOAD_DIR
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

#源码先获取当前文件所在目录，再拼接数据库文件名
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(CURRENT_DIR, "checkpoints.db")


#后端接口注册表，将clear、upload、chat三个接口注册到router，main.py将router注册到FastAPI
router = APIRouter()

#结构化输出
class ChatRequest(BaseModel):
    query: str
    search_mode: str = "hybrid" # 默认为混合搜索
    thread_id: str             

#清空知识库接口,清空的是文档知识库，不是 LangGraph 的聊天 Checkpoint
@router.post("/clear")
async def clear_endpoint():
    try:
        reset_knowledge_base() 
        return {"message": "知识库已重置", "status": "success"}
    except Exception as e:
        print(f"清空失败: {e}")
        return {"message": f"清空失败: {str(e)}", "status": "error"}


@router.post("/upload")
async def upload_files(files: List[UploadFile] = File(...)):
    """
    批量上传接口
    """

    if len(files) > 5:
        raise HTTPException(status_code=400, detail="一次最多只能上传 5 个文件")

    try:
        #上传新的知识库之前清空之前的旧的知识库
        reset_knowledge_base()
        
        saved_paths = []

        #对于每个上传文件，代码会构造保存路径，并以二进制写入磁盘
        for file in files:

            file_path = os.path.join(UPLOAD_DIR, file.filename)
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            saved_paths.append(file_path)
            
        #构建向量知识库
        chunks_num = process_documents(saved_paths)
        
        return {
            "status": "success",
            "file_count": len(files), 
            "chunks_stored": chunks_num,
            "message": "文档解析完成，知识库构建成功"
        }
    except Exception as e:
        print(f"上传处理失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))

#接收前端传来的问题，创建并运行langgraph，把状态更新转换为SSE，一条推送给前端
@router.post("/chat")
async def chat_endpoint(request: ChatRequest):  # 接收并获取经过 Pydantic 校验的聊天请求数据
    #构造运行配置
    config = {"configurable": {"thread_id": request.thread_id}}
    #定义异步生成器
    async def event_generator():
        #前端接收到的数据，传给后端
        initial_state = {
            "query": request.query, 
            "revision_number": 0,
            "search_mode": request.search_mode 
        }
        
        print(f"🚀 新任务开启 | 模式: {request.search_mode} | 问题: {request.query}")

        #打开 Checkpointer，把 memory 注入 LangGraph
        async with AsyncSqliteSaver.from_conn_string(DB_PATH) as memory:
            app = create_graph(memory=memory) 
            #astream节点执行一次就返回一次，转换成 SSE
            async for event in app.astream(initial_state, config=config):
                 for node_name, state_update in event.items():
                    data = json.dumps({"step": node_name, "data": state_update}, ensure_ascii=False)
                    yield f"data: {data}\n\n"
                    await asyncio.sleep(0.1) 
        
        yield "data: [DONE]\n\n"
    #返回流式响应对象
    return StreamingResponse(event_generator(), media_type="text/event-stream")