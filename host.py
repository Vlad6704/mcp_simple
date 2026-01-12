import subprocess
import json
import sys
import http.client

class MCPClient:
    def __init__(self, cmd):
        self.proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            bufsize=1,
        )
        self._id = 0

    def request(self, method, params=None):
        self._id += 1
        msg = {
            "jsonrpc": "2.0",
            "id": self._id,
            "method": method,
            "params": params or {},
        }

        self.proc.stdin.write(json.dumps(msg) + "\n")
        self.proc.stdin.flush()

        resp = json.loads(self.proc.stdout.readline())
        if "error" in resp:
            raise RuntimeError(resp["error"])
        return resp["result"]

    def tools_list(self):
        return self.request("tools/list")["tools"]

    def call_tool(self, name, arguments):
        return self.request(
            "tools/call",
            {
                "name": name,
                "arguments": arguments,
            },
        )


def call_llm(prompt: str) -> str:
    conn = http.client.HTTPConnection("localhost", 11434)
    body = {
        "model": "qwen3:8b",
        "prompt": prompt,
        "stream": False,
    }
    conn.request("POST", "/api/generate", json.dumps(body))
    resp = json.loads(conn.getresponse().read())
    return resp["response"]


def main():
    mcp = MCPClient([sys.executable, "mcp_server.py"])
    tools = mcp.tools_list()
    context = ""
    is_first_run = True

    while True:
        user_input = input()

        system_prompt = f"""
You can use a tools if you need.

Available tools:
{json.dumps(tools, indent=2)}

Rules:
- If a tool is needed, respond ONLY with JSON:
{{ "tool": "<name>", "arguments": {{ ... }} }}
- If no tool is needed:
{{ "tool": null, 'message': regular response}}

User message:
{user_input}
    """

        if is_first_run:
            context = system_prompt
            is_first_run = False

        context=context + '\n' + user_input

        print('------------CONTEXT ------------------')
        print(context)
        print('------------END CONTEXT ------------')

        llm_output = call_llm(context).strip()
        print("LLM RAW:", llm_output)

        try:
            decision = json.loads(llm_output)
        except json.JSONDecodeError:
            print("LLM returned non-JSON")
            return

        if decision["tool"]:
            result = mcp.call_tool(decision["tool"], decision["arguments"])
            tool_text = result["content"][0]["text"]

            final_answer = call_llm(
                f"The tool returned: {tool_text}\nAnswer the user naturally."
            )
            context=context + '\n' + final_answer
            print("FINAL:", final_answer)
        elif decision["message"]:
            context=context + '\n' + decision["message"]
            print("FINAL------------:", decision["message"])
        else:
            print(llm_output)


if __name__ == "__main__":
    main()
