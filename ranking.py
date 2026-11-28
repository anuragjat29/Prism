from pydantic import BaseModel, Field
from agent import get_llm
from langchain_core.prompts import ChatPromptTemplate

class SearchResult(BaseModel):
    Title: str = Field(description='Title of the article')
    URL: str = Field(description='URL of the article')
    Content: str = Field(description='Snippet or content of the article')

class RankedResults(BaseModel):
    results: list[SearchResult] = Field(description='List of all ranked search results')

ranking_prompt = ChatPromptTemplate.from_messages([
    ('system', 'You are an expert Research Source Ranking Agent. Rank all search results from most relevant to least relevant.'),
    ('human', 'Research Topic:\n{query}\n\nSearch Results:\n{results}')
])

def select_sources(search_results: list[dict], query: str = '', model_name='mistral') -> list[dict]:
    try:
        ranking_chain = ranking_prompt | get_llm(model_name).with_structured_output(RankedResults)
        ranked_output = ranking_chain.invoke({'query': query, 'results': search_results})
        return [item.model_dump() for item in ranked_output.results]
    except Exception as e:
        print(f'❌ Ranking failed: {e}')
        return search_results
