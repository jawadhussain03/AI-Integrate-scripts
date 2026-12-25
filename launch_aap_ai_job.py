import json
import time
import getpass
import requests

# Configuration
AAP_URL = "https://sandbox-aap-jawad-hussain-dev.apps.rm1.0a51.p1.openshiftapps.com/".rstrip("/")
AAP_TEMPLATE_ID = 11

OPENROUTER_MODEL = "openrouter/free"

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

AAP_TOKEN = getpass.getpass("Enter AAP API token: ")
OPENROUTER_KEY = getpass.getpass("Enter OpenRouter API key: ")

# API session
session = requests.Session()
session.headers.update({
    "Authorization": f"Bearer {AAP_TOKEN}",
    "Content-Type": "application/json"
})


# Step 1: Interpret user request using AI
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
        ],
        "temperature": 0
    }

    response = requests.post(
        OPENROUTER_URL,
        headers=headers,
        json=payload,
        timeout=60
    )

    response.raise_for_status()

    content = response.json()["choices"][0]["message"]["content"]

    return json.loads(content)


# Step 2: Launch AAP job
def launch_aap_job():

    url = (
        f"{AAP_URL}/api/controller/v2/"
        f"job_templates/{AAP_TEMPLATE_ID}/launch/"
    )

    response = session.post(
        url,
        json={},
        timeout=30
    )

    response.raise_for_status()

    result = response.json()

    job_id = result["id"]

    print(f"\nAAP Job launched successfully. Job ID: {job_id}")

    return job_id


# Step 3: Monitor AAP job
def monitor_job(job_id):

    url = f"{AAP_URL}/api/controller/v2/jobs/{job_id}/"

    for attempt in range(60):

        response = session.get(url, timeout=30)
        response.raise_for_status()

        status = response.json()["status"]

        print(f"Job status: {status}")

        if status == "successful":
            return True

        if status in ("failed", "error", "canceled"):
            return False

        time.sleep(5)

    raise TimeoutError("Job did not finish within polling limit")


# Step 4: Display job output
def display_output(job_id):

    url = (
        f"{AAP_URL}/api/controller/v2/"
        f"jobs/{job_id}/stdout/"
    )

    response = session.get(
        url,
        params={"format": "txt"},
        timeout=30
    )

    response.raise_for_status()

    print("\n========== AAP JOB OUTPUT ==========\n")
    print(response.text)


# Main program
def main():

    user_input = input("\nEnter your automation request: ").strip()

    if not user_input:
        print("Request cannot be empty.")
        return

    print("\nSending request to OpenRouter AI...")

    ai_result = interpret_request(user_input)

    action = ai_result.get("action")

    print(f"AI identified action: {action}")

    # Strict allowlist: AI cannot select arbitrary templates
    if action != "check_disk_usage":
        print("Unsupported request. No AAP job launched.")
        return

    print(f"Approved AAP Job Template: {AAP_TEMPLATE_ID}")

    confirmation = input("Launch this job? (yes/no): ").strip().lower()

    if confirmation != "yes":
        print("Job launch canceled.")
        return

    job_id = launch_aap_job()

    success = monitor_job(job_id)

    display_output(job_id)

    if success:
        print("\nDisk usage job completed successfully.")
    else:
        print("\nAAP job did not complete successfully.")


if __name__ == "__main__":
    try:
        main()
    except (
        requests.exceptions.RequestException,
        ValueError,
        KeyError,
        TimeoutError
    ) as error:
        print(f"\nAutomation error: {error}")