from agent import get_writer_chain, get_critic_chain, get_llm
from router import get_router_chain
from ranking import select_sources
from tools import web_search
from summarizer import summarizer
from rich import print
from parallelscrapper import parallel_scraper
import sys

if sys.platform.startswith('win'):
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

def research_agent(topic: str, model_name='mistral') -> str:
    print(f'\nTopic : {topic}\n')
    search_results = web_search.invoke({'query': topic})
    selected_sources = select_sources(search_results, topic, model_name=model_name)
    scraped_content = parallel_scraper(selected_sources)
    
    print('Scrapped Content length:', len(scraped_content))
    summarized = summarizer(scraped_content, model_name=model_name)
    
    result_combined = ''
    for item in summarized:
        result_combined += f"\n\nSource: {item['url']}\n{item['content']}"

    thresold = 9.5
    max_iterration = 3
    best_report = None
    best_score = -1
    
    writer_chain = get_writer_chain(model_name)
    critic_chain = get_critic_chain(model_name)

    for i in range(max_iterration):
        print('Iteration : ', i+1)
        report = writer_chain.invoke({'topic': topic, 'research': result_combined})
        critic = critic_chain.invoke({'report': report})
        score = critic.score
        print('Score:', score)
        
        if score > best_score:
            best_score = score
            best_report = report
        
        if thresold <= score:
            break
    else:
        print('\n⚠️ Max iterations reached, using best available report')
    
    return best_report

def run(query: str, model_name: str = 'mistral', intent: str = 'CHAT'):
    print('Welcome to Research Agent' + '='*50)
    if str(intent or '').strip().upper() == 'RESEARCH':
        return research_agent(query, model_name)
    response = get_llm(model_name).invoke(query)
    return response.content if isinstance(response.content, str) else str(response.content)

if __name__ == '__main__':
    print(run(query='Impact of NVIDIA Blackwell', model_name='mistral'))
