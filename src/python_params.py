def get_config_params(data: dict):
    """
    Retrieves configuration parameters based on command-line arguments and default values.
    """
    config_params = {
        "outputAllVideos": False,
        "archiveVideos": False,
        "avoidImageRecognition": False,  # Skips image recognition for archiving/deletion
        "searchArchived": False,
        "fileTypesToCheckFor": ["mp4"], # Default file type for TikTok videos
        "fileNameLength": 32,  # 32 seems to be the length of TikTok video names
        "fileNameIsAlumn": True,
        "fileCreatedAfter": 1472688000,  # 1472688000 is the timestamp for September 1, 2016
        "textToCheckFor": "TikTok",
        "tag": None,
        "trashVideos": False,
    }

    config_params["outputAllVideos"] = data["output_all"]
    config_params["archiveVideos"] = data["archive"]
    config_params["trashVideos"] = data["trash"]
    if data["search_archived"] is True:
        if config_params["archiveVideos"]:
            raise RuntimeError("Cannot use --archive and --search-archived flags together.")
        config_params["searchArchived"] = True
        config_params["archiveVideos"] = False
    config_params["avoidImageRecognition"] = data["avoid_image_recognition"]
    config_params["fileTypesToCheckFor"] = data["file_types"].split(",")
    config_params["fileNameLength"] = data["file_name_length"]
    config_params["fileNameIsAlumn"] = not data["file_name_is_album"]
    config_params["fileCreatedAfter"] = data["file_created_after"]
    config_params["textToCheckFor"] = data["text_to_check"]
    config_params["tag"] = data["tag"]

    if config_params["trash"] and config_params["archiveVideos"]:
        raise RuntimeError("Cannot use --archive and --trash flags together.")
    if config_params["trash"] and config_params["tag"]:
        raise RuntimeError("Cannot use --tag and --trash flags together.")

    return config_params
