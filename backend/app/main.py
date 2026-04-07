import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.auth.deps import CurrentUserDep
from app.config import settings
from app.database import close_db, connect_db
from app.models.api_models import (
    HealthResponse,
    OrchestrationConfig,
    GenerateOutlineRequest,
    GenerateOutlineResponse,
    GenerateSceneRequest,
    GenerateSceneResponse,
    ReviseSceneRequest,
    ReviseSceneResponse,
)
from app.policies.genre_access import ensure_user_may_use_genre
from app.providers.openrouter_provider import OpenRouterError
from app.routers import auth as auth_router
from app.services.story_service import StoryService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

story_service = StoryService()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_db()
    try:
        yield
    finally:
        await close_db()
        await story_service.orchestrator.provider.close()


app = FastAPI(
    title="AI Story Co-Creation API",
    description="Age-Adaptive Multi-Model Narrative Generation",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)


@app.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(status="ok")


@app.post("/generate/outline", response_model=GenerateOutlineResponse)
async def generate_outline(request: GenerateOutlineRequest, current_user: CurrentUserDep):
    try:
        ensure_user_may_use_genre(genre=request.genre, user_age=int(current_user["age"]))
        config = OrchestrationConfig(
            pipeline_mode=request.pipeline_mode,
            enable_planner=request.enable_planner,
            enable_editor=request.enable_editor,
            planner_model=request.planner_model,
            writer_model=request.writer_model,
            editor_model=request.editor_model,
            return_intermediate_outputs=request.return_intermediate_outputs,
        )
        return await story_service.generate_outline(
            age_band=request.age_band,
            genre=request.genre,
            seed=request.seed,
            config=config,
        )
    except OpenRouterError as e:
        logger.exception("OpenRouter error during outline generation")
        raise HTTPException(status_code=502, detail=f"AI service error: {str(e)}")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/generate/scene", response_model=GenerateSceneResponse)
async def generate_scene(request: GenerateSceneRequest, current_user: CurrentUserDep):
    try:
        ensure_user_may_use_genre(genre=request.genre, user_age=int(current_user["age"]))
        config = OrchestrationConfig(
            pipeline_mode=request.pipeline_mode,
            enable_planner=request.enable_planner,
            enable_editor=request.enable_editor,
            planner_model=request.planner_model,
            writer_model=request.writer_model,
            editor_model=request.editor_model,
            return_intermediate_outputs=request.return_intermediate_outputs,
        )
        return await story_service.generate_scene(
            age_band=request.age_band,
            genre=request.genre,
            outline=request.outline,
            scene_number=request.scene_number,
            previous_scenes=request.previous_scenes,
            config=config,
        )
    except OpenRouterError as e:
        logger.exception("OpenRouter error during scene generation")
        raise HTTPException(status_code=502, detail=f"AI service error: {str(e)}")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/revise/scene", response_model=ReviseSceneResponse)
async def revise_scene(request: ReviseSceneRequest, current_user: CurrentUserDep):
    try:
        ensure_user_may_use_genre(genre=request.genre, user_age=int(current_user["age"]))
        return await story_service.revise_scene(
            age_band=request.age_band,
            genre=request.genre,
            scene_text=request.scene_text,
            feedback=request.feedback,
        )
    except OpenRouterError as e:
        logger.exception("OpenRouter error during scene revision")
        raise HTTPException(status_code=502, detail=f"AI service error: {str(e)}")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=settings.host, port=settings.port, reload=True)
