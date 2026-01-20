
import os
import sys
from pathlib import Path

import httpx
from dotenv import load_dotenv
from fastapi import Depends
from fastapi.concurrency import run_in_threadpool
from loguru import logger

load_dotenv()


BASE_API_URL = os.getenv("BASE_API_URL", "http://localhost:8301")
URL_API_FETCH_CLIENT_BY_ID = f"{BASE_API_URL}/signCheckIn/client/"
URL_API_FETCH_ACTIVE_CLIENT = f"{BASE_API_URL}/signCheckIn/active_client"
URL_API_LIST_CLIENTS = f"{BASE_API_URL}/signCheckIn/list"

async def fetch_clients() -> list[dict]:
    """Fetch clients from API
    If client_id or actif
    RETURN CLIENT
    Else: RETURN LIST OF CLIENTS
    """
    try:
        logger.debug("Fetching clients from API...")
        async with httpx.AsyncClient() as client:
            response = await client.get(
                URL_API_LIST_CLIENTS,
                timeout=10.0
            )
        
        if response.status_code == 200:
            data = response.json()
            # logger.debug(f"DATA: {data.get('data')}")
            return data.get("data", [])
        else:
            logger.error(f"Erreur API: {response.status_code} - {response.text}")
            return []
    except Exception as ex:
        logger.error(f"Erreur requête GET: {str(ex)}")
        return []


async def fetch_client_by_id(client_id: int) -> dict:
    """Fetch a single client by ID from API
    
    RETURN 
    """
    try:
        logger.debug("Fetching client from API...")
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{URL_API_FETCH_CLIENT_BY_ID}{client_id}",
                timeout=10.0
            )
        
        if response.status_code == 200:
            data = response.json()
            return data.get("data", dict())
        else:
            logger.error(f"Erreur API: {response.status_code} - {response.text}")
            return dict()
    except Exception as ex:
        logger.error(f"Erreur requête GET: {str(ex)}")
        return dict()

async def fetch_active_client() -> dict:
    """Fetch the active client from API
    
    RETURN 
    """
    try:
        logger.debug("Fetching client from API...")
        async with httpx.AsyncClient() as client:
            response = await client.get(
                URL_API_FETCH_ACTIVE_CLIENT,
                timeout=10.0
            )
        
        if response.status_code == 200:
            data = response.json()
            return data.get("data", dict())
        else:
            logger.error(f"Erreur API: {response.status_code} - {response.text}")
            return dict()
    except Exception as ex:
        logger.error(f"Erreur requête GET: {str(ex)}")
        return dict()