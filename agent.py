import os
from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

def get_llm(model_name='mistral'):
    if model_name == 'gemini':
        from langchain_google_genai import ChatGoogleGenerativeAI
        api_key = os.getenv('GEMINI_API_KEY') or os.getenv('GOOGLE_API_KEY') or 'dummy'
        return ChatGoogleGenerativeAI(model='gemini-2.5-flash', temperature=0, api_key=api_key)
    elif model_name == 'openai':
        from langchain_openai import ChatOpenAI
        api_key = os.getenv('OPENAI_API_KEY') or 'dummy'
        return ChatOpenAI(model='gpt-4o-mini', temperature=0, api_key=api_key)
    elif model_name == 'groq':
        from langchain_groq import ChatGroq
        api_key = os.getenv('GROQ_API_KEY') or 'dummy'
        return ChatGroq(model='groq/compound', temperature=0, api_key=api_key)
    else:
        from langchain_mistralai import ChatMistralAI
        api_key = os.getenv('MISTRAL_API_KEY') or 'dummy'
        return ChatMistralAI(model='mistral-small-latest', temperature=0, api_key=api_key)

summary_prompt = ChatPromptTemplate.from_messages([
    ('system', 'You are a precise research assistant. Summarize content into key points only. Keep it short and factual.'),
    ('human', """Summarize the following content:\n\n{content}\n\nReturn:\n- key points\n- facts only\n- no fluff""")
])

writer_prompt = ChatPromptTemplate.from_messages([
    ('system', 'You are an expert research writer. Write clear, structured and insightful reports.'),
    ('human', """Write a detailed research report on the topic below.\n\nTopic: {topic}\n\nResearch Gathered:\n{research}\n\nStructure the report as:\n- Introduction\n- Key Findings (minimum 3 well-explained points)\n- Conclusion\n- Sources (list all URLs found in the research)\n\nBe detailed, factual and professional."""),
])

class CriticResponse(BaseModel):
    score: float = Field(description='The evaluation score from 0.0 to 10.0')
    strengths: list[str] = Field(description='Key strengths of the report')
    weaknesses: list[str] = Field(description='Weaknesses and areas for improvement')
    verdict: str = Field(description='Final summary verdict')

critic_prompt = ChatPromptTemplate.from_messages([
    ('system', 'You are a strict research evaluator. Evaluate the provided report objectively and return structured feedback.'),
    ('human', 'Evaluate this report:\n\n{report}')
])

def get_summarizer_chain(model_name='mistral'):
    return summary_prompt | get_llm(model_name)

def get_writer_chain(model_name='mistral'):
    return writer_prompt | get_llm(model_name) | StrOutputParser()

def get_critic_chain(model_name='mistral'):
    return critic_prompt | get_llm(model_name).with_structured_output(CriticResponse)
