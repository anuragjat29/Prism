from agent import get_summarizer_chain
from rich import print

def summarizer(sources: list[dict], model_name='mistral'):
    print('SUMMARIZER_AGENT' + '='*50)
    summarized_results = []
    summarizer_chain = get_summarizer_chain(model_name)
    for source in sources:
        print(f'Summarizing {source["url"]}')
        try:
            summary = summarizer_chain.invoke({'content': source['content']})
            summarized_results.append({
                'url': source['url'],
                'content': summary.content
            })
        except Exception as e:
            print(f'❌ Summarizer failed: {e}')
    return summarized_results
