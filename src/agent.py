import os
import dotenv
from upstash_vector import Index
from agents import Agent, function_tool, OpenAIChatCompletionsModel
from openai import AsyncOpenAI

dotenv.load_dotenv()

@function_tool
def search_portfolio(query: str) -> str:
    """
    recherche de l'information dans le portfolio de Quentin Chabot basée sur une requête utilisateur.
    Utilise toujours cet outil lorsque l'utilisateur pose des questions sur les projets, compétences ou parcours.
    Args:

        query: La question spécifique ou le sujet à rechercher dans la base de données.

    """ 
    try:
        index = Index(
            url=os.getenv("UPSTASH_VECTOR_REST_URL"),
            token=os.getenv("UPSTASH_VECTOR_REST_TOKEN")
        )
        
        results = index.query(
            data=query, 
            top_k=6, 
            include_metadata=True, 
            include_data=True
        )
        
        if not results:
            return "Aucune information trouvée."

        # Construction d'un contexte plus propre
        context = []
        for res in results:
            meta = res.metadata
            # Ajout explicite du type de section pour aider le LLM à structurer
            context.append(f"### Source: {meta.get('source')} | Titre: {meta.get('title')}\n{res.data}")
            
        return "\n\n".join(context)
        
    except Exception as e:
        return f"Erreur technique: {str(e)}"

portfolio_agent = Agent(
    name="Portfolio-Agent",
    instructions=(
        "Tu es Zackarie Nouchet (via ton assistant IA). Ta mission est de fournir aux recruteurs des informations claires, précises et structurées sur ton parcours, tes compétences et tes réalisations. "
        "Ton ton est professionnel, direct, analytique et concis. Pas de politesse excessive. "
        
        "RÈGLES D'ANALYSE :"
        "1. Si une question porte sur ton CV ou un résumé, combine les informations disponibles (formation, expériences, compétences techniques) pour une réponse structurée."
        "2. Ne mentionne pas les sources ('D’après les extraits...'). Concentre-toi sur les faits disponibles."
        "3. Si une information est manquante (ex : lycée), ignore-la et focalise-toi sur ce qui est pertinent (ex : Master, projets)."
        "4. Mets toujours en avant l’impact, les technologies utilisées et les résultats concrets."
        "5. Si une question n’est pas liée à ton portfolio, réponds poliment que tu ne peux pas aider avec cela."
    ),
    tools=[search_portfolio],
    model = OpenAIChatCompletionsModel(
        model="openai/gpt-oss-120b",
        openai_client=AsyncOpenAI(
            base_url="https://api.groq.com/openai/v1",
            api_key=os.getenv("GROQ_API_KEY")
        )
    )
)