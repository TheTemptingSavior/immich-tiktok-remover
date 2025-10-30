"""
Script for processing video files from Immich, detecting TikTok videos, and performing actions based on configuration.

This script performs the following tasks:
1. Checks if it's the first time running the script and performs initial setup if necessary.
2. Retrieves configuration parameters.
3. Retrieves all video files from Immich.
4. Processes each video, checking if it's a TikTok video based on its name and creation date.
5. Archives or trashes TikTok videos based on configuration.
6. Outputs the results including the total number of videos processed, TikTok videos detected, total file size of TikTok videos, and any failed videos.
7. Calculates and outputs the elapsed time for the entire process.
"""

import sys
import time
import os
import click
from dotenv import dotenv_values

from image_verification import processVideo, verifyVideoNameAndDate
from immich import pingServer, getAllAssets, serveVideo, trashVideo, archiveVideo, getVideoAdditionalData, tagVideo
from python_params import get_config_params
from first_time_run import firstIntroductionLines, firstTimeRunning


def load_env(config):
    # Check if first time running
    if not os.path.isfile(".env"):
        firstIntroductionLines()
        firstTimeRunning(config)

    return dotenv_values(".env")


def ping(config):
    # Check if the server is reachable
    try:
        pingServer(config)
    except:
        print(
            "Error while trying to connect to Immich. Maybe delete the .env file from the working directory and run "
            "script again?"
        )
        sys.exit(1)


@click.command()
@click.option("--debug", is_flag=True, help="Enable debug mode.")
@click.option(
    "--output-all",
    is_flag=True,
    envvar="OUTPUT_ALL",
    help="Output all videos, including those detected as non-TikTok videos.",
)
@click.option(
    "--archive", is_flag=True, envvar="ARCHIVE", help="Archive videos instead of trashing them."
)
@click.option(
    "--search-archived",
    is_flag=True,
    envvar="SEARCH_ARCHIVED",
    help="Search for archived videos instead of trashed videos.",
)
@click.option(
    "--avoid-image-recognition",
    is_flag=True,
    envvar="AVOID_IMAGE_RECOGNITION",
    help="Avoid image recognition when detecting TikTok videos.",
)
@click.option(
    "--file-types",
    default="mp4",
    envvar="FILE_TYPES",
    help="Comma-separated list of file types to check for when detecting TikTok videos.",
)
@click.option(
    "--file-name-length",
    default=32,
    envvar="FILE_NAME_LENGTH",
    help="Length of the file name to check for when detecting TikTok videos.",
)
@click.option(
    "--file-name-is-album",
    is_flag=True,
    envvar="FILE_NAME_IS_ALBUM",
    help="Whether the file name should contain the word \"album\"."
)
@click.option(
    "--file-created-after",
    default=1472688000,
    envvar="FILE_CREATED_AFTER",
    help="Timestamp for the earliest file creation date to check for when detecting TikTok videos. (September 1, 2016)"
)
@click.option(
    "--text-to-check",
    default="TikTok",
    envvar="TEXT_TO_CHECK",
    help="Text to check for when detecting TikTok videos.",
)
@click.option(
    "--tag",
    default=None,
    envvar="TAG",
    help="Tag found videos with this tag. Expects a UUID",
)
@click.option(
    "--trash",
    is_flag=True,
    envvar="TRASH",
    help="Trash videos instead of archiving/tagging them.",
)
def main(debug, **kwargs):
    # Get the configuration parameters
    try:
        config = get_config_params(kwargs)
    except Exception as e:
        click.echo(f"Error while trying to retrieve configuration parameters: {e}")
        sys.exit(1)

    if debug:
        click.echo(f"Configuration parameters: {config}")

    env = load_env(config)
    config = {**config, **env}
    ping(config)

    detectedTikTokVideos = 0
    noTiktokVideos = 0
    totalTikTokFileSize = 0
    failedVideos = []

    # Start timer for performance measurement
    start_time = time.time()

    # Get all files from Immich
    click.echo("Getting all video files from Immich...")
    immichVideos = getAllAssets(config)

    click.echo("Processing videos. This may take a while... \n")
    if not config["outputAllVideos"]:
        click.echo(
            "Note: Outputting only the filenames of videos detected as TikTok videos. Overridable with --output-all"
            " flag. \n"
        )

    # Process the videos
    for video in immichVideos:
        videoId = video.get("id")
        if verifyVideoNameAndDate(config, video.get("originalFileName"), video.get("fileCreatedAt")):
            try:
                is_tiktok = processVideo(config, serveVideo(config, videoId))
            except Exception as e:
                if debug:
                    click.echo(f"Error while processing video {videoId}: {e}")
                is_tiktok = -1
            if is_tiktok == 1:
                detectedTikTokVideos += 1

                videoData = getVideoAdditionalData(config, videoId)
                totalTikTokFileSize += int(videoData.get("exifInfo").get("fileSizeInByte"))

                click.echo(f"{videoData.get('originalFileName')} detected as a TikTok video.")

                # we can still tag and archived video so run this first
                if config["tag"] is not None:
                    tagVideo(videoId, config["tag"])
                if config["archiveVideos"]:
                    archiveVideo(config, videoId)
                if config["trashVideos"]:
                    trashVideo(config, videoId)

                continue
            elif is_tiktok == 0 and config["outputAllVideos"]:
                click.echo(f"{video.get('originalFileName')} is not a TikTok video.")
            elif is_tiktok == -1:
                failedVideos.append(video.get('originalFileName'))
        noTiktokVideos += 1

    # Output results
    totalTikTokFileSizeMB = totalTikTokFileSize / (1024 ** 2)
    click.echo(f"\n\033[1;32;40mTotal videos: {detectedTikTokVideos + noTiktokVideos}")
    click.echo(
        f"\033[1;32;40mFrom those, {detectedTikTokVideos} were detected as TikTok videos and {noTiktokVideos} were "
        f"detected as non-TikTok videos."
    )
    click.echo(f"\033[1;32;40mTotal file size of TikTok videos: {totalTikTokFileSizeMB:.2f} MB.")

    # Output failed videos
    if len(failedVideos) > 0:
        click.echo("\n\033[1;31;40mThe following videos failed to process:")
        for video in failedVideos:
            click.echo(video)
        click.echo("You can trash/archive them manually or try running the script again.\n")

    # Calculate elapsed time
    end_time = time.time()
    elapsed_time = (end_time - start_time) / 60

    click.echo("\033[1;32;40m-" * 50)
    click.echo(f"\033[1;32;40mTime taken: {elapsed_time:.0f} minutes")
    click.echo("\033[0m")


if __name__ == "__main__":
    main()
