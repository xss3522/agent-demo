import json
from datetime import datetime
from openai import OpenAI

# ================= 配置 =================
API_KEY = "sk-afbda21cb9c344439c6cd4061e7c6cc2"   # 把你刚才新生成的Key粘贴到这里
BASE_URL = "https://api.deepseek.com"

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

# ================= 工具定义 =================
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "获取当前的日期和时间，不需要任何参数",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "计算数学表达式，支持 + - * / 和括号",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "要计算的数学表达式，例如 '3*(4+2)'"
                    }
                },
                "required": ["expression"]
            }
        }
    }
]

# ================= 工具的实现 =================
def get_current_time() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def calculator(expression: str) -> str:
    try:
        if not all(c in "0123456789+-*/(). " for c in expression):
            return "错误：表达式包含非法字符"
        result = eval(expression)
        return str(result)
    except Exception as e:
        return f"计算错误：{e}"

tool_functions = {
    "get_current_time": get_current_time,
    "calculator": calculator,
}

# ================= Agent主循环 =================
def run_agent(user_input: str) -> str:
    messages = [{"role": "user", "content": user_input}]
    
    first_response = client.chat.completions.create(
        model="deepseek-chat",
        messages=messages,
        tools=tools,
        tool_choice="auto"
    )
    
    assistant_msg = first_response.choices[0].message
    messages.append(assistant_msg.model_dump())
    
    if assistant_msg.tool_calls:
        for tool_call in assistant_msg.tool_calls:
            tool_name = tool_call.function.name
            arguments = json.loads(tool_call.function.arguments)
            
            if tool_name in tool_functions:
                result = tool_functions[tool_name](**arguments)
            else:
                result = f"未知工具：{tool_name}"
            
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result
            })
        
        final_response = client.chat.completions.create(
            model="deepseek-chat",
            messages=messages
        )
        return final_response.choices[0].message.content
    else:
        return assistant_msg.content

# ================= 运行 =================
if __name__ == "__main__":
    print("简易 Agent 已启动（支持时间查询和计算器），输入 exit 退出\n")
    while True:
        user_input = input("你: ")
        if user_input.lower() in ["exit", "quit"]:
            break
        response = run_agent(user_input)
        print(f"Agent: {response}\n")