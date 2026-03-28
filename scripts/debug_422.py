import httpx
import json

url = "http://localhost:8001/api/v1/auth/login"
payload = {"email": "admin@lms.local", "password": "admin123"}

async def debug():
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(url, json=payload)
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.text}")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(debug())
