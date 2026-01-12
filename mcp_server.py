import sys
import json
import requests


def send(obj: dict):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def handle(msg: dict):
    msg_id = msg.get("id")
    method = msg.get("method")
    params = msg.get("params") or {}

    if method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "tools": [
                    {
                        "name": "add",
                        "description": "Adds two numbers",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "a": {"type": "number"},
                                "b": {"type": "number"},
                            },
                            "required": ["a", "b"],
                        },
                    },
                    {
                        "name": "weather",
                        "description": "Checks weather for a specific city",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "city": {"type": "string"},
                            },
                            "required": ["city"],
                        },
                    },
                ]
            },
        }

    if method == "tools/call":
        tool_name = params.get("name")
        args = params.get("arguments") or {}


        if tool_name == "weather":
            city = args.get("city")
            if not city:
                return {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "error": {"code": -32602, "message": "Missing city parameter"},
                }

            try:
                # 1️⃣ Geocoding (city -> lat/lon)
                geo_url = (
                    "https://geocoding-api.open-meteo.com/v1/search"
                    f"?name={city}&count=1&language=en&format=json"
                )
                geo_resp = requests.get(geo_url, timeout=10)
                geo_data = geo_resp.json()

                if "results" not in geo_data:
                    return {
                        "jsonrpc": "2.0",
                        "id": msg_id,
                        "error": {"code": -32001, "message": f"City not found: {city}"},
                    }

                lat = geo_data["results"][0]["latitude"]
                lon = geo_data["results"][0]["longitude"]

                # 2️⃣ Weather (lat/lon -> current weather)
                weather_url = (
                    "https://api.open-meteo.com/v1/forecast"
                    f"?latitude={lat}&longitude={lon}&current_weather=true"
                )
                weather_resp = requests.get(weather_url, timeout=10)
                weather_data = weather_resp.json()

                temp = weather_data["current_weather"]["temperature"]

                return {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "result": {
                        "content": [{"type": "text", "text": f"Weather in {city}: {temp}°C"}]
                    },
                }

            except requests.exceptions.RequestException as e:
                return {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "error": {"code": -32000, "message": f"API error: {str(e)}"},
                }

        if tool_name != "add":
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "error": {"code": -32602, "message": f"Unknown tool: {tool_name}"},
            }

        a = args.get("a")
        b = args.get("b")
        if a is None or b is None:
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "error": {"code": -32602, "message": "Missing a or b"},
            }

        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {"content": [{"type": "text", "text": str(a + b)}]},
        }

    return {
        "jsonrpc": "2.0",
        "id": msg_id,
        "error": {"code": -32001, "message": f"Unknown method: {method}"},
    }


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
            resp = handle(msg)
            send(resp)
        except Exception as e:
            send(
                {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32000, "message": f"Server error: {e}"},
                }
            )


if __name__ == "__main__":
    main()
