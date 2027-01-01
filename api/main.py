from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from src.rag.rag_pipeline import (
    initialize_rag,
    answer_question)

# Logging configuration
logging.basicConfig(  level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s")

logger = logging.getLogger(__name__)

# RAG state
rag_state = {}
# Application lifespan
@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("Initializing RAG system...")
    rag_state["components"] = initialize_rag()
    logger.info("RAG system initialized successfully.")
    yield
    logger.info("Application shutting down.")
# FastAPI application
app = FastAPI( title="Financial Document Intelligence API",
    description="Financial document question answering system",
    version="1.0.0", lifespan=lifespan)