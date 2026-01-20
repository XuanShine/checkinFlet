import pytest
from unittest.mock import AsyncMock, patch
import httpx
import os
import sys

import respx

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from checkinFlet.src.pages.utils import URL_API_FETCH_ACTIVE_CLIENT, URL_API_FETCH_CLIENT_BY_ID, URL_API_LIST_CLIENTS
from pages.utils import fetch_clients, fetch_client_by_id, fetch_active_client

@pytest.mark.asyncio
@respx.mock
async def test_fetch_clients_success():
    respx.get(URL_API_LIST_CLIENTS).mock(
        return_value=httpx.Response(200, json={"data": [{"id": 1, "nom": "Test User"},
                                                        {"id": 2, "nom": "Another User"}]})
    )
    
    clients = await fetch_clients()
    assert len(clients) == 2
    assert clients[0]["nom"] == "Test User"

@pytest.mark.asyncio
@respx.mock
async def test_fetch_clients_failure():
    respx.get(URL_API_LIST_CLIENTS).mock(
        return_value=httpx.Response(500)
    )
    
    clients = await fetch_clients()
    assert clients == []
    
@pytest.mark.asyncio
@respx.mock
async def test_fetch_client_by_id_success():
    respx.get(f"{URL_API_FETCH_CLIENT_BY_ID}1").mock(
        return_value=httpx.Response(200, json={"data": {"id": 1, "nom": "Specific User"}})
    )
    
    client = await fetch_client_by_id(1)
    assert client["nom"] == "Specific User"


@pytest.mark.asyncio
@respx.mock
async def test_fetch_client_by_id_error():
    respx.get(f"{URL_API_FETCH_CLIENT_BY_ID}1").mock(
        return_value=httpx.Response(200, json={"data": {"id": 1, "nom": "Specific User"}})
    )
    respx.get(f"{URL_API_FETCH_CLIENT_BY_ID}99").mock(
        return_value=httpx.Response(200, json={"data": {}})
    )
    
    client = await fetch_client_by_id(99)
    assert client == {}

@pytest.mark.asyncio
@respx.mock
async def test_fetch_active_client_success():
    respx.get(URL_API_FETCH_ACTIVE_CLIENT).mock(
        return_value=httpx.Response(200, json={"data": {"id": 2, "nom": "Active User"}})
    )
    
    client = await fetch_active_client()
    assert client["nom"] == "Active User"


@pytest.mark.asyncio
@respx.mock
async def test_fetch_active_client_error():
    respx.get(URL_API_FETCH_ACTIVE_CLIENT).mock(
        return_value=httpx.Response(200, json={"data": {}})
    )
    
    client = await fetch_active_client()
    assert client == {}