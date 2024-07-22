#!/usr/bin/env python3

import logging
import os
import socket
import st7789
import time

from PIL import Image, ImageDraw, ImageFont
from subprocess import check_output
from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer


logger = logging.getLogger("Now Playing")
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s: %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

SPI_SPEED_MHZ = 80
BIG_FONT_SIZE = 24


class StartUpImage:
    """Create and display basic host information as initial image."""

    def display(self):
        try:
            host_name = socket.gethostname()
            host_ip = check_output(["hostname", "-I"]).decode("UTF-8").rstrip()
            shairportSyncVersion = (
                check_output(["shairport-sync", "--version"])
                .decode("UTF-8")
                .rstrip()
                .split("-")[0]
            )
            logger.info(
                f"{host_name}: {host_ip}, Shairport-Sync: {shairportSyncVersion}"
            )
        except:
            logger.info("Unable to get Hostname, IP, or Shairport-Sync version.")

        disp = st7789.ST7789(
            rotation=90,  # Needed to display the right way up on Pirate Audio
            port=0,  # SPI port
            cs=1,  # SPI port Chip-select channel
            dc=9,  # BCM pin used for data/command
            backlight=13,
            spi_speed_hz=SPI_SPEED_MHZ * 1000 * 1000,
        )

        WIDTH = disp.width
        HEIGHT = disp.height

        bigInfoFont = ImageFont.truetype("FreeSansBold.otf", BIG_FONT_SIZE)

        # Initialize display.
        disp.begin()

        # Load an image.
        # info = Image.new("RGB", (240, 240))
        startupImage = Image.open("raspberry-pi.png")

        startupImage_text = ImageDraw.Draw(startupImage)
        startupImage_text.text(
            (4, 4),
            f"{host_name}:\n{host_ip}\nShairport-Sync:\n{shairportSyncVersion}",
            font=bigInfoFont,
            fill=(0, 0, 255),
            stroke_width=2,
            stroke_fill=(0, 255, 0),
        )

        logger.info("Displaying startup image.")
        disp.display(startupImage)


class OnMyWatch:
    # Set the directory on watch
    coverArtDirectory = "/tmp/shairport-sync/.cache/coverart/"

    def __init__(self):
        self.observer = Observer()

    def run(self):
        # first make sure the directory we want to watch is present
        while not os.path.exists(self.coverArtDirectory):
            time.sleep(1)
        # now set up the handler
        event_handler = Handler()
        self.observer.schedule(event_handler, self.coverArtDirectory, recursive=True)
        self.observer.start()
        try:
            while True:
                time.sleep(5)
        except:
            self.observer.stop()
            print("Observer Stopped")

        self.observer.join()


class Handler(FileSystemEventHandler):

    def on_created(self, event):
        if event:
            # Event is created, you can process it now
            logger.info(f"New image: {event.src_path}")
            disp = st7789.ST7789(
                rotation=90,  # Needed to display the right way up on Pirate Audio
                port=0,  # SPI port
                cs=1,  # SPI port Chip-select channel
                dc=9,  # BCM pin used for data/command
                backlight=13,
                spi_speed_hz=SPI_SPEED_MHZ * 1000 * 1000,
            )

            WIDTH = disp.width
            HEIGHT = disp.height

            # Initialize display.
            disp.begin()

            # Load an image.
            logger.info(f"Loading image: {event.src_path}")
            image = Image.open(event.src_path)

            # Resize the image
            image = image.resize((WIDTH, HEIGHT))

            # Draw the image on the display hardware.
            logger.info(f"Displaying image: {event.src_path}")

            disp.display(image)


if __name__ == "__main__":
    info = StartUpImage()
    info.display()
    watch = OnMyWatch()
    watch.run()
