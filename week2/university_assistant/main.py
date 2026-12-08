import json
from openai import OpenAI
from tools import get_course_info, check_prerequisites, calculate_gpa
import gradio as gr

client = OpenAI(api_key="ollama", base_url="http://localhost:11434/v1")
MODEL = "llama3.2"

SYSTEM_PROMPT = """
You are an AI University Assistant.

Your responsibilities:
1. Answer questions about university courses.
2. Explain course prerequisites.
3. Check whether students are eligible for courses.
4. Calculate GPA using the provided GPA tool.

Rules:
- Use tools whenever a question requires course information,
  prerequisite checking or GPA calculation.
- Never invent course information.
- Never calculate GPA mentally. Always use the GPA tool.
- If the student has not provided enough information,
  ask a follow-up question.
- Explain tool results clearly and concisely.
- Do not claim that a student is eligible unless the
  prerequisite tool confirms it.
- If a course cannot be found, explain that it is not
  in the available course catalogue.

Available courses:
CS101: Introduction to Programming
CS201: Data Structures and Algorithms
CS210: Database Systems
MATH201: Linear Algebra
CS301: Machine Learning
CS302: Deep Learning
"""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_course_info",
            "description": (
                "Retrieve information about a university course "
                "using its course code."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "course_code": {
                        "type": "string",
                        "description": "The course code, e.g. CS301"
                    }
                },
                "required": ["course_code"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_prerequisites",
            "description": (
                "Check whether a student has completed all "
                "prerequisites for a particular course."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "course_code": {
                        "type": "string",
                        "description": "Course to check"
                    },
                    "completed_courses": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": (
                            "List of course codes the student "
                            "has already completed"
                        )
                    }
                },
                "required": [
                    "course_code",
                    "completed_courses"
                ]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_gpa",
            "description": (
                "Calculate the weighted GPA from course codes "
                "and grades."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "grades": {
                        "type": "object",
                        "description": (
                            "Mapping of course codes to grades, "
                            "e.g. CS301: A and CS210: B+"
                        ),
                        "additionalProperties": {
                            "type": "string"
                        }
                    }
                },
                "required": ["grades"]
            }
        }
    }
]

AVAILABLE_FUNCTIONS = {
    "get_course_info": get_course_info,
    "check_prerequisites": check_prerequisites,
    "calculate_gpa": calculate_gpa
}


def execute_tool(tool_call):

    function_name = tool_call.function.name
    arguments = json.loads(tool_call.function.arguments)

    function = AVAILABLE_FUNCTIONS.get(function_name)

    if function is None:
        return {"error": "Unknown function requested"}

    try:
        result = function(**arguments)
        return result

    except (TypeError, ValueError) as error:
        return {"error": str(error)}
    

def generate_response(user_message, history):

    history = [{"role":h["role"], "content":h["content"]} for h in history]
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history + [{"role": "user", "content": user_message}]

    # Allow multiple rounds of tool calls
    for _ in range(5):

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            temperature=0.2
        )

        assistant_message = response.choices[0].message

        # No tool call: return the final answer
        if not assistant_message.tool_calls:
            return assistant_message.content or (
                "I couldn't generate a response."
            )

        # Add the assistant's tool request to the messages
        messages.append(assistant_message.model_dump(exclude_none=True))

        # Execute each requested tool
        for tool_call in assistant_message.tool_calls:
            result = execute_tool(tool_call)
            messages.append({"role": "tool", "tool_call_id": tool_call.id, "content": json.dumps(result)})

    return "I couldn't complete the request within the tool-call limit."


def chat(message, history):
    response = generate_response(user_message=message, history=history)
    
    return response


demo = gr.ChatInterface(
    fn=chat,
    type="messages",
    title="AI University Assistant",
    description=(
        "Ask questions about university courses, "
        "prerequisites and GPA calculations."
    ),
    examples=[
        "Tell me about Machine Learning.",
        "What are the prerequisites for Deep Learning?",
        "Calculate my GPA if I get an A for CS301 "
        "and a B+ for CS210.",
        "Can I take Machine Learning if I completed "
        "CS101 and CS201?"
    ]
)

if __name__ == "__main__":
    demo.launch()