import json
from openai import OpenAI

client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")

MODEL = "llama3.2"

# Load travel fare dta
with open("./data/fares.json", "r") as file:
    fares = json.load(file)

# Retrieve relevant information
def retrieve_fares(query):
    query = query.lower()
    
    results = []
    
    for fare in fares:
        destination = fare["destination"].lower()
        
        if destination in query:
            results.append(fare)
    
    # If the user asks for comparisons or
    # a general budget, provide all available fares.
    if not results:
        results = fares

    return results
        
# Construct context and prompt
def build_prompt(query, retrieved_fares):

    context = json.dumps(retrieved_fares, indent=2)

    system_prompt = """
    You are a helpful travel assistant.

    Use ONLY the travel fare information provided
    in the context.

    Do not invent prices or airline information.

    If the information is insufficient, say so.

    Explain your recommendation clearly.
    """

    user_prompt = f"""
    User question:
    {query}

    Available travel fare information:
    {context}

    Answer the user's question using this information.
    """

    return system_prompt, user_prompt

# Call the LLM
def generate_response(system_prompt, user_prompt):

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.2
    )

    return response.choices[0].message.content


# Run the application
def main():

    query = input("Ask your travel assistant: ")

    retrieved_fares = retrieve_fares(query)

    system_prompt, user_prompt = build_prompt(
        query,
        retrieved_fares
    )

    answer = generate_response(
        system_prompt,
        user_prompt
    )

    print("\nAssistant:")
    print(answer)


if __name__ == "__main__":
    main()
