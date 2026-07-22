import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from dotenv import load_dotenv

# Ensure env is loaded
load_dotenv()

router = APIRouter()

class SummarizeRequest(BaseModel):
    query: str
    mistral_key: Optional[str] = None
    tavily_key: Optional[str] = None

class SummarizeResponse(BaseModel):
    bullets: List[str]

@router.post("/summarize", response_model=SummarizeResponse)
async def summarize(req: SummarizeRequest):
    if not req.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty.")
    
    # Credentials override or env fallback
    m_key = req.mistral_key or os.getenv("MISTRAL_API_KEY")
    t_key = req.tavily_key or os.getenv("TAVILY_API_KEY")
    
    if not m_key or not t_key:
        raise HTTPException(status_code=400, detail="Mistral and Tavily API keys are required.")
    
    # Set keys in environment temporarily for Langchain libraries
    os.environ["MISTRAL_API_KEY"] = m_key
    os.environ["TAVILY_API_KEY"] = t_key
    
    try:
        from langchain_community.tools.tavily_search import TavilySearchResults
        from langchain_mistralai import ChatMistralAI
        from langchain_core.prompts import ChatPromptTemplate
        from langchain_core.output_parsers import StrOutputParser

        # Execute Search
        search_tool = TavilySearchResults(max_results=5)
        news_result = search_tool.run(req.query)
        
        # Invoke Mistral Small LLM
        llm = ChatMistralAI(model="mistral-small-2506")
        prompt = ChatPromptTemplate.from_template(
            """
            You are a helpful assistant.
            
            Summarize the following news into clear, insightful bullet points.
            
            IMPORTANT: Output ONLY the plain text bullet points. Do NOT wrap your output in markdown code blocks, backticks, or any HTML tags.
            
            {news}
            """
        )
        chain = prompt | llm | StrOutputParser()
        result = chain.invoke({"news": news_result})
        
        # Clean results and split into separate bullets
        cleaned_result = result.strip()
        if cleaned_result.startswith("```"):
            lines = cleaned_result.split("\n")
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            cleaned_result = "\n".join(lines).strip()
            
        bullets = []
        for line in cleaned_result.split("\n"):
            line = line.strip()
            if not line:
                continue
            
            # Clean bullet points prefixes
            if line.startswith("- ") or line.startswith("* ") or line.startswith("• ") or line.startswith("✦ "):
                bullet_text = line[2:].strip()
            elif line.startswith("1. ") or line.startswith("2. ") or line.startswith("3. ") or line.startswith("4. ") or line.startswith("5. ") or line.startswith("6. ") or line.startswith("7. ") or line.startswith("8. ") or line.startswith("9. "):
                parts = line.split(". ", 1)
                bullet_text = parts[1].strip() if len(parts) > 1 else line
            else:
                bullet_text = line
            
            if bullet_text:
                bullets.append(bullet_text)
                
        return SummarizeResponse(bullets=bullets)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
