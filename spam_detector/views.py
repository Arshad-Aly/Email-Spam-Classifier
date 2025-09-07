import os
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json

from pydantic import BaseModel, Field, ValidationError
from langchain_groq import ChatGroq
from langchain.prompts import ChatPromptTemplate
from langchain.output_parsers import PydanticOutputParser

class SpamAnalysis(BaseModel):
    classification: str = Field(..., description="Either 'spam' or 'ham'")
    confidence: float = Field(..., ge=0, le=1, description="Confidence score between 0 and 1")
    spam_indicators: list[str] = Field(default_factory=list, description="Reasons or indicators found")


groq_api_key = ""
if not groq_api_key:
    raise ValueError("❌ GROQ_API_KEY not found in environment variables")

llm = ChatGroq(model="deepseek-r1-distill-llama-70b", temperature=0, api_key=groq_api_key)

# Parser
parser = PydanticOutputParser(pydantic_object=SpamAnalysis)

# Prompt template
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an email spam classifier. Respond ONLY with structured JSON."),
    ("human", """Classify this email for spam detection:
    
    Email: {email_content}
    
    {format_instructions}
    """),
])


def home(request):
    stats = {
        "total_analyzed": 120,
        "spam_detected": 45,
        "spam_rate": (45 / 120) * 100 if 120 > 0 else 0,
        "accuracy_score": 93.5,
    }

    analysis_result = None
    email_content = ""

    if request.method == "POST":
        email_content = request.POST.get("email_content", "").strip()
        if email_content:
            try:
                chain = prompt | llm | parser
                result = chain.invoke({
                    "email_content": email_content,
                    "format_instructions": parser.get_format_instructions()
                })

                # Convert to template-friendly dict
                analysis_result = {
                    "classification": result.classification,
                    "confidence": round(result.confidence * 100, 2),  # % for UI
                    "spam_indicators": result.spam_indicators,
                }

            except ValidationError as e:
                analysis_result = {
                    "classification": "error",
                    "confidence": 0,
                    "spam_indicators": [f"Validation failed: {e.errors()}"],
                }
            except Exception as e:
                analysis_result = {
                    "classification": "error",
                    "confidence": 0,
                    "spam_indicators": [f"Error: {str(e)}"],
                }
    print(analysis_result)
    context = {
        "classifier_loaded": True,
        "stats": stats,
        "email_content": email_content,
        "analysis_result": analysis_result,
        "recent_analyses": [],  # hook into DB later if you want history
    }
    return render(request, "spam_detector/home.html", context)

@csrf_exempt
def api_analyze_email(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            email_content = data.get("email", "").strip()

            if not email_content:
                return JsonResponse({"error": "Email content is required"}, status=400)

            # Build prompt
            chain = prompt | llm | parser
            result = chain.invoke({
                "email_content": email_content,
                "format_instructions": parser.get_format_instructions()
            })
            print(result)
            return JsonResponse(result.dict(), status=200)

        except ValidationError as e:
            return JsonResponse({"error": "Validation failed", "details": e.errors()}, status=400)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Only POST allowed"}, status=405)


def api_get_stats(request):
    # Dummy stats – replace with DB aggregation later
    stats = {
        "total_emails_analyzed": 120,
        "spam_detected": 45,
        "ham_detected": 75,
        "accuracy_estimate": 0.93
    }
    return JsonResponse(stats, status=200)
