"""
Manim 视频生成 HTTP API 服务
提供 RESTful API 接口用于执行 Manim 代码并生成视频
"""
import subprocess
import os
import uuid
import shutil
from pathlib import Path
from typing import Optional, Tuple
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 初始化 FastAPI 应用
app = FastAPI(
    title="Manim 视频生成 API",
    version="1.0.0",
    description="接收 Manim 代码并生成视频的 HTTP API 服务",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# 配置 CORS（允许跨域请求）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 配置常量
MANIM_EXECUTABLE = os.getenv("MANIM_EXECUTABLE", "manim")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "media", "videos")
TEMP_DIR = os.path.join(BASE_DIR, "media", "manim_tmp")

# 确保目录存在
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)

# 质量参数映射
QUALITY_FLAGS = {
    "low_quality": "-ql",
    "medium_quality": "-qm",
    "high_quality": "-qh",
    "4k": "-qk"
}


# 请求模型
class ManimCodeRequest(BaseModel):
    """Manim 代码渲染请求"""
    code: str = Field(..., description="Manim Python 代码字符串")
    scene_name: str = Field(default="Scene", description="场景类名")
    quality: str = Field(
        default="medium_quality",
        description="渲染质量: low_quality, medium_quality, high_quality, 4k"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "code": "from manim import *\n\nclass MyScene(Scene):\n    def construct(self):\n        self.play(Create(Circle()))",
                "scene_name": "MyScene",
                "quality": "medium_quality"
            }
        }


class RenderFileRequest(BaseModel):
    """文件渲染请求"""
    file_path: str = Field(..., description="Manim 文件路径（相对于项目根目录）")
    scene_name: Optional[str] = Field(default=None, description="场景类名，如果不提供则从文件中自动检测")
    quality: str = Field(default="medium_quality", description="渲染质量")


# 工具函数
def find_video_file(directory: str) -> Optional[Path]:
    """在目录中查找生成的视频文件"""
    video_dir = Path(directory)
    
    # 查找所有 mp4 文件
    video_files = list(video_dir.rglob("*.mp4"))
    
    if not video_files:
        return None
    
    # 返回最新的文件
    return max(video_files, key=lambda p: p.stat().st_mtime)


def execute_manim(
    script_path: str,
    scene_name: str,
    quality: str = "medium_quality",
    timeout: int = 600
) -> Tuple[bool, str, Optional[Path]]:
    """
    执行 Manim 渲染
    
    Returns:
        (success, message, video_path)
    """
    try:
        quality_flag = QUALITY_FLAGS.get(quality, "-qm")
        cmd = [MANIM_EXECUTABLE, quality_flag, script_path, scene_name]
        
        logger.info(f"执行命令: {' '.join(cmd)}")
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=os.path.dirname(script_path),
            timeout=timeout
        )
        
        if result.returncode != 0:
            error_msg = result.stderr or result.stdout
            logger.error(f"Manim 执行失败: {error_msg}")
            return False, f"渲染失败: {error_msg}", None
        
        # 查找生成的视频
        video_path = find_video_file(os.path.dirname(script_path))
        
        if not video_path:
            return False, "未找到生成的视频文件", None
        
        return True, "渲染成功", video_path
        
    except subprocess.TimeoutExpired:
        logger.error("渲染超时")
        return False, "渲染超时（超过10分钟）", None
    except Exception as e:
        logger.error(f"执行错误: {str(e)}")
        return False, f"执行错误: {str(e)}", None


# API 路由
@app.get("/")
async def root():
    """根路径，返回 API 信息"""
    return {
        "service": "Manim 视频生成 API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "render_code": "/render",
            "render_file": "/render-file",
            "download": "/download/{task_id}/{filename}"
        }
    }


