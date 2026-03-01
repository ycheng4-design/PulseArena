"""
PulseArena — System Health Check
Run before demo to verify all services are live.
Usage: python scripts/health_check.py
"""
from __future__ import annotations
import asyncio
import os
import sys

import httpx
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "../backend/.env"))


async def check_backend() -> bool:
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            r = await client.get("http://localhost:8000/health")
            ok = r.json().get("status") == "ok"
            print(f"  Backend:      {'OK' if ok else 'FAIL'} ({r.json()})")
            return ok
    except Exception as e:
        print(f"  Backend:      FAIL ({e})")
        return False


async def check_amd() -> bool:
    endpoint = os.environ.get("AMD_ENDPOINT", "")
    model = os.environ.get("AMD_EMBEDDING_MODEL", "")
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            r = await client.post(
                f"{endpoint}/embeddings",
                json={"model": model, "input": "test"},
                headers={"Content-Type": "application/json"},
            )
            ok = r.status_code == 200
            emb_len = len(r.json()["data"][0]["embedding"]) if ok else 0
            print(f"  AMD GPU:      {'OK' if ok else 'FAIL'} (dim={emb_len})")
            return ok
    except Exception as e:
        print(f"  AMD GPU:      FAIL ({e}) — CPU fallback will be used")
        return False


async def check_elevenlabs() -> bool:
    api_key = os.environ.get("ELEVENLABS_API_KEY", "")
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            r = await client.get(
                "https://api.elevenlabs.io/v1/user",
                headers={"xi-api-key": api_key},
            )
            ok = r.status_code == 200
            print(f"  ElevenLabs:   {'OK' if ok else 'FAIL'} (status={r.status_code})")
            return ok
    except Exception as e:
        print(f"  ElevenLabs:   FAIL ({e})")
        return False


async def main() -> None:
    print("\n=== PulseArena System Health Check ===\n")
    results = await asyncio.gather(
        check_backend(),
        check_amd(),
        check_elevenlabs(),
    )
    passed = sum(results)
    total = len(results)
    print(f"\nResult: {passed}/{total} services healthy")
    if passed < total:
        print("WARNING: Some services unavailable. Check logs above.")
        sys.exit(1)
    else:
        print("All systems GO. Ready for demo.")


if __name__ == "__main__":
    asyncio.run(main())
