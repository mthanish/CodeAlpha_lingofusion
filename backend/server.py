from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone
from deep_translator import GoogleTranslator
import unicodedata
import re

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Define Models
class TranslationRequest(BaseModel):
    text: str
    source_lang: str
    target_lang: str

class TranslationResponse(BaseModel):
    translated_text: str
    source_lang: str
    target_lang: str
    original_text: str
    transliteration: Optional[str] = None

class LanguageInfo(BaseModel):
    code: str
    name: str

class TranslationHistory(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    original_text: str
    translated_text: str
    source_lang: str
    target_lang: str
    transliteration: Optional[str] = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Supported languages
# Languages that use non-Latin scripts
NON_LATIN_LANGUAGES = ['hi', 'ar', 'ru', 'zh-CN', 'ja', 'ko', 'th', 'he', 'el']

def romanize_text(text: str) -> str:
    """Convert non-Latin text to Latin characters (romanization)"""
    try:
        # Use Unicode NFKD normalization to decompose characters
        normalized = unicodedata.normalize('NFKD', text)
        # Keep only ASCII characters
        romanized = ''.join([c for c in normalized if ord(c) < 128])
        
        # If romanization resulted in empty string or very short result, 
        # fall back to a more permissive approach
        if len(romanized) < len(text) * 0.3:
            # Try transliteration for common scripts
            result = []
            for char in text:
                if ord(char) < 128:  # Already Latin
                    result.append(char)
                else:
                    # Get character name and extract meaningful parts
                    try:
                        name = unicodedata.name(char, '')
                        # Extract base letter from names like "CYRILLIC CAPITAL LETTER A"
                        if 'LETTER' in name:
                            letter = name.split('LETTER')[-1].strip()
                            if letter and len(letter) < 10:
                                result.append(letter[0].lower())
                        else:
                            result.append(char)
                    except:
                        result.append(char)
            romanized = ''.join(result)
        
        return romanized.strip() if romanized.strip() else None
    except Exception as e:
        logging.error(f"Romanization error: {str(e)}")
        return None

SUPPORTED_LANGUAGES = [
    {"code": "auto", "name": "Auto Detect"},
    {"code": "en", "name": "English"},
    {"code": "hi", "name": "Hindi"},
    {"code": "es", "name": "Spanish"},
    {"code": "fr", "name": "French"},
    {"code": "de", "name": "German"},
    {"code": "zh-CN", "name": "Chinese (Simplified)"},
    {"code": "ja", "name": "Japanese"},
    {"code": "ko", "name": "Korean"},
    {"code": "ru", "name": "Russian"},
    {"code": "ar", "name": "Arabic"},
    {"code": "pt", "name": "Portuguese"},
    {"code": "it", "name": "Italian"},
    {"code": "nl", "name": "Dutch"},
    {"code": "tr", "name": "Turkish"},
    {"code": "pl", "name": "Polish"},
    {"code": "sv", "name": "Swedish"},
    {"code": "da", "name": "Danish"},
    {"code": "no", "name": "Norwegian"},
    {"code": "fi", "name": "Finnish"},
]

@api_router.get("/")
async def root():
    return {"message": "Language Translation Tool API"}

@api_router.get("/languages", response_model=List[LanguageInfo])
async def get_languages():
    """Get list of supported languages"""
    return SUPPORTED_LANGUAGES

@api_router.post("/translate", response_model=TranslationResponse)
async def translate_text(request: TranslationRequest):
    """Translate text from source language to target language"""
    try:
        # Validate input
        if not request.text or not request.text.strip():
            raise HTTPException(status_code=400, detail="Text cannot be empty")
        
        if request.source_lang == request.target_lang and request.source_lang != "auto":
            raise HTTPException(status_code=400, detail="Source and target languages cannot be the same")
        
        # Perform translation
        translator = GoogleTranslator(source=request.source_lang, target=request.target_lang)
        translated = translator.translate(request.text)
        
        if not translated:
            raise HTTPException(status_code=500, detail="Translation failed")
        
        # Generate transliteration for non-Latin scripts
        transliteration = None
        if request.target_lang in NON_LATIN_LANGUAGES:
            transliteration = romanize_text(translated)
        
        # Save to history
        history_item = TranslationHistory(
            original_text=request.text,
            translated_text=translated,
            source_lang=request.source_lang,
            target_lang=request.target_lang,
            transliteration=transliteration
        )
        
        doc = history_item.model_dump()
        doc['timestamp'] = doc['timestamp'].isoformat()
        await db.translations.insert_one(doc)
        
        return TranslationResponse(
            translated_text=translated,
            source_lang=request.source_lang,
            target_lang=request.target_lang,
            original_text=request.text,
            transliteration=transliteration
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Translation error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Translation failed: {str(e)}")

@api_router.get("/history", response_model=List[TranslationHistory])
async def get_translation_history(limit: int = 10):
    """Get recent translation history"""
    try:
        history = await db.translations.find({}, {"_id": 0}).sort("timestamp", -1).limit(limit).to_list(limit)
        
        # Convert ISO string timestamps back to datetime objects
        for item in history:
            if isinstance(item['timestamp'], str):
                item['timestamp'] = datetime.fromisoformat(item['timestamp'])
        
        return history
    except Exception as e:
        logging.error(f"Error fetching history: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch history")

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()