import getpass
import json
import requests

def main():
    url = "https://openrouter.ai/api/v1/chat/completions"
    session = requests.Session()    
    try:
        api_key = getpass.getpass("Enter your API key: ").strip()
    except (EOFError, KeyboardInterrupt):
        print("API key input was cancelled.")
        return

    if not api_key:
        print("API key cannot be empty.")
        return

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "User-Agent": "OpenRouter Python Client"
    }
    
    data = {
        "model": "openrouter/free",
        "messages": [
            {
            "role": "user",             
            "content": "Explain Ansible Automation in simple terms"
            }
        ]
    }
    
    session.headers.update(headers)
    
    try:
        response = session.post(url, json=data, timeout=60)
        response.raise_for_status()
        response_data = response.json()
        print(json.dumps(response_data, indent=4)) 
        print(response_data["choices"][0]["message"]["content"])
    except requests.exceptions.Timeout:
        print("Request timed out. Please try again.")
    except requests.exceptions.HTTPError as error:
        print(
            f"Request failed with status code {error.response.status_code}: "
            f"{error.response.text}"
        )
    except requests.exceptions.JSONDecodeError:
        print("Response did not contain valid JSON.")
    except requests.exceptions.RequestException as error:
        print(f"Network request failed: {error}")
    except (KeyError, IndexError, TypeError):
        print("Response did not contain the expected content.")
        
if __name__ == "__main__":
    main()