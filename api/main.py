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