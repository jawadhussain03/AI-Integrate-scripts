import getpass
import json
import requests
import time

# Define Variables
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

template_map = {
    "check_disk_usage": 11,
    "check_uptime": 12,
    "check_kernel_version": 13
}
OPENROUTER_MODEL = "openrouter/free"
AAP_URL = "https://sandbox-aap-jawad-hussain-dev.apps.rm1.0a51.p1.openshiftapps.com/".rstrip("/")

session = requests.Session()

def interpret_request(user_input):
    headers = {
        "Authorization": f"Bearer {OPENROUTER_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": OPENROUTER_MODEL,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are an AI assistant for Linux automation. "
                    "Understand the user's request and identify the action. "
                    "Supported actions: "
                    "check_disk_usage: Check Linux disk space using df -h. "
                    "check_uptime: Check system uptime using uptime. "
                    "check_kernel_version: Check Linux kernel version using uname -r. "
                    "Return only JSON with the field 'action'. "
                    "For unrelated requests, return 'unsupported'."
                )
            },
            {
                "role": "user",
                "content": user_input
            }
        ]
    }
    response = session.post(
        OPENROUTER_URL,
        json=payload,
        headers=headers,
        timeout=90
    )
    response.raise_for_status()
    content = response.json()["choices"][0]["message"]["content"]
    return json.loads(content)

def launch_aap_job(action):
    template_id = template_map.get(action)
    if template_id is None:
        raise ValueError(f"Unsupported action: {action}")

    url = f"{AAP_URL}/api/controller/v2/job_templates/{template_id}/launch/"
    response = session.post(url, json={}, timeout=90)
    response.raise_for_status()
    job_id = response.json()["id"]
    return job_id

def monitor_aap_job(job_id):
    url = f"{AAP_URL}/api/controller/v2/jobs/{job_id}/"
    while True:
        response = session.get(url, timeout=90)
        response.raise_for_status()
        job_status = response.json()["status"]
        print(f"Job Status: {job_status}")
        if job_status in ["successful", "failed", "canceled"]:
            return job_status
            break
        time.sleep(5)
        
def display_job_output(job_id):
    url = f"{AAP_URL}/api/controller/v2/jobs/{job_id}/stdout/"
    response = session.get(url,
                           params={"format": "txt"},
                           timeout=90)
    response.raise_for_status()
    print("========AAP Job Output========")
    print(response.text)
    
def main():
    aap_token = getpass.getpass("Enter AAP API token: ")
    openrouter_key = getpass.getpass("Enter OpenRouter API key: ")

    global OPENROUTER_KEY
    OPENROUTER_KEY = openrouter_key
    session.headers.update({
        "Authorization": f"Bearer {aap_token}",
        "Content-Type": "application/json"
    })

    user_input = input("Enter your request: ")
    action_response = interpret_request(user_input)
    action = action_response.get("action")
    if action not in template_map:
        print("The request is unsupported.")
        return
    print(f"Identified Action: {action}")
    job_id = launch_aap_job(action)
    print(f"Launched AAP Job with ID: {job_id}")
    job_status = monitor_aap_job(job_id)
    print(f"Final Job Status: {job_status}")
    display_job_output(job_id)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nProcess interrupted by user.")
    except EOFError:
        print("\nInput was cancelled.")
    except (
        requests.exceptions.RequestException,
        ValueError,
        KeyError,
        IndexError,
        TypeError,
        TimeoutError
    ) as error:
        print(f"\nAutomation error: {error}")