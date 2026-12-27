"""Find the shortest explanations for one payment, using each invoice once."""

import asyncio
from itertools import combinations
from typing import Annotated

from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from pydantic import BaseModel, ConfigDict, Field

SAMPLE = {"invoices": [900, 700, 600, 400, 300], "payment": 1000}
Cents = Annotated[int, Field(ge=1, le=250_000)]
app = FastAPI()


class Batch(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    invoices: list[Cents] = Field(min_length=1, max_length=12)
    payment: Cents


@app.post("/matches")
def matches(batch: Batch):
    # Use row numbers so two invoices for the same amount stay distinct.
    rows = range(1, len(batch.invoices) + 1)
    for size in rows:
        groups = [
            group for group in combinations(rows, size)
            if sum(batch.invoices[row - 1] for row in group) == batch.payment
        ]
        if groups:
            return {"minimumInvoices": size, "groups": groups}
    return {"minimumInvoices": None, "groups": []}


async def request(api, method, path, **kwargs):
    """Exercise a real FastAPI route in this process without opening a port."""
    async with AsyncClient(transport=ASGITransport(app=api),
                           base_url="http://example.test", trust_env=False) as client:
        return await client.request(method, path, **kwargs)


if __name__ == "__main__":
    response = asyncio.run(request(app, "POST", "/matches", json=SAMPLE))
    response.raise_for_status()
    print(response.json())
