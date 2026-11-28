from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from agent import get_llm

router_prompt = ChatPromptTemplate.from_messages([
    ('system', """You are a strict intent classifier. Classify the user request into exactly one category: CHAT or RESEARCH.

Choose RESEARCH ONLY if the user asks for:
- Recent information or latest news (e.g., "latest AI models", "stock market today")
- Deep research requiring web searches
- Comparisons of current products
- Data scraping or reports

Choose CHAT for everything else, including:
- Coding tasks, writing code, debugging (e.g., "python code for reversing an array", "fix this error")
- General knowledge questions (e.g., "how far is the moon", "explain quantum physics")
- Greetings and conversational talk (e.g., "hi", "how are you")
- Translation, summarization, or writing text (e.g., "write an essay", "translate this")

Return EXACTLY ONE WORD: either CHAT or RESEARCH. No other text."""),
    ('human', '{query}')
])

def get_router_chain(model_name='mistral'):
    return router_prompt | get_llm(model_name) | StrOutputParser()
