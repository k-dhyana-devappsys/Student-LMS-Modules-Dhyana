
import asyncio
import httpx

async def test_logins():
    async with httpx.AsyncClient(base_url="http://localhost:8001") as client:
        # 1. Admin Login with Admin Credentials (admin@lms.com / admin123)
        print("Testing Admin Login with Admin Credentials...")
        resp = await client.post("/api/v1/auth/login", json={"email": "admin@lms.com", "password": "admin123"})
        print(f"Status: {resp.status_code}, Body: {resp.json() if resp.status_code < 500 else resp.text}")

        # 2. Admin Login with Student Credentials (learner1@lms.com / password123)
        print("\nTesting Admin Login with Student Credentials...")
        resp = await client.post("/api/v1/auth/login", json={"email": "learner1@lms.com", "password": "password123"})
        print(f"Status: {resp.status_code}, Body: {resp.json() if resp.status_code < 500 else resp.text}")

        # 3. Student Login with Student Credentials (learner1@lms.com / password123)
        print("\nTesting Student Login with Student Credentials...")
        resp = await client.post("/api/v1/users/login", json={"email": "learner1@lms.com", "password": "password123"})
        print(f"Status: {resp.status_code}, Body: {resp.json() if resp.status_code < 500 else resp.text}")

        # 4. Student Login with Admin Credentials (admin@lms.com / admin123)
        print("\nTesting Student Login with Admin Credentials...")
        resp = await client.post("/api/v1/users/login", json={"email": "admin@lms.com", "password": "admin123"})
        print(f"Status: {resp.status_code}, Body: {resp.json() if resp.status_code < 500 else resp.text}")

if __name__ == "__main__":
    asyncio.run(test_logins())
