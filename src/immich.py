"""
Holds the logic for interacting with the Immich API.
"""

import requests
import json
import click


def pingServer(config):
    """
    Ping the server to check if it's reachable.
    """
    url = config.get("DOMAIN") + "api/server-info/ping"
    API_KEY = config.get("API_KEY")

    payload = {}
    headers = {
        'x-api-key': API_KEY,
        'Accept': 'application/json'
    }

    response = requests.request("GET", url, headers=headers, data=payload)

    if response.status_code == 200:
        return True
    return False


def getAllAssets(config):
    """
    Retrieve all assets from the server with paginated requests.
    """
    searchArchived = config["searchArchived"]

    url = config.get("DOMAIN") + "api/search/metadata"
    API_KEY = config.get("API_KEY")

    headers = {
        'x-api-key': API_KEY,
        'Accept': 'application/json',
        'Content-Type': 'application/json'
    }

    all_assets = []
    next_page = 1
    payload = {
        "type": "VIDEO",
        "page": 1
    }

    if searchArchived:
        payload["isArchived"] = True

    while next_page:

        payload["page"] = next_page
        response = requests.post(url, headers=headers, json=payload)

        if response.status_code == 200:
            data = response.json()
            assets = data.get("assets", {})
            items = assets.get("items", [])
            all_assets.extend(items)
            next_page = assets.get("nextPage")
        else:
            click.echo(f"Error while trying to connect to Immich: {response.text}")
            break

    return all_assets


def serveVideo(config, vid: str):
    """
    Serve video content based on the provided ID.
    """
    url = config.get("DOMAIN") + "api/assets/" + vid + "/video/playback"
    API_KEY = config.get("API_KEY")

    payload = {}
    headers = {
        'x-api-key': API_KEY,
        'Content-Type': 'application/json'
    }

    response = requests.request("GET", url, headers=headers, data=payload)

    if response.status_code == 200:
        return response.content
    else:
        click.echo("Error while trying to serve video:", response.text)
        return None


def getVideoAdditionalData(config, vid: str):
    """
    Get additional data about video
    """
    url = config.get("DOMAIN") + "api/assets/" + vid
    API_KEY = config.get("API_KEY")

    payload = {}
    headers = {
        'x-api-key': API_KEY,
        'Content-Type': 'application/json'
    }

    response = requests.request("GET", url, headers=headers, data=payload)

    if response.status_code == 200:
        return response.json()
    else:
        click.echo("Error while trying to get video data:", response.text)
        return None


def trashVideo(config, vid: str):
    """
    Trash a video based on the provided ID.
    """
    url = config.get("DOMAIN") + "api/assets"
    API_KEY = config.get("API_KEY")

    payload = {
        "force": False,
        "ids": [vid]
    }
    headers = {
        'x-api-key': API_KEY,
        'Content-Type': 'application/json'
    }

    # Convert payload to JSON
    json_payload = json.dumps(payload)

    # Send the request
    response = requests.delete(url, headers=headers, data=json_payload)

    if response.status_code == 204:
        click.echo("Successfully trashed video.")
    else:
        click.echo("Error while trying to trash video: ", response.text)
        click.echo("\n If this error persists, please check .env file for correct URL and API key.\n")


def tagVideo(config, vid: str):
    url = config.get("DOMAIN") + "api/tags/" + config["tag"] + "/assets"
    API_KEY = config.get("API_KEY")

    payload = {
        "ids": [vid],
    }
    headers = {
        'x-api-key': API_KEY,
        'Content-Type': 'application/json',
    }

    # Convert payload to JSON
    json_payload = json.dumps(payload)
    response = requests.request("PUT", url, headers=headers, data=json_payload)

    if response.status_code == 200:
        try:
            d = response.json()
            if d.get("success"):
                click.echo("Successfully tagged video.")
            else:
                click.echo(f"Error while trying to tag video: {d.get('error')}")
        except:
            click.echo(f"Error while trying to tag video: {response.text}")
    else:
        click.echo(f"Error while trying to archive video: {response.text}")
        click.echo("\n If this error persists, please check .env file for correct URL and API key.\n")


def archiveVideo(config, vid: str):
    """
    Archive a video based on the provided ID.
    """
    url = config.get("DOMAIN") + "api/assets"
    API_KEY = config.get("API_KEY")

    payload = {
        "ids": [vid],
        "isArchived": True,
    }
    headers = {
        'x-api-key': API_KEY,
        'Content-Type': 'application/json',
    }

    # Convert payload to JSON
    json_payload = json.dumps(payload)

    response = requests.request("PUT", url, headers=headers, data=json_payload)

    if response.status_code == 204:
        print("Successfully archived video.")
    else:
        print("Error while trying to archive video:", response.text)
        print("\n If this error persists, please check .env file for correct URL and API key.\n")
