from fastapi import FastAPI, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import pdfplumber
from openai import OpenAI
import os

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

resume_text = ""
chat_history = []
question_count = 0


@app.get("/")
def home():
    return {"message": "Backend is running 🚀"}


@app.post("/upload")
async def upload_resume(file: UploadFile):
    global resume_text
    resume_text = ""
    with pdfplumber.open(file.file) as pdf:
        for page in pdf.pages:
            resume_text += page.extract_text() or ""
    return {"message": "Resume uploaded successfully ✅"}


from fastapi import HTTPException

@app.post("/start")
async def start_interview(role: str = Form(...)):
    try:
        global chat_history, question_count
        question_count = 1

        prompt = f"""
        You are a professional interviewer.
        Candidate Resume: {resume_text}
        Target Role: {role}
        Ask the first interview question.
        """

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}]
        )

        question = response.choices[0].message.content
        chat_history = [{"role": "assistant", "content": question}]

        return {"question": question}

    except Exception as e:
        print("🔥 ERROR IN /start:", e)   # 👈 this shows error in terminal
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/answer")
async def answer_question(answer: str = Form(...)):
    global chat_history, question_count

    chat_history.append({"role": "user", "content": answer})
    question_count += 1

    if question_count > 8:
        final_prompt = f"""
        Based on this interview conversation: {chat_history}
        Provide a detailed evaluation with:
        - Overall Score (out of 10)
        - Key Strengths (3 points)
        - Areas to Improve (3 points)
        - Final Recommendation
        """
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": final_prompt}]
        )
        return {"final": response.choices[0].message.content}

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=chat_history + [{
            "role": "system",
            "content": "Give one sentence of feedback on the answer, then ask the next interview question."
        }]
    )

    reply = response.choices[0].message.content
    chat_history.append({"role": "assistant", "content": reply})
    return {"reply": reply}


@app.post("/reset")
async def reset():
    global resume_text, chat_history, question_count
    resume_text = ""
    chat_history = []
    question_count = 0
    return {"message": "Session reset ✅"}