@app.post("/render", summary="渲染 Manim 代码", tags=["渲染"])
async def render_code(request: ManimCodeRequest):
    """
    接收 Manim 代码字符串，生成视频并返回下载链接
    
    - **code**: Manim Python 代码
    - **scene_name**: 场景类名（默认为 "Scene"）
    - **quality**: 渲染质量（low_quality, medium_quality, high_quality, 4k）
    """
    # 创建临时任务目录
    task_id = str(uuid.uuid4())
    task_dir = os.path.join(TEMP_DIR, task_id)
    os.makedirs(task_dir, exist_ok=True)
    
    script_path = os.path.join(task_dir, "scene.py")
    
    try:
        # 写入代码文件
        with open(script_path, "w", encoding="utf-8") as f:
            f.write(request.code)
        
        logger.info(f"代码已写入: {script_path}")
        
        # 执行渲染
        success, message, video_path = execute_manim(
            script_path,
            request.scene_name,
            request.quality
        )
        
        if not success:
            # 清理失败的任务目录
            shutil.rmtree(task_dir, ignore_errors=True)
            raise HTTPException(status_code=500, detail=message)
        
        # 计算相对于任务目录的相对路径，用于下载
        try:
            relative_path = video_path.relative_to(Path(task_dir))
            # 将路径转换为URL友好的格式（用/分隔）
            relative_url = str(relative_path).replace(os.sep, "/")
        except ValueError:
            # 如果不在任务目录下，使用完整路径的最后部分
            relative_url = video_path.name
        
        # 返回成功响应
        return {
            "success": True,
            "message": message,
            "task_id": task_id,
            "video_path": str(video_path),
            "video_url": f"/download/{task_id}/{relative_url}",
            "download_url": f"/api/v1/download/{task_id}/{relative_url}"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        # 清理错误的任务目录
        shutil.rmtree(task_dir, ignore_errors=True)
        logger.error(f"处理请求时出错: {str(e)}")
        raise HTTPException(status_code=500, detail=f"服务器错误: {str(e)}")


@app.post("/render-file", summary="渲染已存在的文件", tags=["渲染"])
async def render_file(request: RenderFileRequest):
    """
    渲染项目中已存在的 Manim 文件
    
    - **file_path**: 文件路径（相对于项目根目录）
    - **scene_name**: 场景类名（可选，如果不提供则从文件中检测）
    - **quality**: 渲染质量
    """
    # 构建完整文件路径
    full_path = os.path.join(BASE_DIR, request.file_path)
    
    if not os.path.exists(full_path):
        raise HTTPException(status_code=404, detail=f"文件不存在: {request.file_path}")
    
    if not full_path.endswith(".py"):
        raise HTTPException(status_code=400, detail="文件必须是 Python 文件 (.py)")
    
    # 如果没有指定场景名，尝试从文件名推断
    scene_name = request.scene_name
    if not scene_name:
        # 从文件名提取（例如: simple_shapes.py -> SimpleShapes）
        file_name = os.path.splitext(os.path.basename(full_path))[0]
        scene_name = "".join(word.capitalize() for word in file_name.split("_"))
    
    # 执行渲染
    success, message, video_path = execute_manim(
        full_path,
        scene_name,
        request.quality
    )
    
    if not success:
        raise HTTPException(status_code=500, detail=message)
    
    return {
        "success": True,
        "message": message,
        "video_path": str(video_path),
        "video_url": f"/download/{os.path.basename(video_path.parent.parent)}/{video_path.name}"
    }


@app.get("/download/{task_id}/{file_path:path}", summary="下载视频", tags=["下载"])
async def download_video(task_id: str, file_path: str):
    """
    下载生成的视频文件
    
    - **task_id**: 任务 ID（从渲染接口返回）
    - **file_path**: 视频文件路径（可以是文件名或相对路径，如 "TestScene.mp4" 或 "media/videos/scene/480p15/TestScene.mp4"）
    """
    task_dir = Path(TEMP_DIR) / task_id
    
    if not task_dir.exists():
        raise HTTPException(status_code=404, detail="任务目录不存在")
    
    # 构建完整路径
    # 如果file_path是相对路径，直接拼接
    if "/" in file_path or "\\" in file_path:
        # 是相对路径
        video_path = task_dir / file_path.replace("/", os.sep).replace("\\", os.sep)
    else:
        # 只是文件名，需要递归查找
        video_path = None
        for mp4_file in task_dir.rglob("*.mp4"):
            if mp4_file.name == file_path:
                video_path = mp4_file
                break
        
        if video_path is None:
            # 尝试常见的路径结构
            possible_paths = [
                task_dir / "media" / "videos" / "scene" / "1080p30" / file_path,
                task_dir / "media" / "videos" / "scene" / "720p30" / file_path,
                task_dir / "media" / "videos" / "scene" / "480p15" / file_path,
                task_dir / "videos" / "1080p30" / file_path,
                task_dir / "videos" / "720p30" / file_path,
                task_dir / "videos" / "480p15" / file_path,
                task_dir / "media" / "videos" / file_path,
                task_dir / "videos" / file_path,
            ]
            for path in possible_paths:
                if path.exists() and path.is_file():
                    video_path = path
                    break
    
    if video_path is None or not video_path.exists():
        raise HTTPException(status_code=404, detail=f"视频文件不存在: {file_path}")
    
    if not video_path.is_file():
        raise HTTPException(status_code=404, detail="指定的路径不是文件")
    
    # 获取文件名用于下载
    download_filename = video_path.name
    
    return FileResponse(
        video_path,
        media_type="video/mp4",
        filename=download_filename,
        headers={"Content-Disposition": f'attachment; filename="{download_filename}"'}
    )


@app.delete("/cleanup/{task_id}", summary="清理任务文件", tags=["管理"])
async def cleanup_task(task_id: str):
    """
    清理指定任务的临时文件
    
    - **task_id**: 任务 ID
    """
    task_dir = os.path.join(TEMP_DIR, task_id)
    
    if not os.path.exists(task_dir):
        raise HTTPException(status_code=404, detail="任务目录不存在")
    
    try:
        shutil.rmtree(task_dir)
        return {
            "success": True,
            "message": f"任务 {task_id} 已清理"
        }
    except Exception as e:
        logger.error(f"清理失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"清理失败: {str(e)}")


@app.get("/health", summary="健康检查", tags=["管理"])
async def health_check():
    """检查服务健康状态"""
    # 检查 manim 是否可用
    try:
        result = subprocess.run(
            [MANIM_EXECUTABLE, "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        manim_available = result.returncode == 0
        manim_version = result.stdout.strip() if manim_available else "不可用"
    except Exception as e:
        manim_available = False
        manim_version = f"错误: {str(e)}"
    
    return {
        "status": "healthy",
        "manim_available": manim_available,
        "manim_version": manim_version,
        "manim_executable": MANIM_EXECUTABLE
    }


if __name__ == "__main__":
    import uvicorn
    
    # 启动服务器
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )

